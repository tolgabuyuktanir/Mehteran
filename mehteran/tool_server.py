"""The MCP server that gives a chat turn the tools of the user's connections, those for the tasks of other models (asks.py)
those for the other chats of the project (project_chats.py), its documents (doc_search.py) and the map of its code (code_map.py), the user's skills (skills.py), what can be added (addons.py) and Python in a sandbox (chat_code.py): `python -I tool_server.py <tools.json>`.

The command-line tool of the turn (Claude Code, Codex, Antigravity) starts it and speaks MCP over stdio, one JSON-RPC message
on each line. tools.json (connections.serve) names the data folder, the connections and whether only reading is allowed;
connections.Calls opens them and checks each call. A call
for a task goes through files to Mehteran. It ends when stdin ends or the tool stops it.
"""

import json
import signal
import sys
import threading
from pathlib import Path

PROTOCOL = "2025-06-18"
out_lock = threading.Lock()


def send(message: dict) -> None:
    with out_lock:
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
        sys.stdout.flush()


def call(calls, request_id, params: dict) -> None:
    arguments = params.get("arguments")
    try:
        text, failed = calls.call(str(params.get("name")), arguments if isinstance(arguments, dict) else {})
    except Exception as e:  # noqa: BLE001 - the model gets the reason, the server stays
        text, failed = f"The call failed: {type(e).__name__}", True
    try:
        send({"id": request_id, "result": {"content": [{"type": "text", "text": text}], "isError": failed}})
    except (OSError, ValueError):  # the tool ended meanwhile
        pass


def main() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # -I leaves the package out
    from mehteran.connections import Calls
    for stream in (sys.stdin, sys.stdout):  # a Windows code page would break the JSON
        stream.reconfigure(encoding="utf-8", newline="\n")
    calls = Calls.of(sys.argv[1])

    def stop(*_) -> None:
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, stop)
    try:
        for line in sys.stdin:
            try:
                message = json.loads(line)
            except ValueError:
                send({"id": None, "error": {"code": -32700, "message": "parse error"}})
                continue
            if not isinstance(message, dict) or "id" not in message or "method" not in message:
                continue  # a notification or a response: nothing to answer
            request_id, method = message["id"], message["method"]
            params = message.get("params") if isinstance(message.get("params"), dict) else {}
            if method == "initialize":
                version = params.get("protocolVersion")
                send({"id": request_id, "result": {"protocolVersion": version if isinstance(version, str) else PROTOCOL,
                                                   "capabilities": {"tools": {}}, "serverInfo": {"name": "mehteran", "version": "1"}}})
            elif method == "ping":
                send({"id": request_id, "result": {}})
            elif method == "tools/list":
                send({"id": request_id, "result": {"tools": [*calls.own_tools(), *calls.listing()]}})
            elif method == "tools/call":
                threading.Thread(target=call, args=(calls, request_id, params), daemon=True).start()
            else:
                send({"id": request_id, "error": {"code": -32601, "message": "method not found"}})
    finally:
        calls.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
