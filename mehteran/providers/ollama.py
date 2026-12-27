"""Ollama: models on this computer, through Ollama's HTTP API on 127.0.0.1 (mehteran/ollama.py). A model whose name
ends with ":cloud" runs on Ollama's servers: it is not local.

A chat turn sends the whole conversation as the messages list of /api/chat (mehteran.ollama.chat, messages=): the
server keeps no session. In a chat with a folder or with connections Mehteran runs the tools itself (mehteran/local_agent.py), for a
model that can call tools (mehteran.ollama.can_use_tools)."""

from __future__ import annotations

from .base import Adapter


class Ollama(Adapter):
    id, name, vendor, tool, program = "ollama", "Ollama", "Ollama", None, "ollama"  # local: the page says "stays here"
    billing = "local"
    context = 8192  # what Mehteran asks for by default (num_ctx)
    concurrency = 1
    local = True
    cli = False
    chat_access = ("chat", "read", "edit")
    chat_tools = True

    def list_models(self) -> list[str]:
        from mehteran import ollama
        found = [m for m in ollama.installed_models() if ollama.MODEL_RE.match(m["name"]) and m.get("capabilities") != ["embedding"]]
        # `auto:local` takes the first: one of Ollama's own library, and one that can use tools
        return [m["name"] for m in sorted(found, key=lambda m: ("/" in m["name"], "tools" not in (m.get("capabilities") or ["tools"])))]

    def without_tools(self) -> list[str]:
        """The installed models that cannot call tools: they only chat."""
        from mehteran import ollama
        return [m["name"] for m in ollama.installed_models() if m.get("capabilities") and "tools" not in m["capabilities"]]

    def login(self) -> dict:
        from mehteran import ollama
        return {"signed_in": True, "info": "", "billing": "local", "running": bool(ollama.installed_models())}

    def model_is_local(self, model: str) -> bool:
        return not is_cloud(model)


def is_cloud(model: str) -> bool:
    """Ollama's cloud models: "gpt-oss:120b-cloud", "qwen3-coder:480b-cloud", "deepseek-v3.1:671b-cloud", ":cloud"."""
    tag = (model or "").rpartition(":")[2]
    return tag == "cloud" or tag.endswith("-cloud")
