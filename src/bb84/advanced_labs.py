"""Small, explicit models used by the project's additional lab workspaces."""
from __future__ import annotations

import math

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


def simulate_chsh(
    shots_per_setting: int = 1024,
    seed: int = 2026,
    angles_degrees: tuple[float, float, float, float] = (0.0, 90.0, 45.0, -45.0),
) -> dict:
    """Measure four singlet correlations with Qiskit Aer and compute CHSH S."""
    if not isinstance(shots_per_setting, int) or isinstance(shots_per_setting, bool) or not 100 <= shots_per_setting <= 100_000:
        raise ValueError("shots_per_setting must be an integer between 100 and 100000.")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed must be a non-negative integer.")
    if len(angles_degrees) != 4 or any(not math.isfinite(a) or not -180.0 <= a <= 180.0 for a in angles_degrees):
        raise ValueError("Provide four finite measurement angles between -180 and 180 degrees.")

    alice_a, alice_ap, bob_b, bob_bp = (math.radians(a) for a in angles_degrees)
    pairs = (("A,B", alice_a, bob_b), ("A,B′", alice_a, bob_bp),
             ("A′,B", alice_ap, bob_b), ("A′,B′", alice_ap, bob_bp))
    circuits = []
    for _label, angle_a, angle_b in pairs:
        circuit = QuantumCircuit(2, 2)
        # Prepare the singlet state (|01> - |10>) / sqrt(2).
        circuit.h(0)
        circuit.cx(0, 1)
        circuit.x(1)
        circuit.z(0)
        # Rotate the analyzer axes in the X/Z plane before Z-basis readout.
        circuit.ry(-angle_a, 0)
        circuit.ry(-angle_b, 1)
        circuit.measure([0, 1], [0, 1])
        circuits.append(circuit)

    backend = AerSimulator(max_parallel_threads=1, max_parallel_experiments=1)
    counts = backend.run(circuits, shots=shots_per_setting, seed_simulator=seed).result().get_counts()
    rows = []
    for (label, angle_a, angle_b), setting_counts in zip(pairs, counts):
        correlation_sum = 0
        for bitstring, count in setting_counts.items():
            bits = bitstring.replace(" ", "")
            # Qiskit's displayed count string places classical bit 1 before bit 0.
            alice = 1 if bits[-1] == "0" else -1
            bob = 1 if bits[-2] == "0" else -1
            correlation_sum += alice * bob * count
        observed = correlation_sum / shots_per_setting
        expected = -math.cos(angle_a - angle_b)
        rows.append({"setting": label, "expected_correlation": expected,
                     "observed_correlation": observed, "shots": shots_per_setting})
    expected_s = rows[0]["expected_correlation"] + rows[1]["expected_correlation"] + rows[2]["expected_correlation"] - rows[3]["expected_correlation"]
    observed_s = rows[0]["observed_correlation"] + rows[1]["observed_correlation"] + rows[2]["observed_correlation"] - rows[3]["observed_correlation"]
    return {"settings": rows, "expected_s": expected_s, "observed_s": observed_s,
            "absolute_observed_s": abs(observed_s), "shots_per_setting": shots_per_setting,
            "angles_degrees": list(angles_degrees), "seed": seed}


def parity_reconciliation_demo(
    n_bits: int = 256,
    error_probability: float = 0.05,
    block_size: int = 8,
    seed: int = 2026,
) -> dict:
    """Compare block parities to reveal odd-error blocks and even-error misses."""
    if not isinstance(n_bits, int) or isinstance(n_bits, bool) or not 8 <= n_bits <= 8192:
        raise ValueError("n_bits must be an integer between 8 and 8192.")
    if not math.isfinite(error_probability) or not 0.0 <= error_probability <= 0.5:
        raise ValueError("error_probability must be finite and between 0 and 0.5.")
    if not isinstance(block_size, int) or isinstance(block_size, bool) or not 2 <= block_size <= 64:
        raise ValueError("block_size must be an integer between 2 and 64.")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed must be a non-negative integer.")

    rng = np.random.default_rng(seed)
    alice = rng.integers(0, 2, size=n_bits)
    flips = rng.random(n_bits) < error_probability
    bob = alice ^ flips.astype(np.int8)
    blocks = []
    detected = 0
    undetected = 0
    total_errors = int(flips.sum())
    for start in range(0, n_bits, block_size):
        end = min(n_bits, start + block_size)
        errors = int(flips[start:end].sum())
        mismatch = int(alice[start:end].sum() % 2 != bob[start:end].sum() % 2)
        if mismatch:
            detected += 1
        elif errors:
            undetected += 1
        blocks.append({"block": len(blocks) + 1, "bits": end - start,
                       "errors_in_simulator": errors, "parity_mismatch": bool(mismatch)})
    return {"signals": n_bits, "block_size": block_size, "blocks": blocks,
            "parity_bits_revealed": len(blocks), "detected_blocks": detected,
            "undetected_error_blocks": undetected, "total_bit_errors": total_errors,
            "error_probability": error_probability, "seed": seed}


def diagnose_seeded_bits(n_bits: int = 1024, seed: int = 2026) -> dict:
    """Report descriptive balance, runs, longest run, and pair counts."""
    if not isinstance(n_bits, int) or isinstance(n_bits, bool) or not 32 <= n_bits <= 100_000:
        raise ValueError("n_bits must be an integer between 32 and 100000.")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed must be a non-negative integer.")
    bits = np.random.default_rng(seed).integers(0, 2, size=n_bits)
    ones = int(bits.sum())
    run_lengths = []
    current = 1
    for left, right in zip(bits[:-1], bits[1:]):
        if left == right:
            current += 1
        else:
            run_lengths.append(current)
            current = 1
    run_lengths.append(current)
    pairs = {"00": 0, "01": 0, "10": 0, "11": 0}
    for left, right in zip(bits[:-1], bits[1:]):
        pairs[f"{int(left)}{int(right)}"] += 1
    return {"bits": n_bits, "ones": ones, "zeros": n_bits - ones,
            "one_fraction": ones / n_bits, "runs": len(run_lengths),
            "longest_run": max(run_lengths), "adjacent_pairs": pairs, "seed": seed}


def plan_trusted_relay_path(relay_count: int = 2, trust_model: str = "trusted relays") -> dict:
    """Return a descriptive point-to-point QKD path and its trust assumptions."""
    if not isinstance(relay_count, int) or isinstance(relay_count, bool) or not 0 <= relay_count <= 8:
        raise ValueError("relay_count must be an integer between 0 and 8.")
    if trust_model not in ("trusted relays", "research endpoints only"):
        raise ValueError("Unsupported trust model.")
    nodes = ["Alice"] + [f"Relay {i + 1}" for i in range(relay_count)] + ["Bob"]
    return {"nodes": nodes, "segments": len(nodes) - 1, "relay_count": relay_count,
            "trust_model": trust_model,
            "trusted_intermediate_nodes": relay_count if trust_model == "trusted relays" else 0,
            "warning": "Topology sketch only; no distance, throughput, hardware or availability guarantee."}

