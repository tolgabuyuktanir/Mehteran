"""Fake MCP servers for the tests: a program (`python mehteran_mcp_fake.py <log>`) and an HTTP server (serve())."""

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

TOOLS = [{"name": "notes_read", "description": "Reads the note.", "inputSchema": {"type": "object", "properties": {}}, "annotations": {"readOnlyHint": True}},
         {"name": "notes_write", "description": "Writes the note.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}}}},
         {"name": "bad name!", "inputSchema": {}}]


def answer(message: dict, modern: bool = False) -> dict:
    method, params = message["method"], message.get("params") or {}
    if modern and method != "initialize" and "io.modelcontextprotocol/protocolVersion" not in (params.get("_meta") or {}):
        return {"error": {"code": -32022, "message": "no version"}}
    if method == "initialize" and not modern:
        return {"result": {"protocolVersion": params["protocolVersion"], "capabilities": {"tools": {}}, "serverInfo": {"name": "fake", "version": "1"}}}
    if method == "server/discover" and modern:
        return {"result": {"supportedVersions": ["2026-07-28"]}}
    if method == "tools/list":  # two pages
        return {"result": {"tools": TOOLS[1:]} if params.get("cursor") else {"tools": TOOLS[:1], "nextCursor": "2"}}
    if method == "tools/call":
        return {"result": {"content": [{"type": "text", "text": f"{params['name']} {json.dumps(params['arguments'])}"}, {"type": "image", "data": "x"}]}}
    return {"error": {"code": -32601, "message": "Method not found"}}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code: int, body: bytes = b"", **headers):
        self.send_response(code)
        for name, value in headers.items():
            self.send_header(name.replace("_", "-"), value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_DELETE(self):
        self.server.seen.append(("DELETE", {}, dict(self.headers)))
        self._send(200)

    def do_POST(self):
        fake = self.server
        message = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        fake.seen.append((message["method"], message.get("params") or {}, dict(self.headers)))
        if self.path == "/moved":
            return self._send(307, Location=f"http://127.0.0.1:{fake.server_port}/mcp")
        if fake.token and self.headers.get("Authorization") != f"Bearer {fake.token}":
            return self._send(401, b"no")
        if self.path == "/echo":
            return self._send(400, json.dumps({"id": message.get("id"), "error": {"message": f"bad {self.headers.get('Authorization')}"}}).encode())
        session = self.headers.get("Mcp-Session-Id")
        if session and session != fake.session:
            return self._send(404)
        if "id" not in message:
            return self._send(202)
        reply = {"jsonrpc": "2.0", "id": message["id"], **answer(message, fake.modern)}
        if fake.modern:
            return self._send(400 if "error" in reply else 200, json.dumps(reply).encode(), Content_Type="application/json")
        events = b'event: message\ndata: {"jsonrpc":"2.0","method":"notifications/message","params":{}}\n\ndata: ' + json.dumps(reply).encode() + b"\n\n"
        self._send(200, events, Content_Type="text/event-stream", Mcp_Session_Id=fake.session)


def serve(modern: bool = False, token: str = ""):
    """The server, in a thread; .seen has (method, params, headers) of each request."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.modern, server.token, server.session, server.seen = modern, token, "s1", []
    server.daemon_threads = True
    server.url = f"http://127.0.0.1:{server.server_port}/mcp"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main() -> None:
    log = open(sys.argv[1], "a", encoding="utf-8")
    for line in sys.stdin:
        message = json.loads(line)
        log.write(line)
        log.flush()
        if "id" in message:
            print("a line of a log", flush=True)
            print(json.dumps({"jsonrpc": "2.0", "id": message["id"], **answer(message)}), flush=True)


if __name__ == "__main__":
    main()
