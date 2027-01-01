"""What other chats changed in a folder while a model works there: notes for it, each given once.

chat.py writes a note into the turn's folder (put). The model gets it with the result of its next tool call: Claude Code runs this
file as a PostToolUse hook (`python -I folder_news.py <folder of the notes>`, claude.py); for a model whose tools Mehteran runs,
worker.py calls take(). A note that nobody took is not lost: the next message of the chat names the same files.

Two tool calls may end at the same moment, each with a process of its own: who renames a note has it. Nothing here may disturb the
tool call, so every error is silent. Standard library only: it runs with -I, outside the package.
"""

import json
import os
import sys
import uuid


def put(folder, text: str) -> None:
    os.makedirs(folder, exist_ok=True)
    name = os.path.join(folder, uuid.uuid4().hex)
    with open(f"{name}.tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(f"{name}.tmp", f"{name}.txt")


def take(folder) -> str:
    """The notes that nobody has taken yet ("" for none)."""
    out = []
    try:
        for name in sorted(os.listdir(folder)):
            if name.endswith(".txt"):
                path = os.path.join(folder, name)
                try:
                    os.rename(path, f"{path}.taken")
                    with open(f"{path}.taken", encoding="utf-8") as f:
                        out.append(f.read())
                except OSError:  # another call has it
                    continue
    except OSError:  # no note was written
        pass
    return "\n\n".join(out)


def main() -> int:
    try:
        call = json.load(sys.stdin)
        if call.get("agent_id"):  # a helper that the model started: the note is for the model itself
            return 0
        text = take(sys.argv[1])
        if text:
            sys.stdout.reconfigure(encoding="utf-8")
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": text}}))
    except Exception:  # noqa: BLE001 - see above
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
