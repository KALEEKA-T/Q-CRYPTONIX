"""BB84 protocol simulation using Qiskit Aer.

Educational model: individual qubits are prepared and measured with Qiskit Aer.
The simulator models random-basis intercept/resend and stochastic Pauli X/Z
channel events. It is not a physical QKD implementation or security proof.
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
    """One BB84 run. QBER is estimated from a disclosed sample.

    The disclosed sample is excluded from alice_key and bob_key. This models
    the educational outline of parameter estimation; it is not finite-key
    security analysis or authenticated key reconciliation.
    """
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


def _prepare(circuit: QuantumCircuit, bit: int, basis: Basis) -> None:
    if bit not in (0, 1):
        raise ValueError("A BB84 bit must be 0 or 1.")
    if bit:
        circuit.x(0)
    if basis == "X":
        circuit.h(0)


def _aer_measure(
    bit: int,
    preparation_basis: Basis,
    measurement_basis: Basis,
    rng: np.random.Generator,
    bit_flip_probability: float,
    phase_flip_probability: float,
    simulator: AerSimulator,
) -> int:
    circuit = QuantumCircuit(1, 1)
    _prepare(circuit, bit, preparation_basis)
    if rng.random() < bit_flip_probability:
        circuit.x(0)
    if rng.random() < phase_flip_probability:
        circuit.z(0)
    if measurement_basis == "X":
        circuit.h(0)
    circuit.measure(0, 0)
    counts = simulator.run(circuit, shots=1).result().get_counts()
    return int(next(iter(counts)))


def simulate_bb84(
    n_bits: int = 256,
    eve_probability: float = 0.0,
    bit_flip_probability: float = 0.0,
    phase_flip_probability: float = 0.0,
    seed: int | None = None,
    sample_fraction: float = 0.20,
) -> BB84Result:
    """Run BB84 and estimate QBER from a random sample of sifted positions."""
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
    alice_sifted: list[int] = []
    bob_sifted: list[int] = []

    for i in range(n_bits):
        bit = int(alice_bits[i])
        alice_basis: Basis = str(alice_bases[i])  # type: ignore[assignment]
        bob_basis: Basis = str(bob_bases[i])  # type: ignore[assignment]
        if rng.random() < eve_probability:
            eve_basis: Basis = str(rng.choice(["Z", "X"]))  # type: ignore[assignment]
            eve_bit = _aer_measure(bit, alice_basis, eve_basis, rng, 0.0, 0.0, simulator)
            bob_bit = _aer_measure(
                eve_bit, eve_basis, bob_basis, rng,
                bit_flip_probability, phase_flip_probability, simulator
            )
        else:
            bob_bit = _aer_measure(
                bit, alice_basis, bob_basis, rng,
                bit_flip_probability, phase_flip_probability, simulator
            )
        if alice_basis == bob_basis:
            alice_sifted.append(bit)
            bob_sifted.append(bob_bit)

    sifted_count = len(alice_sifted)
    if sifted_count < 2:
        return BB84Result(
            n_bits, sifted_count, sifted_count, "", "", 0.0,
            eve_probability, bit_flip_probability, phase_flip_probability,
            0, "INSUFFICIENT DATA — RUN MORE SIGNALS"
        )

    sample_size = min(sifted_count - 1, max(1, int(round(sifted_count * sample_fraction))))
    sample_indices = set(rng.choice(sifted_count, size=sample_size, replace=False).tolist())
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
