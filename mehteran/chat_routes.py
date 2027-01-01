"""HTTP endpoints of the Chat tab: the conversations and their turns (chat.py), the projects (projects.py) and the
memory (memory.py), the connections (connections.py), the skills (skills.py), the plugins (plugins.py) and the hooks (hooks.py).

Every route goes through the route table of web.py, so the Host and token checks and the JSON limit apply. Replies
stream by polling: POST /api/chat/<id>/state with {"offset", "after"} gives the next piece of the reply.
"""

from pathlib import Path

from . import addons, catalog, chat, checkpoints, code_map, connections, folders, hooks, mcp_signin, memory, plugins, projects, skills
from . import providers as adapters
from .http_errors import HTTPError
from .i18n import t

FACT = r"([0-9a-f]{12})"  # the id of a fact, and of a project


def _checked(work):
    """work() with a missing conversation or fact as 404 and a running turn as 409 (any other RunError: 400)."""
    try:
        return work()
    except (chat.NotFound, connections.Missing, hooks.Missing, memory.Missing, plugins.Missing, projects.Missing, skills.Missing) as e:
        raise HTTPError(404, e.messages[0]) from None
    except connections.SignIn as e:
        raise HTTPError(401, e.messages[0]) from None
    except connections.NoProgram as e:  # the page offers to install it (connections.js)
        raise HTTPError(424, e.messages[0]) from None
    except chat.FolderBusy as e:
        raise HTTPError(423, e.messages[0]) from None
    except (chat.Busy, checkpoints.Changed) as e:
        raise HTTPError(409, e.messages[0]) from None


def _fields(body: dict, names: tuple) -> dict:
    """The named text fields that the request has."""
    found = {name: body[name] for name in names if name in body}
    if not all(isinstance(value, str) for value in found.values()):
        raise HTTPError(400, t("bad_request"))
    return found


def _off(body: dict) -> dict:
    return {"tools_off": body["tools_off"]} if "tools_off" in body else {}  # checked by connections.ids


def _count(body: dict, name: str) -> int:
    value = body.get(name, 0)
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise HTTPError(400, t("bad_request"))
    return value


def _conversation(conv: dict) -> dict:
    return {key: value for key, value in conv.items() if key != "sessions"}  # the tools' session ids stay here


def chat_list(app, m, body) -> dict:
    """The conversations, newest first, the access levels each provider's tool offers in a chat, what is to be installed
    before a provider's tool offers more of them, the providers whose tool may use connections
    and give tasks to other models, the connections and the skills that are on, the local models that cannot use tools (they only chat),
    and whether the commands' sandbox is there on this system (projects.SANDBOXED)."""
    found = {name: adapters.adapter_of(spec) for name, spec in app.engine.provider_cfg["providers"].items()}
    return {"conversations": app.chats.listing(),
            "tools": [name for name in app.engine.provider_cfg["providers"] if app.chats.tools_of(name)],
            "connections": [{"id": c["id"], "name": c["name"], "project": c.get("project") is True} for c in connections.load(app.home) if c.get("enabled") is True],
            "skills": [{"name": s["name"], "description": s["description"]} for s in skills.enabled(app.home)],
            "no_tools": [f"{name}/{model}" for name, a in found.items() if a and a.id == "ollama" for model in adapters.status("ollama").get("no_tools") or []],
            "access": {name: list(app.chats.access_of(name)) for name in app.engine.provider_cfg["providers"]},
            "commands": [name for name in app.engine.provider_cfg["providers"] if app.chats.commands_of(name)],
            "manual": [name for name in app.engine.provider_cfg["providers"] if app.chats.manual_of(name)],
            "unasked": [name for name in app.engine.provider_cfg["providers"] if app.chats.runs_unasked(name)],
            "access_tool": {name: adapter.access_tool for name, adapter in found.items() if adapter and adapter.access_tool},
            "sandbox": projects.SANDBOXED}


