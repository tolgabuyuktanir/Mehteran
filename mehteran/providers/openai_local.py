"""A server with an OpenAI-compatible API at an address of this computer (LM Studio, llama.cpp's llama-server, vLLM, ...).

The address is the user's setting ([providers.openai-local] url = "http://127.0.0.1:1234/v1"); only a loopback host
is accepted (127.0.0.1, localhost, ::1), no proxy is used and no redirect is followed, so this adapter sends the text
to this computer only. The server itself may send it on: a gateway such as LiteLLM asks a cloud service. Mehteran cannot
see that, so the user says it (forwards = true); the server then counts as a cloud service with an API key: not local
(providers.destination) and not chosen by `auto` (providers.problem). The call is POST <url>/chat/completions with "stream": true (server-sent events), and
the text goes to the live log as it arrives. stdlib urllib only.

A chat turn sends the whole conversation as the messages list (chat, messages=): the server keeps no session."""

from __future__ import annotations

import ipaddress
import json
import re
import urllib.error
import urllib.request
from urllib.parse import urlparse

from .. import failures
from .base import Adapter, CallError, UsageLimit

LOOPBACK_NAMES = ("localhost",)


def loopback_url(url: str) -> str | None:
    """The url without a trailing "/", when it is http(s) to a loopback host on a port; else None."""
    try:
        parts = urlparse(str(url or "").strip())
        host = parts.hostname or ""
        port = parts.port
    except ValueError:
        return None
    if parts.scheme not in ("http", "https") or parts.username or parts.password or parts.query or parts.fragment:
        return None
    try:
        local = host in LOOPBACK_NAMES or ipaddress.ip_address(host).is_loopback
    except ValueError:
        local = False
    return parts.geturl().rstrip("/") if local and port else None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # a redirect could lead away from this computer
        return None


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect())


def _open(url: str, body: dict | None, timeout: float):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(url, data=data, method="POST" if data else "GET",
                                     headers={"Content-Type": "application/json", "Accept": "application/json"})
    return _OPENER.open(request, timeout=timeout)


class OpenAILocal(Adapter):
    id, name, vendor, tool, program = "openai-local", "Local OpenAI-compatible server", "OpenAI-compatible server", None, ""
    billing = "local"
    context = 8192
    concurrency = 1
    local = True
    cli = False
    chat_access = ("chat", "read", "edit")  # Mehteran runs the tools itself (mehteran/local_agent.py)
    chat_tools = True

    def list_models(self, url: str = "") -> list[str]:
        base = loopback_url(url)
        if not base:
            return []
        try:
            with _open(base + "/models", None, 3) as res:
                data = json.loads(res.read())
        except urllib.error.HTTPError as exc:
            exc.close()
            return []
        except (OSError, ValueError):
            return []
        return [str(m["id"]) for m in data.get("data") or [] if isinstance(m, dict) and isinstance(m.get("id"), str)][:200]

    def chat(self, url: str, model: str, prompt: str, system_prompt: str, timeout: float, on_text=None,
             messages: list | None = None) -> str:
        """The answer of one call; on_text(piece) gets the text as it streams. Raises CallError or UsageLimit.
        messages: a chat turn's whole conversation ([{role, content}], the system message first); it is sent instead
        of prompt and system_prompt."""
        answer, _ = self._talk(url, {"model": model or "default", "stream": True, "messages": messages or [
            {"role": "system", "content": system_prompt}, {"role": "user", "content": prompt}]}, timeout, on_text)
        if not answer:
            raise CallError("the local server gave an empty answer")
        return answer

    def step(self, url: str, model: str, messages: list[dict], tools: list[dict], timeout: float, on_text=None) -> tuple[str, list[dict], str]:
        """One answer in a turn with tools (mehteran/local_agent.py): (text, the calls that the model asks for, "")."""
        sent = []
        for m in messages:
            one = {"role": m["role"], "content": m.get("content") or ""}
            if m["role"] == "tool":
                one["tool_call_id"] = m["id"]
            if m.get("calls"):
                one["tool_calls"] = [{"id": c["id"], "type": "function", "function": {
                    "name": c["name"], "arguments": json.dumps(c["arguments"] if isinstance(c["arguments"], dict) else {}, ensure_ascii=False)}} for c in m["calls"]]
            sent.append(one)
        given = [{"type": "function", "function": {"name": tool["name"], "description": tool["description"], "parameters": tool["inputSchema"]}}
                 for tool in tools]
        text, calls = self._talk(url, {"model": model or "default", "stream": True, "messages": sent, **({"tools": given} if given else {})},
                                 timeout, on_text)
        return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip(), calls, ""

    @staticmethod
    def _talk(url: str, body: dict, timeout: float, on_text) -> tuple[str, list[dict]]:
        """(the text, the tool calls) of one streamed answer."""
        import time
        base = loopback_url(url)
        if not base:
            raise CallError("the local server's address must be http://127.0.0.1:<port>/... (Setup tab)")
        pieces: list[str] = []
        calls: dict[int, dict] = {}  # a call comes in pieces, with its place in the list
        try:
            with _open(base + "/chat/completions", body, timeout) as res:
                for raw in res:
                    line = raw.decode("utf-8", "replace").strip()
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        event = json.loads(data)
                    except ValueError:
                        continue
                    if event.get("error"):
                        raise CallError(str(event["error"])[:500])
                    for choice in event.get("choices") or []:
                        delta = (choice or {}).get("delta") or {}
                        for part in delta.get("tool_calls") or []:
                            asked = part.get("function") or {}
                            call = calls.setdefault(part.get("index") or 0, {"id": "", "name": "", "arguments": ""})
                            call["id"] = call["id"] or str(part.get("id") or "")
                            call["name"] += asked.get("name") or ""
                            call["arguments"] += asked.get("arguments") or ""
                        text = delta.get("content") or ""
                        if text:
                            pieces.append(text)
                            if on_text:
                                on_text(text)
        except urllib.error.HTTPError as e:
            with e:
                detail = e.read(2000).decode("utf-8", "replace")
            if e.code == 429 and not failures.is_credit(detail):
                raise UsageLimit(detail or "429 Too Many Requests", time.time() + 60) from None
            raise CallError(f"HTTP {e.code}: {detail[:500]}") from None
        except (OSError, ValueError) as e:
            raise CallError(f"the local server at {base} does not answer: {e}") from None
        found = []
        for n, call in sorted(calls.items()):
            try:
                arguments = json.loads(call["arguments"] or "{}")
            except ValueError:
                arguments = None  # the model is told
            found.append({"id": call["id"] or f"call_{n}", "name": call["name"], "arguments": arguments})
        return "".join(pieces).strip(), found
