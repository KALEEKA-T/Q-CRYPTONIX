"""Vectorized BB84 protocol simulation using Qiskit Aer.

This educational model executes batches of single-qubit circuits through Aer.
It is not a physical QKD implementation or a security proof.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

Basis = Literal["Z", "X"]


@dataclass(frozen=True)
class BB84Result:
    """One BB84 run; QBER is estimated from a disclosed sample excluded from the key."""
    transmissions: int
    sifted_count: int
    qber_sample_size: int
    alice_key: str
    bob_key: str
    qber: float
    eve_probability: float
    bit_flip_probability: float
    phase_flip_probability: float
    detected_errors: int
    security_status: str

    @property
    def final_key_length(self) -> int:
        return len(self.alice_key)

    def to_dict(self) -> dict:
        return asdict(self) | {"final_key_length": self.final_key_length}


def _measurement_circuit(
    bit: int,
    preparation_basis: Basis,
    measurement_basis: Basis,
    rng: np.random.Generator,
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


def _run_batch(
    simulator: AerSimulator,
    circuits: list[QuantumCircuit],
    seed: int,
) -> list[int]:
    """Execute a list of one-shot circuits in one Aer job."""
    if not circuits:
        return []
    result = simulator.run(circuits, shots=1, seed_simulator=seed).result()
    return [int(next(iter(result.get_counts(i)))) for i in range(len(circuits))]


def simulate_bb84(
    n_bits: int = 256,
    eve_probability: float = 0.0,
    bit_flip_probability: float = 0.0,
    phase_flip_probability: float = 0.0,
    seed: int | None = None,
    sample_fraction: float = 0.20,
) -> BB84Result:
    """Run BB84 with optional intercept-resend and sample-based QBER estimation."""
    probabilities = {
        "eve_probability": eve_probability,
        "bit_flip_probability": bit_flip_probability,
        "phase_flip_probability": phase_flip_probability,
        "sample_fraction": sample_fraction,
    }
    for name, value in probabilities.items():
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be between 0 and 1.")
    if sample_fraction <= 0.0:
        raise ValueError("sample_fraction must be greater than 0.")
    if n_bits < 2:
        raise ValueError("n_bits must be at least 2.")

    rng = np.random.default_rng(seed)
    simulator = AerSimulator()
    alice_bits = rng.integers(0, 2, size=n_bits)
    alice_bases = rng.choice(["Z", "X"], size=n_bits)
    bob_bases = rng.choice(["Z", "X"], size=n_bits)
    intercepted = rng.random(n_bits) < eve_probability
    eve_bases = rng.choice(["Z", "X"], size=n_bits)

    eve_indices = np.flatnonzero(intercepted).tolist()
    eve_circuits = [
        _measurement_circuit(
            int(alice_bits[i]), str(alice_bases[i]), str(eve_bases[i]), rng
        )
        for i in eve_indices
    ]
    eve_outcomes = _run_batch(simulator, eve_circuits, seed or 0)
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
    bob_outcomes = _run_batch(simulator, bob_circuits, (seed or 0) + 1)

    sift_indices = np.flatnonzero(alice_bases == bob_bases).tolist()
    alice_sifted = [int(alice_bits[i]) for i in sift_indices]
    bob_sifted = [bob_outcomes[i] for i in sift_indices]
    sifted_count = len(sift_indices)

    if sifted_count < 2:
        return BB84Result(
            n_bits, sifted_count, sifted_count, "", "", 0.0,
            eve_probability, bit_flip_probability, phase_flip_probability,
            0, "INSUFFICIENT DATA — RUN MORE SIGNALS"
        )

    sample_size = min(
        sifted_count - 1,
        max(1, int(round(sifted_count * sample_fraction))),
    )
    sample_indices = set(
        rng.choice(sifted_count, size=sample_size, replace=False).tolist()
    )
    sample_errors = sum(
        alice_sifted[i] != bob_sifted[i] for i in sample_indices
    )
    qber = sample_errors / sample_size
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
        eve_probability=eve_probability,
        bit_flip_probability=bit_flip_probability,
        phase_flip_probability=phase_flip_probability,
        detected_errors=sample_errors,
        security_status=status,
    )
