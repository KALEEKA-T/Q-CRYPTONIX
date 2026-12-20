# Q-CRYPTONIX
### BB84 Quantum Key Distribution & Eavesdropper-Detection Simulator

Q-Cryptonix is an educational Python project that simulates the **BB84 quantum key distribution protocol** with Qiskit 2.x and Qiskit Aer. It demonstrates quantum-state preparation, basis reconciliation, intercept-resend eavesdropping, sampled Quantum Bit Error Rate (QBER), and simple Pauli-channel noise.

> **Scope:** This is a software simulation for learning. It is not a physical quantum network, production QKD system, or security certification.

## Features

- Alice prepares random bits in the Z and X (Hadamard) bases.
- Bob independently chooses measurement bases; mismatched positions are discarded.
- Eve can intercept a configurable fraction of signals, measure in a random basis, and resend replacement states.
- A random 20% sample of sifted positions is disclosed for QBER estimation and excluded from the candidate key.
- Optional stochastic Pauli-X (bit-flip) and Pauli-Z (phase-flip) channel events.
- Reproducible runs using a random seed.
- Streamlit dashboard with experiment controls, metrics, key inspection, and an Eve-interception sweep.
- Automated tests and GitHub Actions CI.

## Architecture

```text
Q-CRYPTONIX/
├── app.py
├── src/bb84/
│   ├── __init__.py
│   ├── engine.py
│   └── experiments.py
├── tests/test_engine.py
├── docs/technical-design.md
├── examples/run_first_simulation.py
├── .github/workflows/tests.yml
├── pyproject.toml
└── requirements.txt
```

## Technology

Python 3.11/3.12 · Qiskit 2.x · Qiskit Aer · NumPy · Pandas · Matplotlib · Streamlit · pytest

## Run locally (Windows PowerShell)

```powershell
git clone https://github.com/KALEEKA-T/Q-CRYPTONIX.git
cd Q-CRYPTONIX
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,dashboard]"
streamlit run app.py
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

Run the CLI demonstration and automated tests:
```powershell
python examples/run_first_simulation.py
pytest
```

## Expected observations

- With ideal channels and no Eve, Alice's and Bob's remaining candidate keys match and sampled QBER is 0%.
- With full random-basis intercept-resend, the expected QBER approaches 25% over sufficiently many sifted signals.
- For partial interception, the ideal expected contribution approaches approximately 25% × interception probability, before other channel noise.
- Basis sifting retains roughly half of transmitted signals on average.

## QBER and security interpretation

The simulator estimates QBER from a random sample of sifted bits and excludes the disclosed sample from the candidate key. The 11% Shor–Preskill figure is an **asymptotic reference under specific assumptions**, not a universal cutoff or a finite-key security proof. Sampling variation is significant for small experiments. QBER can arise from channel noise and does not uniquely identify Eve; a low QBER does not prove that no attacker is present.

This implementation does not include authenticated classical communication, information reconciliation/error correction, privacy amplification, finite-key composable security proofs, detector side-channel analysis, photon-source imperfections, or a physical optical channel. The Pauli noise controls are illustrative stochastic events, not calibrated hardware noise.

## References

- Bennett and Brassard, *Quantum Cryptography: Public Key Distribution and Coin Tossing* (1984).
- Qiskit Textbook, Quantum Key Distribution notebook (reference project listed in the internship handbook).
- IBM Quantum documentation: quantum circuits, measurement and primitives.
- Shor and Preskill, *Simple Proof of Security of the BB84 Quantum Key Distribution Protocol* (2000).

## License

No license is declared in this repository. Unless a license is added, standard copyright restrictions apply.
