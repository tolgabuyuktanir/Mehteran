"""A fake stable-diffusion.cpp (sd-cli) for the image tests: writes a small PNG to -o and the arguments it got to
args.json next to it. A prompt with FAIL fails with a message on stderr."""

import json
import sys
from pathlib import Path

args = sys.argv[1:]
out = Path(args[args.index("-o") + 1])
if "FAIL" in args[args.index("-p") + 1]:
    print("error: fake out of memory", file=sys.stderr)
    sys.exit(1)
(Path(sys.argv[0]).parent / "args.json").write_text(json.dumps(args), encoding="utf-8")
out.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 16)
