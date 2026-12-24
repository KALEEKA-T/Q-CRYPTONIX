"""Educational key-distillation budget estimates, not a security proof."""
from __future__ import annotations

import math


def binary_entropy(probability: float) -> float:
    """Return binary Shannon entropy in bits, with exact endpoint handling."""
    if not math.isfinite(probability) or not 0.0 <= probability <= 1.0:
        raise ValueError("probability must be finite and between 0 and 1.")
    if probability in (0.0, 1.0):
        return 0.0
    return -probability * math.log2(probability) - (1.0 - probability) * math.log2(1.0 - probability)


def estimate_key_budget(
    candidate_bits: int,
    qber: float,
    reconciliation_efficiency: float = 1.15,
    failure_probability: float = 1e-9,
) -> dict[str, int | float]:
    """Estimate a pedagogical post-processing budget from an observed QBER.

    This simplified model budgets error-correction leakage as
    f * n * h2(QBER) and a privacy-amplification penalty as
    2*log2(1/epsilon). It omits finite-key protocol proofs and should not be
    used to generate or certify keys.
    """
    if not isinstance(candidate_bits, int) or isinstance(candidate_bits, bool) or candidate_bits < 0:
        raise ValueError("candidate_bits must be a non-negative integer.")
    if not math.isfinite(qber) or not 0.0 <= qber <= 0.5:
        raise ValueError("qber must be finite and between 0 and 0.5.")
    if not math.isfinite(reconciliation_efficiency) or not 1.0 <= reconciliation_efficiency <= 2.0:
        raise ValueError("reconciliation_efficiency must be finite and between 1 and 2.")
    if not math.isfinite(failure_probability) or not 0.0 < failure_probability < 1.0:
        raise ValueError("failure_probability must be finite and between 0 and 1.")

    leakage = math.ceil(candidate_bits * reconciliation_efficiency * binary_entropy(qber))
    privacy_penalty = math.ceil(2.0 * math.log2(1.0 / failure_probability))
    estimated = max(0, candidate_bits - leakage - privacy_penalty)
    return {
        "candidate_bits": candidate_bits,
        "qber": qber,
        "reconciliation_efficiency": reconciliation_efficiency,
        "failure_probability": failure_probability,
        "binary_entropy": binary_entropy(qber),
        "reconciliation_leakage_bits": leakage,
        "privacy_penalty_bits": privacy_penalty,
        "estimated_output_bits": estimated,
    }