def _commands(body: dict) -> dict:
    """"commands" ("" | "ask" | "auto"), "allowed_commands" (a list of patterns), checked by chat.py, and "sandbox" (true or false)."""
    out = _fields(body, ("commands",))
    if "allowed_commands" in body:
        if not isinstance(body["allowed_commands"], list):
            raise HTTPError(400, t("bad_request"))
        out["allowed_commands"] = body["allowed_commands"]
    if "sandbox" in body:
        out["sandbox"] = _flag(body, "sandbox")
    return out


def chat_create(app, m, body) -> dict:
    return _conversation(app.chats.create(**_fields(body, ("title", "model", "access", "folder", "privacy", "project")), **_off(body),
                                          **_commands(body)))


def chat_get(app, m, body) -> dict:
    def work():
        # "running" is read first: a turn that ends now has its reply in the messages read after it
        running = app.chats.busy(m[1])
        return {"conversation": _conversation(app.chats.get(m[1])), "messages": app.chats.messages(m[1]), "running": running}
    return _checked(work)


def chat_update(app, m, body) -> dict:
    changes = {**_fields(body, ("title", "access", "folder", "privacy")), **_off(body), **_commands(body)}
    return _checked(lambda: _conversation(app.chats.update(m[1], changes)))


def chat_delete(app, m, body) -> dict:
    """Deletes the conversation, and the scheduled messages that were sent to it: they have nowhere to go."""
    from . import schedules
    _checked(lambda: app.chats.delete(m[1]))
    for item in schedules.load(app.home):
        if item.get("kind") == "prompt" and item.get("conversation") == m[1]:
            try:
                schedules.delete(app.home, item["id"])
            except chat.RunError:
                pass  # deleted meanwhile
    return {"ok": True}


def chat_send(app, m, body) -> dict:
    files = body.get("files", [])
    if not isinstance(body.get("text", ""), str) or not isinstance(body.get("model", ""), str) or not isinstance(files, list):
        raise HTTPError(400, t("bad_request"))
    team, ask = body.get("team", False), body.get("ask", False)
    suggest, guide, compact = body.get("suggest", False), body.get("guide", False), body.get("compact", False)
    if not all(isinstance(value, bool) for value in (team, ask, suggest, guide, compact)):
        raise HTTPError(400, t("bad_request"))
    return _checked(lambda: {"id": app.chats.send(m[1], body.get("text", ""), body.get("model", ""), files, team_mode=team, ask=ask, suggest=suggest,
                                                 chosen=body.get("skills", []), guide=guide, compact=compact)})


def chat_team(app, m, body) -> dict:
    """The plan that waits at the end of the conversation: {"action": "start"} runs it, {"action": "dismiss"}
    leaves it. {"action": "now"}: the team that works stops waiting for its other tasks ("Answer now").
    {"action": "answer"}: the lead's answer again, from the results of a team reply that was stopped or failed."""
    action = body.get("action")
    if action == "start":
        return _checked(lambda: {"id": app.chats.team_start(m[1])})
    if action == "answer":
        return _checked(lambda: {"id": app.chats.team_answer(m[1])})
    if action == "now":
        _checked(lambda: app.chats.team_now(m[1]))
        return {"ok": True}
    if action == "dismiss":
        _checked(lambda: app.chats.team_dismiss(m[1]))
        return {"ok": True}
    raise HTTPError(400, t("bad_request"))


def chat_state(app, m, body) -> dict:
    offset, after = _count(body, "offset"), _count(body, "after")
    return _checked(lambda: app.chats.state(m[1], offset, after))


def chat_cancel(app, m, body) -> dict:
    _checked(lambda: app.chats.cancel(m[1]))
    return {"ok": True}


def chat_steer(app, m, body) -> dict:
    fields = _fields(body, ("token", "text"))
    return _checked(lambda: {"id": app.chats.steer(m[1], fields.get("token", ""), fields.get("text", ""))})


