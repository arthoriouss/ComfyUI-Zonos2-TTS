"""ComfyUI Zonos2 TTS nodes.

This package intentionally keeps imports lazy so ComfyUI can start even before
ZONOS2's native backend or model assets are installed.
"""
from __future__ import annotations

import logging
from typing import Any

__version__ = "1.2.1"

logger = logging.getLogger("ComfyUI-Zonos2-TTS")
logger.propagate = False
if not logger.handlers:
    _handler = logging.StreamHandler()
    _handler.setFormatter(logging.Formatter("[Zonos2 TTS] %(message)s"))
    logger.addHandler(_handler)
logger.setLevel(logging.INFO)

NODE_CLASS_MAPPINGS: dict[str, Any] = {}
NODE_DISPLAY_NAME_MAPPINGS: dict[str, str] = {}

try:
    from .nodes import NODE_CLASS_MAPPINGS as _NODE_CLASS_MAPPINGS
    from .nodes import NODE_DISPLAY_NAME_MAPPINGS as _NODE_DISPLAY_NAME_MAPPINGS

    NODE_CLASS_MAPPINGS.update(_NODE_CLASS_MAPPINGS)
    NODE_DISPLAY_NAME_MAPPINGS.update(_NODE_DISPLAY_NAME_MAPPINGS)
    logger.info("Registered %d node(s).", len(NODE_CLASS_MAPPINGS))
except Exception as exc:  # pragma: no cover - keeps ComfyUI bootable
    logger.error("Failed to register nodes: %s", exc, exc_info=True)

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "__version__"]
