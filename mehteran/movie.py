"""The video step (nodes "video.make"): the pictures of the connected image steps and a narration text become one MP4
with the subtitles drawn in, and an .srt file of the same subtitles.

- Scenes: each picture is a scene, in the order of its connection. The text is split into paragraphs, and the
  paragraphs are shared out over the scenes in order: one paragraph per picture when the counts match. With no
  picture, each paragraph is a scene on a dark ground; a picture with no paragraph left is shown for a moment.
- Narration: "local" speaks with this computer's voice (macOS `say` or eSpeak NG, video.narration_voice),
  "elevenlabs" with ElevenLabs (the key of Setup → Image and video services), "none" leaves it silent: a scene then
  lasts as long as its text takes to read.
- Subtitles: each scene's text in cues of at most about two lines, timed by their share of the scene's narration.
- Frames: Typst draws each cue as one frame (the picture filling it, the cue in a dark band near the bottom; Typst
  reads PNG, JPEG and SVG and shapes every script; every text goes in as a string). FFmpeg makes the MP4 (H.264 and
  AAC, or what this FFmpeg has) from the frames and the narration.
"""

from __future__ import annotations

import hashlib
import html
import re
import shutil
import subprocess
import tempfile
import threading
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from . import typst
from .i18n import t
from .localtools import ToolError, run

SHAPES = {"wide": (1280, 720), "tall": (720, 1280), "square": (1080, 1080)}
MAX_SCENES = 40
MAX_TEXT = 20000         # characters of the whole narration
MAX_SCENE_TEXT = 2500    # characters of one scene (one call of a voice)
CUE_CHARS = 84           # characters of one subtitle
PAUSE = 0.4              # seconds of silence after each scene
QUIET_SCENE = 2.5        # seconds of a scene without text, and the least of a scene without narration
READING = 15             # characters a second, for a scene without narration (a CJK character counts as three)
RATE = 44100
STEP_TIMEOUT = 600       # seconds of one program run
PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".svg"}


class VideoError(ValueError):
    pass


@dataclass
class Scene:
    picture: Path | None
    text: str


def plain(paragraph: str) -> str:
    """A paragraph as it is spoken: without Markdown marks (headings, list marks, emphasis, links)."""
    text = re.sub(r"^\s{0,3}(#{1,6}\s+|[-*+]\s+|\d{1,3}[.)]\s+|>\s?)", "", paragraph, flags=re.M)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    for _ in range(2):  # twice: ***bold and italic***
        text = re.sub(r"(\*\*|\*|`)(?=\S)(.+?)(?<=\S)\1", r"\2", text)
        text = re.sub(r"(?<!\w)(__|_)(?=\S)(.+?)(?<=\S)\1(?!\w)", r"\2", text)  # not in snake_case
    return " ".join(text.split())


def paragraphs_of(text: str) -> list[str]:
    """The paragraphs as they are spoken. A heading belongs to the paragraph after it, so it takes no picture of its
    own; a rule (---) is not spoken."""
    out, heading = [], ""
    for part in re.split(r"\n\s*\n", text.replace("\r\n", "\n")):
        part = re.sub(r"^\s*([-*_])(\s*\1){2,}\s*$", "", part, flags=re.M).strip()
        spoken = plain(part)
        if not spoken:
            continue
        if re.fullmatch(r"#{1,6}\s.*", part):
            heading += spoken + "\n\n"
        else:
            out.append(heading + spoken)
            heading = ""
    return out + ([heading.strip()] if heading else [])


def scenes(text: str, pictures: list[Path]) -> list[Scene]:
    paragraphs = paragraphs_of(text)
    if not pictures:
        return [Scene(None, p) for p in paragraphs]
    count, extra = divmod(len(paragraphs), len(pictures))
    out, start = [], 0
    for n, picture in enumerate(pictures):
        end = start + count + (1 if n < extra else 0)
        out.append(Scene(picture, "\n\n".join(paragraphs[start:end])))
        start = end
    return out