def chat_approve(app, m, body) -> dict:
    """{"id", "choice": "once" | "always" | "deny"}: the user's answer to a command that waits (command_guard.py)."""
    fields = _fields(body, ("id", "choice"))
    _checked(lambda: app.chats.approve(m[1], fields.get("id", ""), fields.get("choice", "")))
    return {"ok": True}


def chat_retry(app, m, body) -> dict:
    """{"model"}; with "text", the last user message is answered with this text instead ("Edit"). "last": the id of the last message that the user saw; refused when it is another one now."""
    if not isinstance(body.get("model", ""), str) or not isinstance(body.get("text", ""), str) or type(body.get("last", 0)) is not int:
        raise HTTPError(400, t("bad_request"))
    return _checked(lambda: {"id": app.chats.retry(m[1], body.get("model", ""), body.get("text"), body.get("last"))})


def chat_search(app, m, body) -> dict:
    """{"q"}: the conversations whose title or messages hold every word: {"found": [{id, snippet}]}."""
    query = body.get("q", "")
    if not isinstance(query, str):
        raise HTTPError(400, t("bad_request"))
    return {"found": app.chats.search(query[:200])}


def _flag(body: dict, name: str, default: bool = False) -> bool:
    value = body.get(name, default)
    if not isinstance(value, bool):
        raise HTTPError(400, t("bad_request"))
    return value


def chat_undo(app, m, body) -> dict:
    """{"message": the user message's id, "redo"}: what an undo would do now (checkpoints.plan). With the "mark" of
    that answer it is done: {"failed": [path]}."""
    message, redo, mark = _count(body, "message"), _flag(body, "redo"), body.get("mark")
    if mark is None:
        return _checked(lambda: app.chats.undo_plan(m[1], message, redo))
    return _checked(lambda: app.chats.undo(m[1], message, str(mark), redo))


def chat_diff(app, m, body) -> dict:
    path = _fields(body, ("path",)).get("path", "")
    return _checked(lambda: app.chats.diff(m[1], _count(body, "message"), path))


def _open(folder: str, body: dict) -> dict:
    if not folder:
        raise HTTPError(400, t("chat_folder_needed"))
    path = _fields(body, ("path",)).get("path", "")
    projects.open_in(folder, path, _count(body, "line"), _flag(body, "editor", True))
    return {"ok": True}


def chat_open(app, m, body) -> dict:
    """Shows the conversation's folder, or a file in it ({"path", "line"}), in VS Code or ("editor": false) in the
    file manager."""
    return _open(_checked(lambda: app.chats.get(m[1]))["folder"], body)


def _project(item: dict) -> dict:
    folder = Path(item["folder"])
    return {**item, "exists": folder.is_dir(), "code_map_ready": code_map.ready(), "docs": [rel for rel in (projects.RULES, projects.STATUS) if (folder / rel).is_file()],
            "memory": projects.memory(item["folder"])}


def project_list(app, m, body) -> dict:
    data = projects.load(app.home)
    return {"root": data["root"], "vscode": bool(projects.vscode()), "projects": [_project(p) for p in data["projects"]]}


def project_create(app, m, body) -> dict:
    fields = _fields(body, ("name", "folder", "root", "directory", "purpose", "access", "privacy", "model"))
    return _project(projects.create(app.home, fields.pop("name", ""), docs=_flag(body, "docs", True), **fields))


def project_update(app, m, body) -> dict:
    changes = {**_fields(body, ("name", "access", "privacy", "model")), **_off(body), **_commands(body),
               **{key: _flag(body, key) for key in ("shared_chats", "search_documents", "code_map") if key in body}}
    return _project(_checked(lambda: app.chats.project_update(m[1], changes)))


def project_remove(app, m, body) -> dict:
    _checked(lambda: app.chats.project_remove(m[1]))
    return {"ok": True}


