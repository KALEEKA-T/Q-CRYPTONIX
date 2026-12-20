# Q-Cryptonix technical design

## Objective
Build an educational BB84 QKD simulator using Python, Qiskit 2.x and Qiskit Aer. The system demonstrates state preparation, basis sifting, intercept-resend eavesdropping, sample-based QBER estimation and illustrative channel noise.

## Protocol workflow
1. Alice generates random bit and basis arrays.
2. Alice prepares each signal in Z or X basis: Z maps 0/1 to |0>/|1>; X maps 0/1 to |+>/|->.
3. Eve optionally intercepts a signal, measures in a random basis and resends a replacement state.
4. Bob independently chooses a measurement basis and measures.
5. Alice and Bob compare basis choices publicly and retain matching positions.
6. A random sample of sifted positions is disclosed to estimate QBER. The sample is excluded from the candidate key.

## Quantum circuit mapping
- Z-basis encoding: apply X for bit 1; leave |0> for bit 0.
- X-basis encoding: apply H after Z encoding.
- X-basis measurement: apply H before computational-basis measurement.
- Qiskit Aer executes each prepare/channel/measure circuit.

## Experiments
The dashboard sweeps Eve interception probability from 0% to 100%. Under ideal assumptions, full random-basis intercept-resend produces an expected QBER near 25%; partial interception contributes approximately 25% times the intercepted fraction. Finite sample size causes statistical variation. Bit-flip and phase-flip channel events can be varied independently.

## Metrics
- Transmissions: signals sent by Alice.
- Sifted count: positions where Alice and Bob chose the same basis.
- Sample QBER: mismatches in the publicly disclosed sample divided by sample size.
- Candidate key length: sifted bits remaining after removing the disclosed sample.
- Security indicator: flags sample QBER at or above the 11% asymptotic reference for investigation. This is not a proof of security or a universal threshold.

## Limitations
This simulator is educational, not a real photon link or production QKD implementation. It does not implement authenticated classical communication, error correction/information reconciliation, privacy amplification, finite-key composable security proofs, detector side-channel analysis, photon-source imperfections, or a calibrated physical noise model. A low QBER cannot prove that Eve is absent, and QBER alone cannot distinguish an attacker from ordinary channel noise.

## Reproducibility
Set the integer seed in the dashboard or call `simulate_bb84(..., seed=...)` in Python. Experiment sweeps use deterministic per-run seeds.
