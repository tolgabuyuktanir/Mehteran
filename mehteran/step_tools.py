"""The user's connections (connections.py) and skills (skills.py) in the AI steps of a workflow: ai.cli with `connections` or `skills`.

- A workflow only names them, by the id that they have in Mehteran. What the user does not have yet is found before the run starts
  (missing()), and the window of ui/needs.js offers it; nothing is added by itself.
- Nobody reads along with a run, so a step has only the tools that read. The model of a step sees the workflow's own texts too, and a text
  could make it send them out by a service: the user allows the connections of a workflow once (allow()). The permission is for the workflow's
  id and these connections: one more asks again, and so does an imported file (forget()). It is checked again at each step.
- A step has one connection, or only such as hold nothing of the user's own (connections.apart): the same rule as for a scheduled chat.
- The call is a chat turn of one message (worker.py, chat): the same tool server, and the same checks at each call.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

from . import connections, nodes, schema, skills
from . import providers as adapters
from .i18n import t

ALLOWED = "workflow-connections.json"  # {workflow id: [the ids that the user allowed]}
SYSTEM = "Nobody reads along with this step: do not ask back. When a tool fails, say in your answer what is missing; never invent its result."
ABOUT = {"github": "repositories, issues and pull requests of GitHub", "exa": "searches the web and reads pages", "context7": "current documentation of code libraries",
         "deepwiki": "explains public GitHub repositories", "hugging-face": "models, datasets and papers", "microsoft-learn": "Microsoft's documentation"}
DRAFT = """\
- An ai.cli step can read from services: config.connections is a list of ids, config.skills a list of skills that say how to do the work.
  Leave both out unless the task needs one, for example current facts from the web or the issues of a repository. The model only reads
  there and changes nothing. Give a step one connection. Only these may be together in one step: {own}.
  Tell it in the prompt what to look up and to name its sources. Only ids of these lists:
  connections: {connections}
  skills: {skills}