def project_open(app, m, body) -> dict:
    return _open(_checked(lambda: projects.get(app.home, m[1]))["folder"], body)


def folder_list(app, m, body) -> dict:
    return folders.listing(app.home, _fields(body, ("path",)).get("path", ""))


def folder_create(app, m, body) -> dict:
    fields = _fields(body, ("path", "name"))
    return folders.create(fields.get("path", ""), fields.get("name", ""))


def connection_list(app, m, body) -> dict:
    return connections.listing(app.home)


def connection_add(app, m, body) -> dict:
    """{"catalogue", "key" or "gh"} or {"server", "name", "key"}: opens the server, and keeps it when it answers."""
    fields = _fields(body, ("catalogue", "server", "name", "key"))
    return connections.public(_checked(lambda: connections.add(app.home, gh=_flag(body, "gh"), **fields)))


def signin_start(app, m, body) -> dict:
    """{"id", "url"} of a sign-in in the browser: {"connection"} again for one that is there, {"server", "name"} for a new one, or
    {"plugin", "server", "values"} for a server of a plugin."""
    fields = _fields(body, ("connection", "plugin", "server", "name"))
    if "plugin" in fields:
        return _checked(lambda: plugins.sign_in(app.home, fields["plugin"], fields.get("server"), body.get("values") or {}))
    return _checked(lambda: connections.sign_in(app.home, fields.get("connection", ""), fields.get("server", ""), fields.get("name", "")))


def signin_status(app, m, body) -> dict:
    return mcp_signin.status(m[1])


def signin_cancel(app, m, body) -> dict:
    mcp_signin.cancel(m[1])
    return {"ok": True}


def addon_list(app, m, body) -> dict:
    """One page of what the user can add: {"kind", "group", "words", "at"} (catalog.py)."""
    return catalog.page(app.home, **{key: body[key] for key in ("kind", "group", "words", "at") if key in body})


def addon_card(app, m, body) -> dict:
    """The texts of a card under a reply: {"id"} of a list, or {"source"} that the user wrote; {"what", "id"}: what the user has."""
    if "what" in body:
        return {"there": next((e for e in addons.installed(app.home) if e["what"] == body["what"] and e["id"] == body.get("id")), None)}
    return addons.card(app.home, body.get("id"), body.get("source"))


def addon_look(app, m, body) -> dict:
    """What the card opens: {"id"} or {"source"}. {"command"}: a message that may be an install command; {} when it is none."""
    if "command" in body:
        return addons.look(app.home, source=body["command"]) if addons.command(body["command"]) else {}
    return addons.look(app.home, body.get("id"), body.get("source"))


def connection_update(app, m, body) -> dict:
    return connections.public(_checked(lambda: connections.update(app.home, m[1], body)))


def connection_check(app, m, body) -> dict:
    return connections.public(_checked(lambda: connections.check(app.home, m[1])))


def connection_remove(app, m, body) -> dict:
    _checked(lambda: connections.remove(app.home, m[1]))
    return {"ok": True}


def skill_list(app, m, body) -> dict:
    """lists: those of addons.py with skills; local: it comes with Mehteran (addons.LIBRARY)."""
    return {**skills.listing(app.home), "lists": [{"title": one["title"], "source": one["source"], "local": one.get("local") is True}
                                                  for key, one in addons.LISTS.items() if addons._kind(key) == "skill"]}


def skill_get(app, m, body) -> dict:
    return _checked(lambda: skills.detail(app.home, m[1]))


def skill_create(app, m, body) -> dict:
    return skills.write_own(app.home, body.get("name"), body.get("description"), body.get("text"), True)


def skill_update(app, m, body) -> dict:
    """{"enabled"} or {"always"}, or {"description", "text"} for a skill that the user wrote."""
    if "enabled" in body or "always" in body:
        return _checked(lambda: skills.switch(app.home, m[1], body))
    return _checked(lambda: skills.write_own(app.home, m[1], body.get("description"), body.get("text"), False))


