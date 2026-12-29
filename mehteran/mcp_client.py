"""A client of the Model Context Protocol (modelcontextprotocol.io): the tools of a server that the user connected
(connections.py). Two ways to reach one: an address (Streamable HTTP) or a program (JSON-RPC lines on its stdin and stdout).

A server that knows `initialize` (protocol versions up to 2025-11-25) gets it. One that refuses it is asked the way of
version 2026-07-28: no session, and the version and the client in each request's _meta. Only tools are used; what a server
asks of the client (sampling, roots, elicitation) is refused.

Limits: only https, or http on this computer; no redirect is followed (the access token goes to the given address alone);
ANSWER_BYTES of one answer; the caller's seconds for each request. A program gets the few environment variables of ENV
and those the user gave, not the API keys of Mehteran's own environment. A secret never stands in an error text.
"""

from __future__ import annotations

import http.client
import json
import os
import queue
import signal
import subprocess
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

LEGACY, MODERN = "2025-11-25", "2026-07-28"
INFO = {"name": "mehteran", "version": "1"}
ANSWER_BYTES = 10 * 1024 * 1024
MAX_PAGES = 20
RESULT_CHARS = 80_000   # of one result, for a model
END_SECONDS = 2
ENV = ("HOME", "LOGNAME", "PATH", "SHELL", "TERM", "USER", "LANG", "LC_ALL", "TMPDIR", "SSL_CERT_FILE", "SSL_CERT_DIR", "HTTP_PROXY",
       "HTTPS_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "no_proxy", "APPDATA", "COMSPEC", "HOMEDRIVE", "HOMEPATH",
       "LOCALAPPDATA", "PATHEXT", "PROCESSOR_ARCHITECTURE", "PROGRAMFILES", "SYSTEMDRIVE", "SYSTEMROOT", "TEMP", "TMP", "USERNAME",
       "USERPROFILE", "WINDIR")


class McpError(Exception):
    """kind: "auth" (the token is missing or refused), "unreachable", "timeout", "program" (it did not start, or it ended),
    "protocol" (no MCP answer), "server" (the server's own error)."""

    def __init__(self, kind: str, detail: str = "", challenge: str = "") -> None:
        super().__init__(f"{kind}: {detail}" if detail else kind)
        self.kind, self.detail, self.challenge = kind, detail, challenge  # challenge: how the server wants a sign-in (mcp_signin.py)


def hide(text: str, secrets) -> str:
    """The text with "…" for each secret. Secrets that overlap in it go as one: replacing them in turn would leave a part of one."""
    hidden = bytearray(len(text))
    for secret in filter(None, secrets):
        at = text.find(secret)
        while at >= 0:
            hidden[at:at + len(secret)] = b"\1" * len(secret)
            at = text.find(secret, at + 1)
    return "".join("" if hidden[n] and n and hidden[n - 1] else "…" if hidden[n] else char for n, char in enumerate(text))


