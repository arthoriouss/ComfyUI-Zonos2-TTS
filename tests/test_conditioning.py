from __future__ import annotations

import importlib


def test_bucket_parser_supports_new_and_legacy_labels():
    module = importlib.import_module("nodes.generate_node")
    assert module._bucket("3 — natural conversation (14–17)") == 3
    assert module._bucket("3: 14-17") == 3
    assert module._bucket("default — let backend infer") == -1


def test_conditioning_preset_overrides_manual_values():
    module = importlib.import_module("nodes.generate_node")
    speaking_rate, quality, mode = module._apply_conditioning_preset(
        "Faithful clean clone — recommended",
        "0 — very slow / unusual (0–8)",
        "0 — -1000 to -50",
        "0 — -1000 to 0",
        "0 — 0 to 0.5",
        "0 — 495 to 3433",
        "0 — 0 to 0.05",
        "0 — 0 to 0.05",
    )
    assert mode == "preset"
    assert speaking_rate == 3
    assert quality == [7, 6, 2, 5, 1, 2]


def test_manual_conditioning_keeps_advanced_bucket_values():
    module = importlib.import_module("nodes.generate_node")
    speaking_rate, quality, mode = module._apply_conditioning_preset(
        "Manual advanced buckets",
        "4 — quick (17–21)",
        "7 — -23 to -18.5",
        "6 — 30 to 36",
        "2 — 1 to 1.5",
        "5 — 15186 to 18124",
        "1 — 0.05 to 0.1",
        "3 — 0.25 to 0.5",
    )
    assert mode == "manual"
    assert speaking_rate == 4
    assert quality == [7, 6, 2, 5, 1, 3]
