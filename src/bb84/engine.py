"""BB84 protocol simulation using Qiskit Aer.

This educational simulator models single-photon polarization states with qubits.
Each transmission is executed by Aer; Eve's intercept and resend are represented
as two measurement/preparation stages because an intercepted photon is measured
before Eve prepares a replacement state.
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
    """Results from one BB84 run.

    qber is measured across all sifted bits in this simulation. A real protocol
    estimates QBER from a publicly disclosed random sample and discards that
    sample before using the remaining key.
    """

    transmissions: int
    sifted_count: int
    alice_key: str
    bob_key: str
    qber: float
    eve_probability: float
    bit_flip_probability: float
    phase_flip_probability: float
    detected_errors: int
    security_status: str

    def to_dict(self) -> dict:
        """Return a JSON-serializable representation."""
        return asdict(self)


def _prepare(circuit: QuantumCircuit, bit: int, basis: Basis) -> None:
    """Encode bit 0/1 in the computational (Z) or Hadamard (X) basis."""
    if bit not in (0, 1):
        raise ValueError("A BB84 bit must be 0 or 1.")
    if bit:
        circuit.x(0)
    if basis == "X":
        circuit.h(0)


def _aer_measure(bit: int, preparation_basis: Basis, measurement_basis: Basis,
                 rng: np.random.Generator, bit_flip_probability: float,
                 phase_flip_probability: float, simulator: AerSimulator) -> int:
    """Prepare, optionally apply Pauli channel errors, and measure one qubit."""
    circuit = QuantumCircuit(1, 1)
    _prepare(circuit, bit, preparation_basis)

    # A simple Pauli channel: independent stochastic X and Z errors.
    # These are explicit channel events, not hardware-calibrated noise.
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
) -> BB84Result:
    """Run a BB84 experiment with optional intercept-resend Eve and Pauli noise.

    Args:
        n_bits: Number of quantum signals sent by Alice.
        eve_probability: Probability that Eve intercepts each signal (0..1).
        bit_flip_probability: Per-signal probability of a Pauli-X channel error.
        phase_flip_probability: Per-signal probability of a Pauli-Z channel error.
        seed: Optional seed for reproducible classical randomness.

    Note:
        Qiskit Aer executes the quantum preparation and measurement circuits.
        Classical randomness controls bit/basis generation, Eve's selection,
        and the illustrative Pauli-channel event sampling.
    """
    probabilities = {
        "eve_probability": eve_probability,
        "bit_flip_probability": bit_flip_probability,
        "phase_flip_probability": phase_flip_probability,
    }
    for name, value in probabilities.items():
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be between 0 and 1.")
    if n_bits < 1:
        raise ValueError("n_bits must be at least 1.")

    rng = np.random.default_rng(seed)
    simulator = AerSimulator()

    alice_bits = rng.integers(0, 2, size=n_bits)
    alice_bases = rng.choice(["Z", "X"], size=n_bits)
    bob_bases = rng.choice(["Z", "X"], size=n_bits)

    alice_sifted: list[int] = []
    bob_sifted: list[int] = []

    for index in range(n_bits):
        bit = int(alice_bits[index])
        alice_basis: Basis = str(alice_bases[index])  # type: ignore[assignment]
        bob_basis: Basis = str(bob_bases[index])  # type: ignore[assignment]

        if rng.random() < eve_probability:
            eve_basis: Basis = str(rng.choice(["Z", "X"]))  # type: ignore[assignment]
            eve_bit = _aer_measure(
                bit, alice_basis, eve_basis, rng, 0.0, 0.0, simulator
            )
            # Eve resends a freshly prepared state in the basis she measured.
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
    errors = sum(a != b for a, b in zip(alice_sifted, bob_sifted))
    qber = errors / sifted_count if sifted_count else 0.0

    # 11% is shown only as an educational asymptotic reference point, not a
    # universal security guarantee or a finite-key security proof.
    if sifted_count == 0:
        status = "INSUFFICIENT DATA"
    elif qber >= 0.11:
        status = "ELEVATED ERROR RATE — INVESTIGATE CHANNEL"
    else:
        status = "BELOW 11% REFERENCE — NOT A SECURITY PROOF"

    return BB84Result(
        transmissions=n_bits,
        sifted_count=sifted_count,
        alice_key="".join(map(str, alice_sifted)),
        bob_key="".join(map(str, bob_sifted)),
        qber=qber,
        eve_probability=eve_probability,
        bit_flip_probability=bit_flip_probability,
        phase_flip_probability=phase_flip_probability,
        detected_errors=errors,
        security_status=status,
    )