def address_problem(url: str) -> bool:
    """Not an address that the client opens: https, or http on this computer; no name or password in it."""
    try:
        parts = urlsplit(url)
        host, _ = parts.hostname or "", parts.port
    except ValueError:
        return True
    return not host or "@" in parts.netloc or any(c.isspace() or ord(c) < 32 for c in url) or not (
        parts.scheme == "https" or (parts.scheme == "http" and host in ("localhost", "127.0.0.1", "::1")))


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class _Http:
    """One POST for each message. `session` and `version` go into the headers of the later ones."""

    def __init__(self, url: str, headers: dict) -> None:
        if address_problem(url):
            raise McpError("unreachable", "the address must start with https://")
        self.url, self.headers = url, headers
        self.session, self.version = "", ""
        local = urlsplit(url).scheme == "http"  # this computer: never through a proxy
        self.opener = urllib.request.build_opener(_NoRedirect(), *([urllib.request.ProxyHandler({})] if local else []))

    def _open(self, data: bytes | None, more: dict, seconds: float, method: str = "POST"):
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", "User-Agent": "mehteran",
                   **({"MCP-Protocol-Version": self.version} if self.version else {}),
                   **({"Mcp-Session-Id": self.session} if self.session else {}), **more, **self.headers}
        return self.opener.open(urllib.request.Request(self.url, data=data, headers=headers, method=method), timeout=max(0.1, seconds))

    def send(self, message: dict, seconds: float, more: dict | None = None) -> dict | None:
        """The response to a request; None for a notification."""
        end = time.monotonic() + seconds
        try:
            with self._open(json.dumps(message).encode(), more or {}, seconds) as answer:
                self.session = answer.headers.get("Mcp-Session-Id") or self.session
                if "id" not in message:
                    return None
                if "text/event-stream" in (answer.headers.get("Content-Type") or ""):
                    return self._events(answer, message["id"], end)
                return _response(self._read(answer, end), message["id"])
        except urllib.error.HTTPError as e:
            with e:
                try:
                    body = e.read(20_000)
                except OSError:
                    body = b""
            if e.code in (401, 403):
                raise McpError("auth", f"HTTP {e.code}", str(e.headers.get("WWW-Authenticate") or "")[:4000]) from None
            if e.code == 404 and self.session:
                raise McpError("session", "") from None
            try:
                return _response(body, message.get("id"))  # a JSON-RPC error comes with a status of its own
            except McpError:
                raise McpError("protocol", f"HTTP {e.code}") from None
        except TimeoutError:
            raise McpError("timeout") from None
        except (OSError, http.client.HTTPException, ValueError) as e:
            reason = getattr(e, "reason", e)
            if isinstance(reason, TimeoutError):
                raise McpError("timeout") from None
            raise McpError("unreachable", str(reason) or type(e).__name__) from None

    @staticmethod
    def _read(answer, end: float) -> bytes:
        return b"".join(_pieces(answer, end))

    @staticmethod
    def _events(answer, number: int, end: float) -> dict:
        """The response in a stream of server-sent events; what else the server sends is left out."""
        data = []
        for line in _lines(_pieces(answer, end)):
            if line.startswith(b"data:"):
                data.append(line[5:].strip())
            elif not line.strip() and data:
                try:
                    return _response(b"\n".join(data), number)
                except McpError:
                    data = []
        return _response(b"\n".join(data), number)

    def close(self) -> None:
        if self.session:
            try:
                self._open(None, {}, END_SECONDS, "DELETE").close()
            except (OSError, http.client.HTTPException, ValueError):
                pass


def _pieces(answer, end: float):
    """The answer as it arrives, until `end` and up to ANSWER_BYTES, also from a server that sends one byte at a time."""
    size, wire = 0, getattr(getattr(getattr(answer, "fp", None), "raw", None), "_sock", None)
    while not answer.isclosed():  # it closes itself after its last byte
        left = end - time.monotonic()
        if left <= 0:
            raise McpError("timeout")
        if wire is not None:
            wire.settimeout(left)
        piece = answer.read1(65_536)
        if not piece:
            return
        size += len(piece)
        if size > ANSWER_BYTES:
            raise McpError("protocol", "the answer is too large")
        yield piece


def _lines(pieces):
    held = []
    for piece in pieces:
        *whole, rest = piece.split(b"\n")
        for part in whole:
            yield b"".join([*held, part])
            held = []
        held.append(rest)
    yield b"".join(held)


def _response(body: bytes, number) -> dict:
    """The response with this id in a JSON text. An error without an id is the answer to a request that was not read."""
    try:
        found = json.loads(body)
    except ValueError:
        raise McpError("protocol", "the answer is not JSON") from None
    for item in found if isinstance(found, list) else [found]:
        if isinstance(item, dict) and (item.get("id") == number or item.get("id") is None) and ("result" in item or "error" in item):
            return item
    raise McpError("protocol", "no answer to the request")


