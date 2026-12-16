# Q-Cryptonix technical design

## Objective

Q-Cryptonix is an educational BB84 quantum key distribution (QKD) simulator. It models Alice's state preparation, Bob's basis selection and measurement, basis sifting, intercept-resend eavesdropping, and simple Pauli-channel noise.

## Protocol flow

1. Alice generates random classical bits and random Z/X encoding bases.
2. Alice encodes each bit as |0>, |1>, |+>, or |->.
3. The channel optionally allows Eve to intercept a signal, measure it in a randomly selected basis, and prepare a replacement qubit.
4. Bob independently chooses a Z/X measurement basis and measures the received qubit.
5. Alice and Bob publicly compare basis choices and retain positions where their bases match.
6. The simulator compares sifted strings to calculate QBER.

## Quantum encoding

- Z basis: bit 0 -> |0>; bit 1 -> |1>.
- X basis: bit 0 -> |+> = (|0> + |1>)/sqrt(2); bit 1 -> |-> = (|0> - |1>)/sqrt(2).
- To measure in X, apply a Hadamard gate before computational-basis measurement.

## Expected behavior

With ideal circuits and no Eve or channel errors, sifted keys should match. With full random-basis intercept-resend, the expected QBER approaches 25% over many sifted bits. For interception fraction p, the expected contribution approaches 25% * p, absent other noise.

## Important security qualifications

- The 11% Shor-Preskill value is an asymptotic reference under specific assumptions; it is not a universal threshold and does not prove security for a finite sample.
- A low QBER does not prove that no attacker is present.
- QBER alone cannot reliably distinguish Eve from ordinary channel noise.
- A real protocol estimates QBER from a random sample disclosed over an authenticated classical channel and removes those disclosed bits from the key.
- This simulator does not implement authenticated classical communication, finite-key composable security proofs, photon-source imperfections, detector side channels, or a physical optical link.
- The Pauli X/Z noise events in this first engine are explicit stochastic educational channel errors, not a calibrated hardware noise model.

## Stack

- Python 3.11/3.12: implementation language.
- Qiskit 2.x: quantum circuit construction.
- Qiskit Aer: local quantum circuit execution and measurement.
- NumPy: reproducible classical randomness and experiment data.
- pytest: automated correctness checks.
- Matplotlib: planned experiment visualizations.
- Streamlit: planned optional user interface, layered over the simulation engine.
