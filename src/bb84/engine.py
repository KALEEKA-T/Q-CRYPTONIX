"""Vectorized BB84 protocol simulation using Qiskit Aer.

This educational model executes batches of single-qubit circuits through Aer.
It is not a physical QKD implementation or a security proof.
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from typing import Literal

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

from .entropy import HybridCryptoRandom

Basis = Literal["Z", "X"]

# Reuse one single-threaded Aer backend instead of repeatedly creating native
# simulator instances during sweeps. This reduces startup overhead and CPU fan-out.
_AER_SIMULATOR = AerSimulator(max_parallel_threads=1, max_parallel_experiments=1)


@dataclass(frozen=True)
class BB84Result:
    """One BB84 run; disclosed sample is excluded from the candidate key."""

    transmissions: int
    sifted_count: int
    qber_sample_size: int
    alice_key: str
    bob_key: str
    qber: float
    qber_ci_low: float
    qber_ci_high: float
    simulator_qber: float
    eve_probability: float
    bit_flip_probability: float
    phase_flip_probability: float
    detected_errors: int
    security_status: str
    randomness_mode: str = "research"
    visual_entropy_used: bool = False
    signal_trace: list[dict[str, int | str | bool | None]] = field(default_factory=list)

    @property
    def final_key_length(self) -> int:
        return len(self.alice_key)

    def to_dict(self) -> dict:
        return asdict(self) | {"final_key_length": self.final_key_length}


def _wilson_interval(errors: int, trials: int, z: float = 1.96) -> tuple[float, float]:
    """Return a 95% Wilson score interval for a binomial error proportion."""
    if trials <= 0:
        return 0.0, 1.0
    if errors == 0:
        p_hat = 0.0
    elif errors == trials:
        p_hat = 1.0
    else:
        p_hat = errors / trials
    z2 = z * z
    denominator = 1.0 + z2 / trials
    centre = (p_hat + z2 / (2 * trials)) / denominator
    margin = (
        z
        * math.sqrt((p_hat * (1 - p_hat) / trials) + z2 / (4 * trials * trials))
        / denominator
    )
    lower = 0.0 if errors == 0 else max(0.0, centre - margin)
    upper = 1.0 if errors == trials else min(1.0, centre + margin)
    return lower, upper


def _measurement_circuit(
    bit: int,
    preparation_basis: Basis,
    measurement_basis: Basis,
    rng,
    bit_flip_probability: float = 0.0,
    phase_flip_probability: float = 0.0,
) -> QuantumCircuit:
    """Build one prepare/channel/measure circuit."""
    circuit = QuantumCircuit(1, 1)
    if bit:
        circuit.x(0)
    if preparation_basis == "X":
        circuit.h(0)
    if rng.random() < bit_flip_probability:
        circuit.x(0)
    if rng.random() < phase_flip_probability:
        circuit.z(0)
    if measurement_basis == "X":
        circuit.h(0)
    circuit.measure(0, 0)
    return circuit


def _run_batch(simulator: AerSimulator, circuits: list[QuantumCircuit], seed: int) -> list[int]:
    """Execute a list of one-shot circuits in one Aer job."""
    if not circuits:
        return []
    result = simulator.run(circuits, shots=1, seed_simulator=seed).result()
    return [int(next(iter(result.get_counts(i)))) for i in range(len(circuits))]



def _build_signal_trace(
    n_bits: int,
    trace_limit: int,
    alice_bits: np.ndarray,
    alice_bases: np.ndarray,
    intercepted: np.ndarray,
    eve_bases: np.ndarray,
    eve_results: dict[int, int],
    bob_bases: np.ndarray,
    bob_outcomes: list[int],
    sift_indices: list[int],
    sample_indices: set[int],
) -> list[dict[str, int | str | bool | None]]:
    """Return a small educational audit trace, without retaining every signal."""
    sifted_signals = set(sift_indices)
    sampled_signals = {sift_indices[index] for index in sample_indices}
    rows: list[dict[str, int | str | bool | None]] = []
    for i in range(min(n_bits, trace_limit)):
        eve_used = bool(intercepted[i])
        sifted = i in sifted_signals
        rows.append({
            "signal": i + 1,
            "alice_bit": int(alice_bits[i]),
            "alice_basis": str(alice_bases[i]),
            "eve_intercepted": eve_used,
            "eve_basis": str(eve_bases[i]) if eve_used else None,
            "eve_result": eve_results.get(i),
            "bob_basis": str(bob_bases[i]),
            "bob_result": bob_outcomes[i],
            "sifted": sifted,
            "qber_sample": i in sampled_signals,
            "sample_error": (int(alice_bits[i]) != bob_outcomes[i]) if i in sampled_signals else None,
        })
    return rows

def simulate_bb84(
    n_bits: int = 256,
    eve_probability: float = 0.0,
    bit_flip_probability: float = 0.0,
    phase_flip_probability: float = 0.0,
    seed: int | None = None,
    sample_fraction: float = 0.20,
    randomness_mode: Literal["research", "hybrid"] = "research",
    visual_entropy_digest: bytes | None = None,
    trace_limit: int = 0,
) -> BB84Result:
    """Run BB84 in reproducible research mode or experimental hybrid mode.

    Research mode uses NumPy's seeded generator for repeatable experiments.
    Experimental hybrid mode uses an HMAC-SHA-256 stream keyed from mandatory
    OS entropy and optional supplemental visual input. It is not a certified
    or independently reviewed DRBG.
    """
    probabilities = {
        "eve_probability": eve_probability,
        "bit_flip_probability": bit_flip_probability,
        "phase_flip_probability": phase_flip_probability,
        "sample_fraction": sample_fraction,
    }
    for name, value in probabilities.items():
        if not math.isfinite(value) or not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be finite and between 0 and 1.")
    if sample_fraction <= 0.0:
        raise ValueError("sample_fraction must be greater than 0.")
    if not isinstance(n_bits, int) or isinstance(n_bits, bool) or n_bits < 2:
        raise ValueError("n_bits must be an integer of at least 2.")
    if not isinstance(trace_limit, int) or isinstance(trace_limit, bool) or trace_limit < 0:
        raise ValueError("trace_limit must be a non-negative integer.")
    if randomness_mode not in ("research", "hybrid"):
        raise ValueError("randomness_mode must be 'research' or 'hybrid'.")
    if randomness_mode == "research" and visual_entropy_digest is not None:
        raise ValueError("Visual entropy is only accepted in hybrid mode.")

    if randomness_mode == "research":
        rng = np.random.default_rng(seed)
        aer_seed = int(seed or 0)
    else:
        rng = HybridCryptoRandom(visual_entropy_digest)
        aer_seed = int(rng.integers(0, 2**31 - 1))

    alice_bits = rng.integers(0, 2, size=n_bits)
    alice_bases = rng.choice(["Z", "X"], size=n_bits)
    bob_bases = rng.choice(["Z", "X"], size=n_bits)
    intercepted = rng.random(n_bits) < eve_probability
    eve_bases = rng.choice(["Z", "X"], size=n_bits)

    eve_indices = np.flatnonzero(intercepted).tolist()
    eve_circuits = [
        _measurement_circuit(int(alice_bits[i]), str(alice_bases[i]), str(eve_bases[i]), rng)
        for i in eve_indices
    ]
    eve_outcomes = _run_batch(_AER_SIMULATOR, eve_circuits, aer_seed)
    eve_results = dict(zip(eve_indices, eve_outcomes))

    bob_circuits = []
    for i in range(n_bits):
        if intercepted[i]:
            prepared_bit = eve_results[i]
            prepared_basis = str(eve_bases[i])
        else:
            prepared_bit = int(alice_bits[i])
            prepared_basis = str(alice_bases[i])
        bob_circuits.append(
            _measurement_circuit(
                prepared_bit,
                prepared_basis,  # type: ignore[arg-type]
                str(bob_bases[i]),  # type: ignore[arg-type]
                rng,
                bit_flip_probability,
                phase_flip_probability,
            )
        )
    bob_seed = int(rng.integers(0, 2**31 - 1)) if randomness_mode == "hybrid" else aer_seed + 1
    bob_outcomes = _run_batch(_AER_SIMULATOR, bob_circuits, bob_seed)

    sift_indices = np.flatnonzero(alice_bases == bob_bases).tolist()
    alice_sifted = [int(alice_bits[i]) for i in sift_indices]
    bob_sifted = [bob_outcomes[i] for i in sift_indices]
    sifted_count = len(sift_indices)

    if sifted_count < 2:
        return BB84Result(
            transmissions=n_bits,
            sifted_count=sifted_count,
            qber_sample_size=sifted_count,
            alice_key="",
            bob_key="",
            qber=0.0,
            qber_ci_low=0.0,
            qber_ci_high=1.0,
            simulator_qber=0.0,
            eve_probability=eve_probability,
            bit_flip_probability=bit_flip_probability,
            phase_flip_probability=phase_flip_probability,
            detected_errors=0,
            security_status="INSUFFICIENT DATA — RUN MORE SIGNALS",
            randomness_mode=randomness_mode,
            visual_entropy_used=visual_entropy_digest is not None,
            signal_trace=_build_signal_trace(
                n_bits, trace_limit, alice_bits, alice_bases, intercepted,
                eve_bases, eve_results, bob_bases, bob_outcomes, sift_indices, set(),
            ),
        )

    sample_size = min(
        sifted_count - 1,
        max(1, int(round(sifted_count * sample_fraction))),
    )
    sample_indices = set(rng.choice(sifted_count, size=sample_size, replace=False).tolist())
    signal_trace = _build_signal_trace(
        n_bits, trace_limit, alice_bits, alice_bases, intercepted,
        eve_bases, eve_results, bob_bases, bob_outcomes, sift_indices, sample_indices,
    )
    sample_errors = sum(alice_sifted[i] != bob_sifted[i] for i in sample_indices)
    qber = sample_errors / sample_size
    ci_low, ci_high = _wilson_interval(sample_errors, sample_size)

    # This full-data value is available only because this is a simulator.
    # A real QKD protocol must not disclose every sifted bit to obtain it.
    simulator_errors = sum(a != b for a, b in zip(alice_sifted, bob_sifted))
    simulator_qber = simulator_errors / sifted_count

    remaining_a = [v for i, v in enumerate(alice_sifted) if i not in sample_indices]
    remaining_b = [v for i, v in enumerate(bob_sifted) if i not in sample_indices]

    if qber >= 0.11:
        status = "ELEVATED SAMPLE QBER — ABORT / INVESTIGATE"
    else:
        status = "BELOW 11% REFERENCE — NOT A SECURITY PROOF"

    return BB84Result(
        transmissions=n_bits,
        sifted_count=sifted_count,
        qber_sample_size=sample_size,
        alice_key="".join(map(str, remaining_a)),
        bob_key="".join(map(str, remaining_b)),
        qber=qber,
        qber_ci_low=ci_low,
        qber_ci_high=ci_high,
        simulator_qber=simulator_qber,
        eve_probability=eve_probability,
        bit_flip_probability=bit_flip_probability,
        phase_flip_probability=phase_flip_probability,
        detected_errors=sample_errors,
        security_status=status,
        randomness_mode=randomness_mode,
        visual_entropy_used=visual_entropy_digest is not None,
        signal_trace=signal_trace,
    )
