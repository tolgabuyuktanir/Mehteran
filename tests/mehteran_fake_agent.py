"""An agent that Mehteran does not know, for the tests: it speaks the Agent Client Protocol as its schema describes it (version 1).

python mehteran_fake_agent.py <how.json>: what it can do and how it behaves (HOW below, changed by the file, which is read at each start).
Each message that it gets is a line of <how.json>.log, and its environment is in <how.json>.env. It answers "Agent: <the last line of the prompt>".
"""

import json
import os
import subprocess
import sys
import time

HOW = {"version": "1.0", "protocol": 1, "modes": None, "resume": False, "sign_in": False, "silent": False, "slow": 0,
       "file": "asks",       # asks | writes (without a question) | talks (does nothing) | ignores (asks, and writes after a refusal) | odd (asks with no path)
       "command": "asks",    # asks | runs | talks
       "input": {},          # more of the input of a command
       "kind": "execute",    # what it calls a command
       "leaves": "",         # a file for the id of a program that it starts and leaves behind
       "floods": ""}         # updates (without an end) | line (one without an end) | deaf (reads nothing after the first message)
path = sys.argv[1]
with open(path, encoding="utf-8") as f:
    how = {**HOW, **json.load(f)}
log = open(path + ".log", "a", encoding="utf-8")
with open(path + ".env", "w", encoding="utf-8") as f:
    json.dump({**os.environ, "started in": os.getcwd()}, f)
if how["leaves"]:
    with open(how["leaves"], "w", encoding="utf-8") as f:
        f.write(str(subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).pid))
cwd, number = "", 0


def out(message):
    print(json.dumps({"jsonrpc": "2.0", **message}), flush=True)


def read():
    line = sys.stdin.readline()
    if not line:
        sys.exit(0)
    log.write(line)
    log.flush()
    return json.loads(line)


def update(**what):
    out({"method": "session/update", "params": {"sessionId": "s1", "update": what}})


def ask(call):
    """The call is told first, and the question names only its id, as the protocol allows."""
    global number
    number += 1
    update(sessionUpdate="tool_call", toolCallId=f"c{number}", status="pending", **call)
    out({"id": 1000 + number, "method": "session/request_permission", "params": {"sessionId": "s1", "toolCall": {"toolCallId": f"c{number}", "kind": None}, "options": [
        {"optionId": "ok", "name": "Allow", "kind": "allow_once"}, {"optionId": "no", "name": "Reject", "kind": "reject_once"}]}})
    return read()["result"]["outcome"].get("optionId") == "ok"


def done(call):
    """It says that the call is made; without a question before, it is told for the first time."""
    global number
    if how["file" if call["kind"] == "edit" else "command"] in ("writes", "runs"):
        number += 1
        update(sessionUpdate="tool_call", toolCallId=f"c{number}", status="pending", **call)
    update(sessionUpdate="tool_call_update", toolCallId=f"c{number}", status="completed")


def change(name):
    target = os.path.join(cwd, name)
    call = {"title": "Write a file", "kind": "edit", **({} if how["file"] == "odd" else {"locations": [{"path": target}]})}
    allowed = how["file"] in ("asks", "ignores", "odd") and ask(call)
    if allowed or how["file"] in ("writes", "ignores"):
        with open(target, "w", encoding="utf-8") as f:
            f.write("test")
        done(call)
    return allowed


def run(command):
    call = {"title": "Shell", "kind": how["kind"], "rawInput": {"command": command, **how["input"]}}
    allowed = how["command"] == "asks" and ask(call)
    if allowed or how["command"] == "runs":
        if command.startswith("mkdir "):
            os.makedirs(os.path.join(cwd, command.split()[-1]), exist_ok=True)
        done(call)
    return allowed


while True:
    message = read()
    while how["floods"] == "updates":
        update(sessionUpdate="agent_message_chunk", content={"type": "text", "text": "x" * 50})
    while how["floods"] == "line":
        sys.stdout.write("x" * 65536)
    if how["floods"] == "deaf":  # its questions are answered until the pipe is full
        for i in range(20000):
            out({"id": i + 1000, "method": "session/request_permission", "params": {"options": []}})
        time.sleep(60)
    method, params = message.get("method"), message.get("params") or {}
    if method == "initialize":
        out({"id": message["id"], "result": {"protocolVersion": how["protocol"], "agentInfo": {"name": "fake", "version": how["version"]},
                                             "agentCapabilities": {"sessionCapabilities": {"resume": {}} if how["resume"] else {}}}})
    elif method in ("session/new", "session/resume"):
        cwd = params["cwd"]
        if how["sign_in"]:
            out({"id": message["id"], "error": {"code": -32000, "message": "Authentication required"}})
            continue
        modes = {"modes": {"currentModeId": how["modes"][0], "availableModes": [{"id": m, "name": m} for m in how["modes"]]}} if how["modes"] else {}
        out({"id": message["id"], "result": {"sessionId": "s1", **modes}})
    elif method == "session/prompt":
        text = params["prompt"][0]["text"]
        last = text.strip().splitlines()[-1]
        time.sleep(how["slow"])
        if "create the file " in text:
            said = f"allowed: {change(text.split('create the file ')[1].split()[0])}"
        elif "run exactly this command" in text:
            said = f"allowed: {run(text.split('current folder: ')[1].splitlines()[0])}"
        elif last.startswith("EDIT "):
            said = f"allowed: {change(last[5:])}"
        elif last.startswith("RUN "):
            said = f"allowed: {run(last[4:])}"
        else:
            said = f"Agent: {last}"
        if not how["silent"]:
            update(sessionUpdate="agent_message_chunk", content={"type": "text", "text": said})
        out({"id": message["id"], "result": {"stopReason": "end_turn"}})
    elif "id" in message and method:
        known = method == "session/set_mode" and params["modeId"] in (how["modes"] or [])
        out({"id": message["id"], **({"result": {}} if known else {"error": {"code": -32601, "message": f"Method not found: {method}"}})})
