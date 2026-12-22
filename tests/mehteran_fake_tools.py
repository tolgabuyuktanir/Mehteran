"""Fake typst, pandoc, ffmpeg, whisper-cli and qpdf for the Mehteran converter tests: python mehteran_fake_tools.py
<tool> <args>. Each writes a small file that shows what it was asked to do.

- typst: the "PDF" is "%PDF-fake" and the Typst source; a source with FAIL_TYPST fails. With --format png, one
  "PNG" per page (pages split by "#pagebreak()"), named by the output's {0p}.
- pandoc: reading (--from odt|rtf) gives "# From pandoc" and the file's text; writing gives "FAKE-<format>", the
  metadata and the Markdown.
- ffmpeg copies the input; the video step's scene.wav is one second of silence (mono, 16 bit, 44100 Hz); an .mp4 output is an
  "ftyp" box and the input (the video step's frame list); -encoders lists libx264. whisper-cli writes "[<language>|<model file>] <text>" (SLOW in the text: waits 30 s).
- pdftotext fails on a "PDF" (a text file, pages split by form feeds) that contains BROKEN.
- qpdf writes the input with BROKEN replaced by FIXED and exits with 3 (written, with warnings)."""

import sys
import time
import wave
from pathlib import Path

tool, args = sys.argv[1], sys.argv[2:]


def value(flag: str) -> str:
    return args[args.index(flag) + 1]


if args == ["--version"]:
    print({"typst": "typst 0.15.1 (fake)", "pandoc": "pandoc 3.14", "qpdf": "qpdf version 12.4.2"}.get(tool, "1.0.0"))
elif tool == "typst":
    source, out = Path(args[-2]), Path(args[-1])
    text = source.read_text(encoding="utf-8")
    if "FAIL_TYPST" in text:
        print("error: fake failure", file=sys.stderr)
        sys.exit(1)
    fonts = value("--font-path") if "--font-path" in args else ""
    if "--format" in args and value("--format") == "png":
        pages = text.split("\n#pagebreak()\n")
        for n, page in enumerate(pages, 1):
            Path(str(out).replace("{0p}", str(n).zfill(len(str(len(pages)))))).write_text(f"PNG-fake\n{page}", encoding="utf-8")
    else:
        out.write_text(f"%PDF-fake fonts={fonts}\n{text}", encoding="utf-8")
elif tool == "pandoc":
    assert args[0] == "--sandbox", args
    source, out, kind = Path(args[-1]), Path(value("--output")), value("--to")
    if kind.startswith("gfm"):
        out.write_text("# From pandoc\n\n" + source.read_text(encoding="utf-8"), encoding="utf-8")
    else:
        meta = [args[i + 1] for i, a in enumerate(args) if a == "--metadata"]
        out.write_text(f"FAKE-{kind} {value('--from')} {' '.join(meta)}\n" + source.read_text(encoding="utf-8"), encoding="utf-8")
elif tool == "ffmpeg" and "-encoders" in args:
    print(" V....D libx264              libx264 H.264 / AVC / MPEG-4 AVC")
elif tool == "ffmpeg" and args[-1] == "scene.wav":
    with wave.open(args[-1], "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(44100)
        audio.writeframes(b"\x00\x00" * 44100)
elif tool == "ffmpeg" and args[-1].endswith(".mp4"):
    Path(args[-1]).write_bytes(b"\x00\x00\x00\x18ftypisom" + Path(value("-i")).read_bytes())
elif tool == "ffmpeg":
    Path(args[-1]).write_bytes(Path(value("-i")).read_bytes())
elif tool == "whisper-cli":
    text = Path(value("-f")).read_text(encoding="utf-8")
    if "SLOW" in text:
        time.sleep(30)
    Path(value("-of") + ".txt").write_text(f"[{value('-l')}|{Path(value('-m')).name}] {text}\n\n", encoding="utf-8")
elif tool == "pdftotext":  # as mehteran_fake_ocr.py, but a "PDF" with BROKEN in it cannot be read
    pdf, out = Path(args[-2]), Path(args[-1])
    if "BROKEN" in pdf.read_text(encoding="utf-8"):
        print("Syntax Error: Couldn't find trailer dictionary", file=sys.stderr)
        sys.exit(1)
    out.write_text(pdf.read_text(encoding="utf-8"), encoding="utf-8")
elif tool == "qpdf":
    source, out = Path(args[-2]), Path(args[-1])
    out.write_text(source.read_text(encoding="utf-8").replace("BROKEN", "FIXED"), encoding="utf-8")
    sys.exit(3)