def skill_remove(app, m, body) -> dict:
    _checked(lambda: skills.remove(app.home, m[1]))
    return {"ok": True}


def skill_find(app, m, body) -> dict:
    """{"source"}: a public repository on GitHub or a folder; nothing is kept yet."""
    return skills.find(app.home, body.get("source"))


def skill_file(app, m, body) -> dict:
    """{"skill", "file"}: one file as a model would read it; with "token", of a skill that skill_find showed."""
    return _checked(lambda: {"text": skills.file_text(app.home, body.get("skill"), body.get("file"), body.get("token"))})


def skill_add(app, m, body) -> dict:
    return {"skills": skills.add(app.home, body.get("token"), body.get("names"))}


def hook_list(app, m, body) -> dict:
    """library: the ready hooks that come with Mehteran (addons.LIBRARY)."""
    return {**hooks.listing(app.home), "library": addons.library_hooks()}


def hook_create(app, m, body) -> dict:
    return _checked(lambda: hooks.write(app.home, body))


def hook_update(app, m, body) -> dict:
    """{"allow": the mark of what the user saw} switches it on, {"allow": ""} off; else the fields of an own hook."""
    if "allow" in body:
        return _checked(lambda: hooks.allow(app.home, m[1], body["allow"]) if body["allow"] else hooks.stop(app.home, m[1]))
    return _checked(lambda: hooks.write(app.home, body, m[1]))


def hook_remove(app, m, body) -> dict:
    _checked(lambda: hooks.remove(app.home, m[1]))
    return {"ok": True}


def plugin_list(app, m, body) -> dict:
    """library: the folder of the plugins that come with Mehteran (addons.LIBRARY)."""
    return {**plugins.listing(app.home), "library": addons.LISTS["mehteran-plugins"]["source"]}


def plugin_find(app, m, body) -> dict:
    """{"source"}: a plugin, or a directory of plugins; nothing is kept yet."""
    return plugins.find(app.home, body.get("source"))


def plugin_pick(app, m, body) -> dict:
    return plugins.pick(app.home, body.get("token"), body.get("index"))


def plugin_file(app, m, body) -> dict:
    """{"file"} with "token" (and "skill"), or with "plugin": one that is installed."""
    return _checked(lambda: {"text": plugins.file_text(app.home, body.get("file"), body.get("token"), body.get("plugin"), body.get("skill"))})


def plugin_add(app, m, body) -> dict:
    return plugins.add(app.home, body.get("token"), body.get("skills"))


def plugin_connect(app, m, body) -> dict:
    """{"server", "values", "key"}: opens one server of the plugin, and keeps it when it answers."""
    return _checked(lambda: plugins.connect(app.home, m[1], body.get("server"), body.get("values") or {}, body.get("key") or ""))


def plugin_remove(app, m, body) -> dict:
    _checked(lambda: plugins.remove(app.home, m[1]))
    return {"ok": True}


def memory_get(app, m, body) -> dict:
    return memory.listing(app.home)


def memory_add(app, m, body) -> dict:
    return memory.add(app.home, body.get("text"))


def memory_set(app, m, body) -> dict:
    return memory.set_auto(app.home, body.get("auto"), body.get("auto_local"))


def memory_update(app, m, body) -> dict:
    if "text" not in body and "enabled" not in body:
        raise HTTPError(400, t("bad_request"))
    text = body.get("text")
    if text is not None and not isinstance(text, str):
        raise HTTPError(400, t("bad_request"))
    return _checked(lambda: memory.update(app.home, m[1], text, body.get("enabled")))


def memory_delete(app, m, body) -> dict:
    _checked(lambda: memory.delete(app.home, m[1]))
    return {"ok": True}


CONNECTION = r"([a-z0-9][a-z0-9-]{0,19})"
SKILL = r"([a-z0-9][a-z0-9-]{0,63})"