class _Program:
    """The server's process. Several threads may wait for answers at once."""

    def __init__(self, command: list[str], env: dict, cwd: Path) -> None:
        from .common import system
        self.waiting: dict[int, queue.Queue] = {}
        self.lock, self.errors, self.ended = threading.Lock(), [], False
        self.session, self.version = "", ""
        cwd.mkdir(parents=True, exist_ok=True)
        try:
            self.proc = subprocess.Popen(system.resolve(command), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", cwd=cwd,
                                         env={**{name: os.environ[name] for name in ENV if name in os.environ}, **env},
                                         **system.new_process_group())
        except (OSError, ValueError) as e:
            raise McpError("program", getattr(e, "strerror", None) or str(e)) from None
        threading.Thread(target=self._read_errors, daemon=True).start()
        threading.Thread(target=self._read, daemon=True).start()

    def _read_errors(self) -> None:
        with self.proc.stderr as err:
            while line := err.readline(10_000):
                self.errors = [*self.errors[-19:], line]

    def _read(self) -> None:
        with self.proc.stdout as out:
            while line := out.readline(ANSWER_BYTES):
                try:
                    message = json.loads(line)
                except ValueError:  # a program that also prints its log here
                    continue
                if not isinstance(message, dict):
                    continue
                if "method" in message:
                    if "id" in message:
                        self._write({"id": message["id"], **({"result": {}} if message["method"] == "ping" else
                                                              {"error": {"code": -32601, "message": "Method not found"}})})
                    continue
                with self.lock:
                    box = self.waiting.get(message.get("id"))
                if box:
                    box.put(message)
        with self.lock:
            self.ended = True
            boxes = list(self.waiting.values())
        for box in boxes:
            box.put(None)

    def _write(self, message: dict) -> None:
        with self.lock:
            try:
                self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
                self.proc.stdin.flush()
            except (OSError, ValueError):  # it ended: the reader says so
                pass

    def send(self, message: dict, seconds: float, more: dict | None = None) -> dict | None:
        if "id" not in message:
            self._write(message)
            return None
        box: queue.Queue = queue.Queue()
        with self.lock:
            if self.ended:
                box.put(None)
            self.waiting[message["id"]] = box
        self._write(message)
        try:
            answer = box.get(timeout=max(0.1, seconds))
        except queue.Empty:
            self._write({"method": "notifications/cancelled", "params": {"requestId": message["id"], "reason": "timeout"}})
            raise McpError("timeout") from None
        finally:
            with self.lock:
                self.waiting.pop(message["id"], None)
        if answer is None:
            time.sleep(0.1)  # the last lines of its error output
            raise McpError("program", "".join(self.errors).strip() or f"it ended (code {self.proc.poll()})")
        return answer

    def close(self) -> None:
        from .common import system
        try:
            self.proc.stdin.close()
        except OSError:
            pass
        try:
            self.proc.wait(END_SECONDS)
        except subprocess.TimeoutExpired:
            pass
        if system.IS_WINDOWS:
            system.stop_tree(self.proc.pid)
        else:  # the whole group, also when its first program has ended: the server behind npx
            try:
                os.killpg(self.proc.pid, signal.SIGTERM)
            except (ProcessLookupError, PermissionError):
                pass
        try:
            self.proc.wait(END_SECONDS)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()


