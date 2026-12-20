"""Q-Cryptonix BB84 and visual entropy research package.

Heavy Qiskit Aer imports are lazy so the Streamlit UI can start without
loading native quantum-simulation libraries until a simulation is requested.
"""
from __future__ import annotations

from typing import Any

__all__ = [
    "BB84Result",
    "simulate_bb84",
    "HybridCryptoRandom",
    "VisualEntropyReport",
    "analyse_image_uploads",
    "analyse_video_upload",
]


def __getattr__(name: str) -> Any:
    if name in {"BB84Result", "simulate_bb84"}:
        from . import engine
        return getattr(engine, name)
    if name in {
        "HybridCryptoRandom",
        "VisualEntropyReport",
        "analyse_image_uploads",
        "analyse_video_upload",
    }:
        from . import entropy
        return getattr(entropy, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