"""


def for_draft(home: Path) -> str:
    """The rule for a model that writes a workflow (drafting.py): what a step can name, also the catalogue, which the start offers to add."""
    have = {i: ABOUT.get(i) or ", ".join(tool["name"] for tool in c["tools"] if tool["read"])[:120] for i, c in usable(home).items()}
    known = [f"{item['name']} ({' '.join(item['description'].split())[:120]})" for item in skills.enabled(home)[:20]]
    return DRAFT.format(own=", ".join(i for i in ABOUT if i != "github"), connections="; ".join(f"{i} ({about})" for i, about in {**ABOUT, **have}.items()), skills="; ".join(known) or "(none)")


def wanted(wf: schema.Workflow, kind: str) -> dict[str, list[str]]:
    """{id: [the steps that name it]}. kind: "connections" or "skills"."""
    found: dict[str, list[str]] = {}
    for node_id in wf.order:
        for name in (wf.nodes[node_id].get("config") or {}).get(kind) or []:
            found.setdefault(name, []).append(node_id)
    return found


def usable(home: Path) -> dict[str, dict]:
    """{id: connection} of those that a step can use."""
    return {c["id"]: c for c in connections.active(home, (), True, "chat")}


def _allowed(home: Path) -> dict:
    data = connections._read(home, ALLOWED)
    return data if isinstance(data, dict) else {}


def missing(home: Path, wf: schema.Workflow) -> dict:
    """What a start has to ask for: {"connections": [{"id", "name", "steps", "state", "add"}], "skills": [{"id", "steps"}], "allow": [names]}.
    state: "missing", "off" (switched off) or "unusable" (none of its tools reads, or it works in a project's folder). add: one click adds it.
    allow: the connections that the user did not allow for this workflow yet, when all are there."""
    needed, there, have = wanted(wf, "connections"), usable(home), {c["id"]: c for c in connections.load(home)}
    catalogue = {e["id"]: e for e in connections.CATALOGUE}

    def titles(steps: list[str]) -> list:
        return [wf.nodes[n].get("label") or n for n in steps]
    rows = [{"id": i, "name": (have.get(i) or catalogue.get(i) or {}).get("name") or i, "steps": titles(steps),
             "state": "missing" if i not in have else "unusable" if have[i].get("enabled") is True else "off",
             "add": i not in have and i in catalogue and not catalogue[i].get("key")}
            for i, steps in needed.items() if i not in there]
    known = {item["name"] for item in skills.enabled(home)} if wanted(wf, "skills") else set()
    return {"connections": rows, "skills": [{"id": name, "steps": titles(steps)} for name, steps in wanted(wf, "skills").items() if name not in known],
            "allow": [] if rows or set(needed) <= set(_allowed(home).get(wf.id) or []) else [there[i]["name"] for i in needed]}


def allow(home: Path, wf: schema.Workflow) -> None:
    with connections._writing(home, "workflow-connections"):
        connections._write(home, ALLOWED, {**_allowed(home), wf.id: sorted(wanted(wf, "connections"))})


def forget(home: Path, workflow_id: str = "", connection_id: str = "") -> None:
    """A workflow or a connection is gone: another one may get its id."""
    if workflow_id in _allowed(home) or any(connection_id in ids for ids in _allowed(home).values()):
        with connections._writing(home, "workflow-connections"):
            connections._write(home, ALLOWED, {k: [i for i in ids if i != connection_id] for k, ids in _allowed(home).items() if k != workflow_id})


def takes_tools(cfg: dict, name: str) -> bool:
    """Can a call of this model use connections? cfg: {"providers": ...} of the run."""
    provider, model, _ = adapters.split(name)
    spec = cfg["providers"].get(provider) or {}
    if spec.get("api") == "ollama":
        from . import ollama
        return ollama.can_use_tools(model or spec.get("model") or "")
    adapter = adapters.ADAPTERS.get(spec.get("adapter") or "")
    return bool(adapter) and adapter.chat_tools


def problems(home: Path, wf: schema.Workflow, models: dict[str, str], cfg: dict, local_only: bool) -> list:
    """Why a run cannot start. models: {step: its model}."""
    found, out = missing(home, wf), []
    out += [t("step_connection_missing", name=row["name"]) for row in found["connections"]]
    out += [t("step_skill_missing", name=row["id"]) for row in found["skills"]]
    out += [t("step_connections_ask", names=", ".join(found["allow"]))] if found["allow"] else []
    there = usable(home)
    for node_id in dict.fromkeys(n for steps in wanted(wf, "connections").values() for n in steps):
        if together := _together(home, there, wf.nodes[node_id]["config"]["connections"]):
            out.append(f"nodes.{node_id}: {together}")
        if local_only:
            out.append(f"nodes.{node_id}: {t('step_connections_local')}")
        elif models.get(node_id) and not takes_tools(cfg, models[node_id]):
            out.append(f"nodes.{node_id}: {t('step_connections_model', name=models[node_id])}")
    return out


def _together(home: Path, there: dict[str, dict], names: list[str]) -> str:
    """Why one step cannot have these connections together, or ""."""
    found = [there[name] for name in names if name in there]
    return "" if connections.apart(home, found) else t("step_connections_apart", names=", ".join(c["name"] for c in found))


def skill_part(ctx: nodes.Ctx) -> str:
    """The skills of the step, before its instruction."""
    names = ctx.config.get("skills") or []
    home = ctx.run_dir.parent.parent
    if names and (gone := set(names) - {item["name"] for item in skills.enabled(home)}):
        raise nodes.NodeError(t("step_skill_missing", name=", ".join(sorted(gone))))
    return f"{skills.given(home, names, _chars(ctx) // 4)}\n\n" if names else ""


def _chars(ctx: nodes.Ctx) -> int:
    from .engine import model_context
    from .ollama import CHARS_PER_TOKEN
    provider, model, _ = adapters.split(ctx.provider)
    return model_context(ctx.provider_cfg["providers"].get(provider) or {}, model) * CHARS_PER_TOKEN


def chat(ctx: nodes.Ctx, prompt: str, stem: str) -> dict | None:
    """The `chat` of nodes.ask_model for a step with connections; None for a step without."""
    names = ctx.config.get("connections") or []
    if not names:
        return None
    home = ctx.run_dir.parent.parent
    there = usable(home)
    if gone := [name for name in names if name not in there]:
        raise nodes.NodeError(t("step_connection_missing", name=", ".join(gone)))
    # Again after the start: a run that goes on later, or a connection that has a token or belongs to something else since.
    workflow = schema.parse((ctx.run_dir / "workflow.yaml").read_text(encoding="utf-8")).id
    if not set(names) <= set(_allowed(home).get(workflow) or []):
        raise nodes.NodeError(t("step_connections_ask", names=", ".join(there[name]["name"] for name in names)))
    if together := _together(home, there, names):
        raise nodes.NodeError(together)
    if not takes_tools(ctx.provider_cfg, ctx.provider):  # also after another model took over
        raise nodes.NodeError(t("step_connections_model", name=ctx.provider))
    provider, model, _ = adapters.split(ctx.provider)
    spec = ctx.provider_cfg["providers"][provider]
    given = connections.serve(home, ctx.node_dir / f"{stem}.tools", [there[name] for name in names], True)
    system = " ".join((adapters.SYSTEM_PROMPT, given["system"], SYSTEM))
    work = ctx.node_dir / "work"
    work.mkdir(parents=True, exist_ok=True)
    result = ctx.node_dir / f"{stem}.result.json"
    result.unlink(missing_ok=True)
    out = {"system": system, "access": "chat", "folder": "", "cwd": str(work), "unattended": True, "tools": given,
           "session": {"id": str(uuid.uuid4()) if spec.get("adapter") == "claude" else "", "resume": False},
           "stream": str(ctx.node_dir / f"{stem}.stream.txt"), "result": str(result)}
    if spec.get("api") == "ollama" or spec.get("adapter") == "openai-local":  # Mehteran runs the tools (local_agent.py)
        from .engine import model_context
        out |= {"messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}], "context": model_context(spec, model)}
    return out


def ended(ctx: nodes.Ctx, chat: dict) -> None:
    """After the call: the used tools go to the run's log, and the conversation that the tool stored is removed."""
    try:
        found = json.loads(Path(chat["result"]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    names = list(dict.fromkeys(connections.shown(ctx.run_dir.parent.parent, str(name)[:80]) for name in (found.get("tools") or [])[:50]))
    if ctx.progress:
        ctx.progress(t("step_tools_used", names=", ".join(names)) if names else t("step_tools_unused"))
    adapter = adapters.ADAPTERS.get(ctx.provider_cfg["providers"][adapters.split(ctx.provider)[0]].get("adapter") or "")
    if adapter and found.get("session"):
        adapter.forget(str(found["session"]))