class Client:
    """An open connection. server: {"url", "headers"} or {"command", "env", "cwd"}; "secrets": texts that no error may show.
    seconds: for the steps until the server is ready."""

    def __init__(self, server: dict, seconds: float) -> None:
        self.server, self.modern = server, False
        self.number, self.lock = 0, threading.Lock()
        end = time.monotonic() + seconds
        try:
            self.wire = _Http(server["url"], server.get("headers") or {}) if server.get("url") else \
                _Program(server["command"], server.get("env") or {}, Path(server["cwd"]))
        except McpError as e:
            raise self._clean(e) from None
        try:
            self._start(end)
        except BaseException:
            self.close()
            raise

    def _start(self, end: float) -> None:
        try:
            opened = self.request("initialize", {"protocolVersion": LEGACY, "capabilities": {}, "clientInfo": INFO}, end - time.monotonic())
            self.wire.version = str(opened.get("protocolVersion") or LEGACY)
            self.wire.send({"jsonrpc": "2.0", "method": "notifications/initialized"}, max(0.1, end - time.monotonic()))
        except McpError as first:
            if first.kind not in ("server", "protocol"):
                raise
            self.modern, self.wire.session, self.wire.version = True, "", MODERN
            try:
                self.request("server/discover", {}, end - time.monotonic())
            except McpError:
                raise first from None

    def _clean(self, error: McpError) -> McpError:
        detail = error.detail
        detail = hide(detail, self.server.get("secrets") or [])
        detail = " ".join(detail.split())  # cut after the secrets are out: a cut one would not be found
        return McpError(error.kind, detail[-600:] if error.kind == "program" else detail[:600], error.challenge)

    def request(self, method: str, params: dict, seconds: float) -> dict:
        with self.lock:
            self.number += 1
            number = self.number
        more = {}
        if self.modern:
            params = {**params, "_meta": {"io.modelcontextprotocol/protocolVersion": MODERN, "io.modelcontextprotocol/clientInfo": INFO,
                                          "io.modelcontextprotocol/clientCapabilities": {}}}
            more = {"Mcp-Method": method, **({"Mcp-Name": params["name"]} if method == "tools/call" else {})}
        if seconds <= 0:
            raise McpError("timeout")
        try:
            answer = self.wire.send({"jsonrpc": "2.0", "id": number, "method": method, "params": params}, seconds, more) or {}
        except McpError as e:
            raise self._clean(e) from None
        if "error" in answer:
            error = answer["error"]
            raise self._clean(McpError("server", str(error.get("message") if isinstance(error, dict) else error)))
        return answer["result"] if isinstance(answer.get("result"), dict) else {}

    def tools(self, seconds: float) -> list[dict]:
        out, cursor, end = [], None, time.monotonic() + seconds
        for _ in range(MAX_PAGES):
            page = self.request("tools/list", {"cursor": cursor} if cursor else {}, end - time.monotonic())
            out += [tool for tool in page.get("tools") or [] if isinstance(tool, dict)]
            cursor = page.get("nextCursor")
            if not cursor:
                break
        return out

    def call(self, name: str, arguments: dict, seconds: float) -> tuple[str, bool]:
        """(the result as text, is it an error)."""
        result = self.request("tools/call", {"name": name, "arguments": arguments}, seconds)
        if result.get("resultType") == "input_required":
            return "The tool asks for more input from the user. Mehteran cannot give it.", True
        return result_text(result), result.get("isError") is True

    def close(self) -> None:
        self.wire.close()


def result_text(result: dict) -> str:
    parts = []
    for item in result.get("content") or []:
        if not isinstance(item, dict):
            continue
        inner = item.get("resource") if isinstance(item.get("resource"), dict) else {}
        if isinstance(item.get("text"), str):
            parts.append(item["text"])
        elif isinstance(inner.get("text"), str):
            parts.append(inner["text"])
        elif item.get("type") == "resource_link":
            parts.append(f"[{item.get('name') or 'link'}: {item.get('uri')}]")
        else:
            parts.append(f"[{item.get('type') or 'content'} left out: only text is shown]")
    if not parts and result.get("structuredContent") is not None:
        parts.append(json.dumps(result["structuredContent"], ensure_ascii=False))
    text = "\n\n".join(parts)
    return text if len(text) <= RESULT_CHARS else f"{text[:RESULT_CHARS]}\n[The result was cut here. Ask for a smaller part.]"
