"""Repeated statistical experiment helpers for Q-Cryptonix."""
from __future__ import annotations

import math
from statistics import mean, stdev

# Two-sided 95% Student-t critical values for 1..29 degrees of freedom.
# The UI caps repetitions at 30, so this table covers every supported case.
_T_CRITICAL_95 = (
    0.0, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262,
    2.228, 2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093,
    2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045,
)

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

    The 95% interval is a two-sided Student-t confidence interval for the
    mean sampled QBER across independent seeded trials, clipped to [0, 1].
    """
    if not isinstance(repeats, int) or isinstance(repeats, bool) or not 2 <= repeats <= 30:
        raise ValueError("repeats must be an integer between 2 and 30.")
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
        critical = _T_CRITICAL_95[repeats - 1]
        margin = critical * standard_deviation / math.sqrt(repeats)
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



def run_channel_noise_sweep(
    n_bits: int = 256,
    repeats: int = 5,
    seed: int = 2026,
    varying_noise: str = "bit",
    fixed_probability: float = 0.0,
    probabilities: tuple[float, ...] = (0.0, 0.05, 0.10, 0.15, 0.20),
) -> pd.DataFrame:
    """Characterize one Pauli-noise axis with repeated seeded BB84 trials."""
    if not isinstance(repeats, int) or isinstance(repeats, bool) or not 2 <= repeats <= 30:
        raise ValueError("repeats must be an integer between 2 and 30.")
    if not isinstance(n_bits, int) or isinstance(n_bits, bool) or n_bits < 2:
        raise ValueError("n_bits must be an integer of at least 2.")
    if varying_noise not in ("bit", "phase"):
        raise ValueError("varying_noise must be 'bit' or 'phase'.")
    if not math.isfinite(fixed_probability) or not 0.0 <= fixed_probability <= 0.20:
        raise ValueError("fixed_probability must be finite and between 0 and 0.20.")
    if not probabilities:
        raise ValueError("At least one noise probability is required.")
    if any(not math.isfinite(p) or not 0.0 <= p <= 0.20 for p in probabilities):
        raise ValueError("Noise probabilities must be finite and between 0 and 0.20.")

    rows = []
    for level_index, probability in enumerate(probabilities):
        sample_qbers = []
        simulator_qbers = []
        for repeat in range(repeats):
            bit_noise = probability if varying_noise == "bit" else fixed_probability
            phase_noise = probability if varying_noise == "phase" else fixed_probability
            result = simulate_bb84(
                n_bits=n_bits,
                eve_probability=0.0,
                bit_flip_probability=bit_noise,
                phase_flip_probability=phase_noise,
                seed=seed + level_index * 100_000 + repeat,
            )
            sample_qbers.append(result.qber)
            simulator_qbers.append(result.simulator_qber)

        average = mean(sample_qbers)
        deviation = stdev(sample_qbers)
        margin = _T_CRITICAL_95[repeats - 1] * deviation / math.sqrt(repeats)
        rows.append({
            "noise_type": varying_noise,
            "noise_probability": probability,
            "fixed_other_noise": fixed_probability,
            "mean_qber": average,
            "qber_std": deviation,
            "ci95_low": max(0.0, average - margin),
            "ci95_high": min(1.0, average + margin),
            "mean_simulator_qber": mean(simulator_qbers),
            "repeats": repeats,
        })
    return pd.DataFrame(rows)

def run_visual_input_comparison(
    visual_digest: bytes,
    n_bits: int = 256,
    repeats: int = 5,
    eve_probability: float = 0.0,
    bit_flip_probability: float = 0.0,
    phase_flip_probability: float = 0.0,
) -> pd.DataFrame:
    """Compare OS-only hybrid runs with runs receiving an optional visual digest.

    Each run obtains fresh OS entropy. This is an exploratory comparison of
    application behavior, not a controlled entropy-source test or proof that
    visual input increases entropy/security.
    """
    if not isinstance(visual_digest, bytes) or not visual_digest:
        raise ValueError("A non-empty visual digest is required.")
    if not isinstance(repeats, int) or isinstance(repeats, bool) or not 2 <= repeats <= 30:
        raise ValueError("repeats must be an integer between 2 and 30.")
    if not isinstance(n_bits, int) or isinstance(n_bits, bool) or n_bits < 2:
        raise ValueError("n_bits must be an integer of at least 2.")

    rows = []
    conditions = (
        ("OS entropy only", None),
        ("OS entropy + visual digest", visual_digest),
    )
    for condition, digest in conditions:
        for trial in range(1, repeats + 1):
            result = simulate_bb84(
                n_bits=n_bits,
                eve_probability=eve_probability,
                bit_flip_probability=bit_flip_probability,
                phase_flip_probability=phase_flip_probability,
                randomness_mode="hybrid",
                visual_entropy_digest=digest,
            )
            rows.append({
                "condition": condition,
                "trial": trial,
                "signals": result.transmissions,
                "sifted_bits": result.sifted_count,
                "sample_qber": result.qber,
                "simulator_qber": result.simulator_qber,
                "candidate_key_bits": result.final_key_length,
                "visual_input_used": result.visual_entropy_used,
            })
    return pd.DataFrame(rows)


def run_three_condition_visual_comparison(
    recorded_video_digest: bytes,
    live_camera_digest: bytes,
    n_bits: int = 256,
    repeats: int = 30,
    eve_probability: float = 0.0,
    bit_flip_probability: float = 0.0,
    phase_flip_probability: float = 0.0,
) -> pd.DataFrame:
    """Compare OS-only, recorded-video and live-camera supplemental-input conditions.

    Each trial uses fresh OS entropy. The visual inputs are fixed supplemental
    digests for their respective conditions. This is an application-level
    comparison, not an entropy estimate or cryptographic security evaluation.
    """
    if not isinstance(recorded_video_digest, bytes) or not recorded_video_digest:
        raise ValueError("A non-empty recorded-video digest is required.")
    if not isinstance(live_camera_digest, bytes) or not live_camera_digest:
        raise ValueError("A non-empty live-camera digest is required.")
    if not isinstance(repeats, int) or isinstance(repeats, bool) or not 2 <= repeats <= 30:
        raise ValueError("repeats must be an integer between 2 and 30.")
    if not isinstance(n_bits, int) or isinstance(n_bits, bool) or n_bits < 2:
        raise ValueError("n_bits must be an integer of at least 2.")

    conditions = (
        ("OS entropy only", None),
        ("Recorded video + OS entropy", recorded_video_digest),
        ("Live camera + OS entropy", live_camera_digest),
    )
    rows = []
    for condition, digest in conditions:
        for trial in range(1, repeats + 1):
            result = simulate_bb84(
                n_bits=n_bits,
                eve_probability=eve_probability,
                bit_flip_probability=bit_flip_probability,
                phase_flip_probability=phase_flip_probability,
                randomness_mode="hybrid",
                visual_entropy_digest=digest,
            )
            rows.append({
                "condition": condition,
                "trial": trial,
                "signals": result.transmissions,
                "sifted_bits": result.sifted_count,
                "sample_size": result.qber_sample_size,
                "sample_qber": result.qber,
                "sample_qber_ci_low": result.qber_ci_low,
                "sample_qber_ci_high": result.qber_ci_high,
                "simulator_qber": result.simulator_qber,
                "candidate_key_bits": result.final_key_length,
                "visual_input_used": result.visual_entropy_used,
            })
    return pd.DataFrame(rows)


def summarize_three_condition_comparison(frame: pd.DataFrame) -> pd.DataFrame:
    """Summarize per-trial QBER with a 95% Student-t CI for each condition mean."""
    required = {"condition", "sample_qber", "simulator_qber"}
    if not required.issubset(frame.columns):
        raise ValueError(f"Comparison data must include {sorted(required)}.")
    summaries = []
    for condition, group in frame.groupby("condition", sort=False):
        values = group["sample_qber"].astype(float).tolist()
        count = len(values)
        if count < 2 or count > 30:
            raise ValueError("Each condition must contain between 2 and 30 trials.")
        average = mean(values)
        deviation = stdev(values)
        margin = _T_CRITICAL_95[count - 1] * deviation / math.sqrt(count)
        summaries.append({
            "condition": condition,
            "trials": count,
            "mean_sample_qber": average,
            "sample_qber_std": deviation,
            "ci95_low": max(0.0, average - margin),
            "ci95_high": min(1.0, average + margin),
            "mean_simulator_qber": mean(group["simulator_qber"].astype(float).tolist()),
            "mean_sifted_bits": mean(group["sifted_bits"].astype(float).tolist()),
            "mean_candidate_key_bits": mean(group["candidate_key_bits"].astype(float).tolist()),
        })
    return pd.DataFrame(summaries)
