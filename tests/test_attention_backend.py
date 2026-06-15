from __future__ import annotations

import importlib.util
import pathlib
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_bridge():
    spec = importlib.util.spec_from_file_location("backend_bridge_attention", ROOT / "nodes" / "backend_bridge.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["backend_bridge_attention"] = module
    spec.loader.exec_module(module)
    return module


def test_effective_attention_flash_falls_back_when_missing(monkeypatch):
    bridge = _load_bridge()
    monkeypatch.setattr(bridge, "_flash_attention_importable", lambda: False)
    effective, reason = bridge.effective_attention_backend("flash_attention")
    assert effective == "SDPA"
    assert "not importable" in reason


def test_sdpa_shim_installed_when_flash_function_missing():
    bridge = _load_bridge()
    native = types.SimpleNamespace(flash_attn_func=None)
    bridge._install_sdpa_flash_fallback(native)
    assert callable(native.flash_attn_func)
    assert native._zonos2_tts_sdpa_flash_fallback is True