def cues(text: str) -> list[str]:
    """A scene's text as subtitles: sentence by sentence (a paragraph, a heading too), a long sentence in parts of
    about the same length, each of at most CUE_CHARS characters."""
    out = []
    for sentence in re.split(r"\n\s*\n|(?<=[.!?…؟])\s+|(?<=[。！？])\s*", text):
        line, target = "", len(sentence) / -(-len(sentence) // CUE_CHARS) if sentence else 0
        for word in sentence.split():
            while len(word) > CUE_CHARS:  # a script without spaces (Chinese, Japanese)
                if line:
                    out.append(line)
                    line = ""
                out.append(word[:CUE_CHARS])
                word = word[CUE_CHARS:]
            if line and (len(line) + 1 + len(word) > CUE_CHARS or len(line) + len(word) / 2 >= target):
                out.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        if line:
            out.append(line)
    return out


def srt_time(seconds: float) -> str:
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def _silence(seconds: float) -> bytes:
    return b"\x00\x00" * round(seconds * RATE)


def _wav_frames(path: Path) -> bytes:
    with wave.open(str(path), "rb") as audio:
        if (audio.getnchannels(), audio.getsampwidth(), audio.getframerate()) != (1, 2, RATE):
            raise VideoError(t("video_failed", error="audio format"))
        return audio.readframes(audio.getnframes())


def encoder(ffmpeg: Path) -> list[str]:
    """The video encoder of this FFmpeg: H.264 when it has one (libx264, OpenH264, VideoToolbox), else MPEG-4."""
    try:
        listed = subprocess.run([str(ffmpeg), "-hide_banner", "-encoders"], capture_output=True, text=True, timeout=30,
                                stdin=subprocess.DEVNULL).stdout
    except (OSError, subprocess.SubprocessError):
        listed = ""
    for name, extra in (("libx264", ["-preset", "veryfast", "-crf", "22"]), ("libopenh264", ["-b:v", "4M"]),
                        ("h264_videotoolbox", ["-b:v", "4M"])):
        if re.search(rf"^\s*V\S*\s+{name}\s", listed, re.M):
            return ["-c:v", name, *extra]
    return ["-c:v", "mpeg4", "-q:v", "3"]


def picture_markup(name: str, data: bytes, size: tuple[int, int]) -> str:
    """The Typst markup of a scene's picture (file name in the frames' folder). It fills the frame when its shape is
    close to the frame's; else it is shown whole, centred (a drawing on white, as it may have no ground of its own)."""
    from .pictures import size as picture_size
    kind = {".jpg": "jpeg", ".jpeg": "jpeg"}.get(Path(name).suffix, Path(name).suffix[1:])
    w, h = picture_size(data, kind)
    width, height = size
    if not (w and h):  # a WebP
        return f"#place(image({typst.string(name)}, width: 100%, height: 100%, fit: \"contain\"))"
    if abs(w / h * height / width - 1) < 0.15:
        return f"#place(image({typst.string(name)}, width: 100%, height: 100%, fit: \"cover\"))"
    scale = min(width / w, height / h) * 0.75  # pixels to points
    picture = f"image({typst.string(name)}, width: {w * scale:.1f}pt, height: {h * scale:.1f}pt)"
    return f"#place(horizon + center, {f'block(fill: white, {picture})' if kind == 'svg' else picture})"


def frames_source(size: tuple[int, int], items: list[tuple[str | None, str]], lang: str) -> str:
    """The Typst source of the frames: one page per (picture markup or None, subtitle)."""
    width, height = size
    language = (lang or "en").split("-")[0]
    big = round(min(width, height) * 0.75 * 0.045, 1)
    pages = []
    for picture, cue in items:
        parts = []
        if picture:
            parts.append(picture)
        if cue and picture:
            parts.append("#place(bottom + center, dy: -5%, block(width: 88%, fill: rgb(0, 0, 0, 170), inset: (x: 1em, y: 0.6em), "
                         f"radius: 0.4em, align(center, text({typst.string(cue)}))))")
        elif cue:
            parts.append(f"#place(horizon + center, block(width: 84%, align(center, text(size: 1.35em, {typst.string(cue)}))))")
        pages.append("\n".join(parts) or "#box()")
    return (f"#set page(width: {width * 0.75}pt, height: {height * 0.75}pt, margin: 0pt, fill: rgb(\"#111827\"))\n"
            '#set text(font: ("Helvetica Neue", "Arial", "Noto Sans", "DejaVu Sans", "Libertinus Serif", "Amiri"), '
            f"size: {big}pt, fill: white, weight: \"medium\", lang: {typst.string(language)})\n"
            + "\n#pagebreak()\n".join(pages) + "\n")


def make(text: str, pictures: list[Path], voice: str, lang: str, shape: str, burn: bool, folder: Path,
         abort: threading.Event, speak_cloud: Callable[[str, Path], None] | None = None,
         progress: Callable[[str], None] | None = None, voice_id: str = "") -> tuple[Path, Path]:
    """Writes <folder>/video.mp4, <folder>/video.srt and <folder>/video.vtt; returns the first two.
    speak_cloud(text, mp3): the ElevenLabs voice, voice_id. The frames are drawn before it is asked for anything, and a scene
    it has spoken stays in <folder>/voice until the video is ready: a new attempt does not pay for it again.
    VideoError: a limit, a missing tool or a failed program; InterruptedError: aborted."""
    from .speech import ffmpeg as find_ffmpeg
    from .video import narration_command, narration_voice
    pictures = [p for p in pictures if p.suffix.lower() in PICTURES and p.is_file()]
    found = scenes(text, pictures)
    if not any(scene.text for scene in found):
        raise VideoError(t("video_no_text"))
    if len(found) > MAX_SCENES or sum(len(s.text) for s in found) > MAX_TEXT or any(len(s.text) > MAX_SCENE_TEXT for s in found):
        raise VideoError(t("video_limits", scenes=MAX_SCENES, chars=MAX_TEXT, scene=MAX_SCENE_TEXT))
    program, _ = typst.binary()
    if program is None:
        raise VideoError(t("video_needs_typst"))
    ffmpeg, _ = find_ffmpeg()
    if ffmpeg is None:
        raise VideoError(t("video_needs_ffmpeg"))
    speaker = None
    if voice == "local":
        try:
            speaker = narration_voice(lang)
        except (ValueError, OSError, subprocess.SubprocessError):
            raise VideoError(t("video_no_local_voice", lang=lang)) from None
    size = SHAPES.get(shape, SHAPES["wide"])
    folder.mkdir(parents=True, exist_ok=True)
    kept = folder / "voice"  # the cloud voice's scenes of an attempt that failed
    with tempfile.TemporaryDirectory(prefix="mehteran-video-") as tmp:
        work = Path(tmp)

        def execute(argv: list[str]) -> None:
            try:
                code, error = run(argv, abort, STEP_TIMEOUT, cwd=work)
            except ToolError as err:
                raise VideoError(t("video_failed", error=str(err))) from None
            if code:  # Typst writes its warnings (a font this computer does not have) after the error
                errors = [line for line in error.splitlines() if "error:" in line]
                raise VideoError(t("video_failed", error=f"{Path(argv[0]).name}: {(errors[0] if errors else error).strip()[-300:]}"))

        # the frames: one PNG per subtitle (or per scene, when they are not drawn in), drawn by Typst
        names, items, parts = {}, [], []  # names: a picture -> its markup; parts: each scene's subtitles
        for scene in found:
            if scene.picture and scene.picture not in names:
                name, data = f"picture-{len(names)}{scene.picture.suffix.lower()}", scene.picture.read_bytes()
                (work / name).write_bytes(data)
                names[scene.picture] = picture_markup(name, data, size)
            parts.append(cues(scene.text))
            items += [(names.get(scene.picture), cue) for cue in (parts[-1] if burn and parts[-1] else [""])]
        if progress:
            progress(t("video_drawing", count=len(items)))
        (work / "frames.typ").write_text(frames_source(size, items, lang), encoding="utf-8")
        argv = [str(program), "compile", "--root", tmp, "--diagnostic-format", "short", "--format", "png", "--ppi", "96"]
        if typst.fonts_dir().is_dir():
            argv += ["--font-path", str(typst.fonts_dir())]
        execute(argv + [str(work / "frames.typ"), str(work / "frame-{0p}.png")])
        frames = sorted(work.glob("frame-*.png"))
        if len(frames) != len(items):
            raise VideoError(t("video_failed", error="typst: frames"))

        # the narration of each scene as 16-bit mono WAV at RATE, and with it the time of each subtitle and frame
        timeline, durations, cursor = [], [], 0.0
        with wave.open(str(work / "narration.wav"), "wb") as audio:
            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(RATE)
            for n, scene in enumerate(found, 1):
                if abort.is_set():
                    raise InterruptedError()
                sound = b""
                if scene.text and voice in ("local", "elevenlabs"):
                    if progress:
                        progress(t("video_speaking", n=n, count=len(found)))
                    if voice == "local":
                        (work / "line.txt").write_text(scene.text, encoding="utf-8")
                        argv, spoken = narration_command(*speaker, work)
                        execute(argv)
                    else:
                        spoken = kept / (hashlib.sha256(f"{voice_id}\n{lang}\n{scene.text}".encode()).hexdigest()[:32] + ".mp3")
                        if not spoken.is_file():
                            kept.mkdir(exist_ok=True)
                            speak_cloud(scene.text, work / "voice.mp3")
                            shutil.move(work / "voice.mp3", spoken)
                    execute([str(ffmpeg), "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", str(spoken),
                             "-ar", str(RATE), "-ac", "1", "-c:a", "pcm_s16le", "scene.wav"])
                    sound = _wav_frames(work / "scene.wav")
                length = len(sound) / 2 / RATE
                if not scene.text:
                    length = QUIET_SCENE
                elif not sound:
                    length = max(QUIET_SCENE, sum(3 if "\u2e80" <= c <= "\uffef" else 1 for c in scene.text) / READING)
                audio.writeframes(sound + _silence(length - len(sound) / 2 / RATE + PAUSE))
                # the subtitles share the scene's time by their length; the last one stays through the pause
                total, start, shares = sum(len(cue) for cue in parts[n - 1]), cursor, []
                for cue in parts[n - 1]:
                    shares.append(length * len(cue) / total)
                    timeline.append((start, start + shares[-1], cue))
                    start += shares[-1]
                shares = shares if burn and shares else [length]
                durations += shares[:-1] + [shares[-1] + PAUSE]
                cursor += length + PAUSE
        listing = ["ffconcat version 1.0"]
        for frame, seconds in zip(frames, durations):
            listing += [f"file '{frame.name}'", f"duration {seconds:.3f}"]
        listing.append(f"file '{frames[-1].name}'")
        (work / "frames.txt").write_text("\n".join(listing) + "\n", encoding="utf-8")

        # the MP4
        if progress:
            progress(t("video_encoding"))
        execute([str(ffmpeg), "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
                 "-i", "frames.txt", "-i", "narration.wav", "-vf", "fps=30,format=yuv420p", *encoder(ffmpeg),
                 "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", "video.mp4"])
        video, subtitles = folder / "video.mp4", folder / "video.srt"
        shutil.move(work / "video.mp4", video)  # not a rename: the temporary folder may be on another disk
    shutil.rmtree(kept, ignore_errors=True)
    subtitles.write_text("".join(f"{n}\n{srt_time(a)} --> {srt_time(b)}\n{cue}\n\n" for n, (a, b, cue) in enumerate(timeline, 1)),
                         encoding="utf-8")
    # the same subtitles for the run page's player (WebVTT: a "." before the milliseconds, "<" and "&" escaped)
    (folder / "video.vtt").write_text("WEBVTT\n\n" + "".join(
        f"{srt_time(a)} --> {srt_time(b)}".replace(",", ".") + f"\n{html.escape(cue, quote=False)}\n\n" for a, b, cue in timeline),
        encoding="utf-8")
    return video, subtitles
