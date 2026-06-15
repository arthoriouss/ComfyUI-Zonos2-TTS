from __future__ import annotations

import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_init_exists():
    assert (ROOT / "__init__.py").is_file()


def test_nodes_compile_without_backend():
    for path in (ROOT / "nodes").glob("*.py"):
        source = path.read_text(encoding="utf-8")
        compile(source, str(path), "exec")


def test_setup_node_compile_and_exposes_actions():
    source = (ROOT / "nodes" / "setup_node.py").read_text(encoding="utf-8")
    compile(source, str(ROOT / "nodes" / "setup_node.py"), "exec")
    assert "Install/update backend + dependencies" in source


def test_backend_bridge_status_without_backend():
    spec = importlib.util.spec_from_file_location("backend_bridge", ROOT / "nodes" / "backend_bridge.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["backend_bridge"] = module
    spec.loader.exec_module(module)
    status = module.backend_status()
    assert hasattr(status, "available")
    assert isinstance(module.candidate_backend_roots(), list)


def test_no_model_weights_in_repo():
    forbidden = {".safetensors", ".ckpt", ".pt", ".pth", ".bin", ".onnx", ".wav", ".mp3", ".flac"}
    offenders = [p for p in ROOT.rglob("*") if p.is_file() and p.suffix.lower() in forbidden]
    assert offenders == []
