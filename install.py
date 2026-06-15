"""Installer for ComfyUI-Zonos2-TTS.

This installs only lightweight Python packages and, optionally, the native
in-process backend from Saganaki22/Zonos2_TTS-ComfyUI.
It never intentionally replaces ComfyUI's torch/torchaudio/transformers stack.
"""
from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

BACKEND_REPO = "https://github.com/Saganaki22/Zonos2_TTS-ComfyUI"
BACKEND_ZIP = "https://github.com/Saganaki22/Zonos2_TTS-ComfyUI/archive/refs/heads/main.zip"
BACKEND_DIR = Path(__file__).resolve().parent / "backend" / "Zonos2_TTS-ComfyUI"
LIGHTWEIGHT_IMPORTS = {
    "accelerate": "accelerate",
    "huggingface_hub": "huggingface-hub",
    "safetensors": "safetensors",
    "tqdm": "tqdm",
}
CRITICAL_IMPORTS = ["torch", "torchaudio", "transformers"]


def _run(cmd: list[str], cwd: Path | None = None) -> int:
    print("[Zonos2 TTS]", " ".join(str(x) for x in cmd))
    return subprocess.call(cmd, cwd=str(cwd) if cwd else None)


def _install_command(packages: list[str]) -> list[str]:
    uv = shutil.which("uv")
    if uv:
        return [uv, "pip", "install", "--python", sys.executable, *packages]
    return [sys.executable, "-m", "pip", "install", *packages]


def install_lightweight_dependencies() -> int:
    missing_critical = [name for name in CRITICAL_IMPORTS if importlib.util.find_spec(name) is None]
    if missing_critical:
        print("Missing ComfyUI runtime dependency:", ", ".join(missing_critical))
        print("Install inside a working ComfyUI environment. This installer will not install or replace torch/torchaudio/transformers.")
        return 1
    missing = [package for module, package in LIGHTWEIGHT_IMPORTS.items() if importlib.util.find_spec(module) is None]
    if missing:
        print("Installing missing lightweight dependencies:", ", ".join(missing))
        code = _run(_install_command(missing))
        if code:
            return code
    else:
        print("Lightweight dependencies already present.")
    return 0


def _clone_with_git(ref: str) -> bool:
    git = shutil.which("git")
    if not git:
        return False
    BACKEND_DIR.parent.mkdir(parents=True, exist_ok=True)
    if BACKEND_DIR.exists():
        print("Native backend already exists:", BACKEND_DIR)
        return True
    attempts = []
    if ref:
        attempts.append([git, "clone", "--depth", "1", "--branch", ref, BACKEND_REPO, str(BACKEND_DIR)])
    attempts.append([git, "clone", "--depth", "1", BACKEND_REPO, str(BACKEND_DIR)])
    for cmd in attempts:
        if _run(cmd) == 0:
            return True
    return False


def _download_zip() -> bool:
    BACKEND_DIR.parent.mkdir(parents=True, exist_ok=True)
    if BACKEND_DIR.exists():
        return True
    tmp = BACKEND_DIR.parent / "zonos2_backend_main.zip"
    print("Downloading native backend zip from", BACKEND_ZIP)
    try:
        urllib.request.urlretrieve(BACKEND_ZIP, tmp)
        with zipfile.ZipFile(tmp) as archive:
            archive.extractall(BACKEND_DIR.parent)
        extracted = BACKEND_DIR.parent / "Zonos2_TTS-ComfyUI-main"
        if extracted.exists():
            extracted.rename(BACKEND_DIR)
        return BACKEND_DIR.exists()
    finally:
        try:
            tmp.unlink()
        except Exception:
            pass


def install_native_backend(ref: str) -> int:
    if not _clone_with_git(ref):
        if not _download_zip():
            print("Could not install native backend. Install Git or clone manually:")
            print("  git clone", BACKEND_REPO, BACKEND_DIR)
            return 1
    backend_install = BACKEND_DIR / "install.py"
    if backend_install.exists():
        print("Running native backend dependency helper. It should not replace torch/torchaudio/transformers.")
        return _run([sys.executable, str(backend_install)])
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", choices=["none", "native"], default="native")
    parser.add_argument("--backend-ref", default="", help="Optional branch/tag for Saganaki22/Zonos2_TTS-ComfyUI; empty uses default branch fallback.")
    args = parser.parse_args()
    code = install_lightweight_dependencies()
    if code:
        return code
    if args.backend == "native":
        return install_native_backend(args.backend_ref)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
