"""Repeated statistical experiment helpers for Q-Cryptonix."""
from __future__ import annotations

import math
from statistics import mean, stdev

import pandas as pd

from .engine import simulate_bb84


def run_eve_sweep(
    n_bits: int = 1024,
    repeats: int = 20,
    seed: int = 2026,
    probabilities: tuple[float, ...] = tuple(i / 10 for i in range(11)),
    bit_flip_probability: float = 0.0,
    phase_flip_probability: float = 0.0,
) -> pd.DataFrame:
    """Run reproducible repeated trials and estimate uncertainty at each Eve level.

    The 95% interval is a normal-approximation confidence interval for the
    mean sampled QBER across independent seeded trials, clipped to [0, 1].
    """
    if repeats < 2:
        raise ValueError("repeats must be at least 2 to estimate variability.")
    if n_bits < 2:
        raise ValueError("n_bits must be at least 2.")
    if not probabilities:
        raise ValueError("At least one Eve probability is required.")

    rows = []
    for p_index, probability in enumerate(probabilities):
        if not math.isfinite(probability) or not 0.0 <= probability <= 1.0:
            raise ValueError("Eve probabilities must be finite and between 0 and 1.")
        sample_qbers = []
        simulator_qbers = []
        for repeat in range(repeats):
            result = simulate_bb84(
                n_bits=n_bits,
                eve_probability=probability,
                bit_flip_probability=bit_flip_probability,
                phase_flip_probability=phase_flip_probability,
                seed=seed + p_index * 100_000 + repeat,
            )
            sample_qbers.append(result.qber)
            simulator_qbers.append(result.simulator_qber)

        average = mean(sample_qbers)
        standard_deviation = stdev(sample_qbers)
        margin = 1.96 * standard_deviation / math.sqrt(repeats)
        rows.append({
            "eve_probability": probability,
            "mean_qber": average,
            "qber_std": standard_deviation,
            "ci95_low": max(0.0, average - margin),
            "ci95_high": min(1.0, average + margin),
            "mean_simulator_qber": mean(simulator_qbers),
            "repeats": repeats,
        })
    return pd.DataFrame(rows)
