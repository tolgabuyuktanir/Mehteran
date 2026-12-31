"""Pictures on this computer: stable-diffusion.cpp (sd-cli) draws the pictures of the source
"local" (images.py), with the Z-Image Turbo model. Nothing leaves the computer and nothing is billed.

- Finding it: Mehteran's own copy in <code folder>/.runtime/image first, then PATH (sd-cli).
- Installing it: only when the user asks (the Setup tab, `mehter install-local image`). The release archive of a
  pinned build is downloaded from GitHub and checked against the SHA-256 sum written below (GitHub's own asset digest).
  macOS on Apple silicon uses Metal; the Linux and Windows builds use the processor and are much slower.
- Models: the three files of Z-Image Turbo (the picture model, its Qwen3 4B text encoder and the FLUX VAE), each from
  Hugging Face at a pinned revision and checked against the SHA-256 sum below (the repositories' own LFS sums). All
  three are Apache 2.0 and need no account. They go to .runtime/image-models, about 6.7 GB.
"""

from __future__ import annotations

import random
import tempfile
from pathlib import Path

from . import paths
from .i18n import t
from .localtools import (ToolError, dir_size, disk_free, download_verified, exe, find_program, install_archive, memory,
                         platform_key, run)

VERSION = "master-1280-e368242"
RELEASE = f"https://github.com/leejet/stable-diffusion.cpp/releases/download/{VERSION}"
# (system, machine) -> (asset, SHA-256, size) of the pinned build.
ASSETS = {
    ("darwin", "arm64"): ("sd-master-e368242-bin-Darwin-macOS-26.7.3-arm64.zip",
                          "4f430e2ee7a7cc240419b74e294e1108ab68ba85b92fc34419d700967837afbe", 48781148),
    ("linux", "x64"): ("sd-master-e368242-bin-Linux-Ubuntu-24.04-x86_64.zip",
                       "c51dddb0fb322ca1ec4fca536f24e200fcac4dbea58a2327f1a740ded50f73a5", 35493137),
    ("windows", "x64"): ("sd-master-e368242-bin-win-cpu-x64.zip",
                         "b127a1608bb031165a073d84db8328a0cfa4d2ee048a53d93d80173f6731ea4e", 20723050),
}
MODEL_NAME = "Z-Image Turbo"
# (flag of sd-cli, repository, revision, path in it, SHA-256, size)
MODEL_FILES = (
    ("--diffusion-model", "leejet/Z-Image-Turbo-GGUF", "c61c0e422dc8b541b7548cf33a4ef8302b0f8085", "z_image_turbo-Q4_K.gguf",
     "14b375ab4f226bc5378f68f37e899ef3c2242b8541e61e2bc1aff40976086fbd", 3864250304),
    ("--llm", "unsloth/Qwen3-4B-Instruct-2507-GGUF", "a06e946bb6b655725eafa393f4a9745d460374c9",
     "Qwen3-4B-Instruct-2507-Q4_K_M.gguf", "3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597", 2497281120),
    ("--vae", "Comfy-Org/Z-Image-Turbo", "6fc90a3b1b653e935a0d175e260736de25b84df5", "split_files/vae/ae.safetensors",
     "afc8e28272cd15db3919bacdb6918ce9c1ed22e96cb12c4d5ed0fba823529e38", 335304388),
)
# shape -> (width, height): multiples of 64 near one megapixel, which the model is trained for
SIZES = {"square": (1024, 1024), "landscape": (1216, 832), "portrait": (832, 1216), "wide": (1344, 768), "tall": (768, 1344)}
STEPS, CFG = 8, 1.0   # Z-Image Turbo is distilled: 8 steps and no guidance
PROMPT_LIMIT = 2000   # the text encoder reads only the start; a command line has a limit too
TIMEOUT = 1800
MEMORY_NEEDED = 12 * 1024 ** 3


def install_dir() -> Path:
    return paths.runtime() / "image"


def models_dir() -> Path:
    return paths.runtime() / "image-models"


def binary() -> tuple[Path | None, str | None]:
    return find_program("sd-cli", [install_dir() / exe("sd-cli")])


def asset() -> tuple[str, str, int]:
    key = platform_key()
    if key not in ASSETS:
        raise ToolError(t("tool_unsupported", name="stable-diffusion.cpp", machine="-".join(key)))
    return ASSETS[key]


def model_path(path_in_repo: str) -> Path:
    return models_dir() / Path(path_in_repo).name


def models_ready() -> bool:
    return all(model_path(name).is_file() and model_path(name).stat().st_size == size
               for _, _, _, name, _, size in MODEL_FILES)


def status() -> dict:
    program, source = binary()
    try:
        size = asset()[2]
    except ToolError:
        size = None
    missing = sum(size for _, _, _, name, _, size in MODEL_FILES
                  if not (model_path(name).is_file() and model_path(name).stat().st_size == size))
    ram = memory()
    return {"id": "image", "name": "stable-diffusion.cpp", "installed": bool(program and models_ready()), "source": source,
            "path": str(program) if program else None, "version": VERSION if source == "mehteran" else None,
            "pinned_version": VERSION, "model": MODEL_NAME, "models_ready": models_ready(),
            "size": (dir_size(install_dir()) or 0) + (dir_size(models_dir()) or 0) or None,
            "download_size": (size or 0 if program is None else 0) + missing or None,
            "install_dir": str(install_dir()), "disk_free": disk_free(models_dir()),
            "low_memory": bool(ram and ram < MEMORY_NEEDED)}


def install() -> None:
    """The program (when the computer has none), then the model files that are missing."""
    if binary()[0] is None:
        name, sha256, _ = asset()
        print(t("tool_downloading", name="stable-diffusion.cpp", version=VERSION, file=name), flush=True)
        install_archive(f"{RELEASE}/{name}", sha256, install_dir())
        program, source = binary()
        if program is None or source != "mehteran":
            raise ToolError(t("tool_install_failed", name="stable-diffusion.cpp"))
        program.chmod(0o755)
    for _, repo, revision, name, sha256, size in MODEL_FILES:
        target = model_path(name)
        if target.is_file() and target.stat().st_size == size:
            continue
        print(t("image_model_downloading", name=target.name, size=round(size / 1e6)), flush=True)
        download_verified(f"https://huggingface.co/{repo}/resolve/{revision}/{name}", target, sha256)
    print(t("image_ready", model=MODEL_NAME), flush=True)


def generate(prompt: str, shape: str, abort, timeout: float = TIMEOUT) -> bytes:
    """A PNG picture of the description, drawn on this computer in at most `timeout` seconds (never more than TIMEOUT)."""
    program, _ = binary()
    if program is None or not models_ready():
        raise ToolError(t("image_local_missing"))
    width, height = SIZES.get(shape, SIZES["square"])
    with tempfile.TemporaryDirectory(prefix="mehteran-image-") as tmp:
        out = Path(tmp) / "image.png"
        argv = [str(program)]
        for flag, _, _, name, _, _ in MODEL_FILES:
            argv += [flag, str(model_path(name))]
        argv += ["-p", prompt[:PROMPT_LIMIT], "--cfg-scale", str(CFG), "--steps", str(STEPS), "-W", str(width),
                 "-H", str(height), "-s", str(random.randrange(2 ** 31)), "-o", str(out)]
        code, errors = run(argv, abort, min(timeout, TIMEOUT), cwd=program.parent)
        data = out.read_bytes() if out.is_file() else b""
    if code != 0 or not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ToolError(t("image_local_failed", error=errors.strip()[-400:] or code))
    return data
