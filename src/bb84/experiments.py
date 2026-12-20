"""Repeatable experiment helpers for Q-Cryptonix."""
from __future__ import annotations

import pandas as pd

from .engine import simulate_bb84


def run_eve_sweep(
    n_bits: int = 256,
    repeats: int = 3,
    seed: int = 2026,
    probabilities: tuple[float, ...] = tuple(i / 10 for i in range(11)),
) -> pd.DataFrame:
    """Run repeated experiments across Eve interception probabilities."""
    if repeats < 1:
        raise ValueError("repeats must be at least 1.")
    rows = []
    for p_index, probability in enumerate(probabilities):
        values = []
        for repeat in range(repeats):
            result = simulate_bb84(
                n_bits=n_bits,
                eve_probability=probability,
                seed=seed + p_index * 1000 + repeat,
            )
            values.append(result.qber)
        rows.append({
            "eve_probability": probability,
            "mean_qber": sum(values) / len(values),
            "min_qber": min(values),
            "max_qber": max(values),
            "repeats": repeats,
        })
    return pd.DataFrame(rows)