def routes(conv: str) -> list:
    return [
        ("GET", r"/api/chat", chat_list),
        ("POST", r"/api/chat", chat_create),
        ("POST", r"/api/chat/search", chat_search),
        ("GET", rf"/api/chat/{conv}", chat_get),
        ("PUT", rf"/api/chat/{conv}", chat_update),
        ("DELETE", rf"/api/chat/{conv}", chat_delete),
        ("POST", rf"/api/chat/{conv}/messages", chat_send),
        ("POST", rf"/api/chat/{conv}/state", chat_state),
        ("POST", rf"/api/chat/{conv}/cancel", chat_cancel),
        ("POST", rf"/api/chat/{conv}/steer", chat_steer),
        ("POST", rf"/api/chat/{conv}/approve", chat_approve),
        ("POST", rf"/api/chat/{conv}/retry", chat_retry),
        ("POST", rf"/api/chat/{conv}/team", chat_team),
        ("POST", rf"/api/chat/{conv}/undo", chat_undo),
        ("POST", rf"/api/chat/{conv}/diff", chat_diff),
        ("POST", rf"/api/chat/{conv}/open", chat_open),
        ("GET", r"/api/projects", project_list),
        ("POST", r"/api/projects", project_create),
        ("PUT", rf"/api/projects/{FACT}", project_update),
        ("DELETE", rf"/api/projects/{FACT}", project_remove),
        ("POST", rf"/api/projects/{FACT}/open", project_open),
        ("POST", r"/api/folders", folder_list),
        ("POST", r"/api/folders/new", folder_create),
        ("GET", r"/api/connections", connection_list),
        ("POST", r"/api/connections", connection_add),
        ("PUT", rf"/api/connections/{CONNECTION}", connection_update),
        ("POST", rf"/api/connections/{CONNECTION}/check", connection_check),
        ("DELETE", rf"/api/connections/{CONNECTION}", connection_remove),
        ("POST", r"/api/signin", signin_start),
        ("GET", r"/api/signin/([0-9a-f]{32})", signin_status),
        ("DELETE", r"/api/signin/([0-9a-f]{32})", signin_cancel),
        ("POST", r"/api/addon-list", addon_list),
        ("POST", r"/api/addon-card", addon_card),
        ("POST", r"/api/addon-look", addon_look),
        ("GET", r"/api/skills", skill_list),
        ("POST", r"/api/skills", skill_create),
        ("POST", r"/api/skill-find", skill_find),
        ("POST", r"/api/skill-file", skill_file),
        ("POST", r"/api/skill-add", skill_add),
        ("GET", rf"/api/skills/{SKILL}", skill_get),
        ("PUT", rf"/api/skills/{SKILL}", skill_update),
        ("DELETE", rf"/api/skills/{SKILL}", skill_remove),
        ("GET", r"/api/hooks", hook_list),
        ("POST", r"/api/hooks", hook_create),
        ("PUT", rf"/api/hooks/({hooks.ID})", hook_update),
        ("DELETE", rf"/api/hooks/({hooks.ID})", hook_remove),
        ("GET", r"/api/plugins", plugin_list),
        ("POST", r"/api/plugin-find", plugin_find),
        ("POST", r"/api/plugin-pick", plugin_pick),
        ("POST", r"/api/plugin-file", plugin_file),
        ("POST", r"/api/plugin-add", plugin_add),
        ("POST", rf"/api/plugins/{SKILL}/connect", plugin_connect),
        ("DELETE", rf"/api/plugins/{SKILL}", plugin_remove),
        ("GET", r"/api/memory", memory_get),
        ("POST", r"/api/memory", memory_add),
        ("PUT", r"/api/memory", memory_set),
        ("PUT", rf"/api/memory/{FACT}", memory_update),
        ("DELETE", rf"/api/memory/{FACT}", memory_delete),
    ]
