# Q-CRYPTONIX
### BB84 Quantum Key Distribution & Eavesdropper-Detection Simulator

Q-Cryptonix is an educational quantum-cryptography project that uses **Qiskit and Qiskit Aer** to simulate the BB84 quantum key distribution protocol. It models Alice's quantum-state preparation, Bob's basis selection and measurement, basis sifting, Eve's intercept-resend attack, and simple Pauli-channel noise.

> **Project status:** Phase 1 — simulation engine and initial automated tests have been added. The Streamlit dashboard, experiment sweeps, and expanded analysis are planned next.

## What it demonstrates

- BB84 encoding in the computational (Z) and Hadamard (X) bases.
- Independent random bit and basis selection by Alice and Bob.
- Basis reconciliation (sifting) and sifted-key comparison.
- Eve's probabilistic intercept-resend attack.
- Quantum Bit Error Rate (QBER) measurement.
- Stochastic Pauli-X (bit-flip) and Pauli-Z (phase-flip) channel events.
- Reproducible experiments using a configurable random seed.

## Architecture

```text
Q-CRYPTONIX/
├── src/bb84/
│   ├── __init__.py
│   └── engine.py
├── tests/
│   └── test_engine.py
├── docs/
│   └── technical-design.md
├── examples/
│   └── run_first_simulation.py
├── .github/workflows/
│   └── tests.yml
├── pyproject.toml
└── requirements.txt
```

## Technology stack

| Technology | Purpose |
|---|---|
| Python 3.11 or 3.12 | Main implementation language |
| Qiskit 2.x | Quantum circuit construction |
| Qiskit Aer | Local execution of quantum circuits and measurements |
| NumPy | Classical random-number generation and experiment data |
| pytest | Automated correctness tests |
| Matplotlib | Planned experiment plots |
| Streamlit | Planned interactive dashboard |

## Setup (Windows PowerShell)

Use Python 3.11 or 3.12 for this project.

```powershell
git clone https://github.com/KALEEKA-T/Q-CRYPTONIX.git
cd Q-CRYPTONIX

py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -e ".[dev]"
```

If PowerShell blocks environment activation, run this in the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Run the first simulation

```powershell
python examples/run_first_simulation.py
```

Run automated tests:

```powershell
pytest
```

## Understanding QBER

QBER is the fraction of differing bits in Alice's and Bob's sifted strings:

`QBER = number of mismatched sifted bits / total sifted bits`

With ideal channels and no Eve, the sifted keys should match. Under full random-basis intercept-resend, the expected QBER approaches **25%** over sufficiently many sifted signals.

The often-quoted **11% Shor–Preskill value** is an asymptotic reference under specific assumptions. It is not a universal cutoff, does not prove security below that value, and is not a finite-key security proof. QBER can also arise from ordinary channel noise; it does not uniquely identify an attacker.

## Scope and limitations

This is a learning simulator, not a production QKD implementation or a physical photon link. The first version uses explicit stochastic Pauli-X and Pauli-Z events, not a calibrated hardware noise model. It does not yet implement authenticated classical communication, finite-key composable security proofs, detector side-channel analysis, photon-source imperfections, or a real optical channel.

A real BB84 implementation estimates QBER from a randomly disclosed sample over an authenticated classical channel and removes disclosed sample bits from the final key. The current engine compares the complete sifted strings for educational measurement; it does not claim to generate a deployable secret key.

## Roadmap

- [x] Repository and Python package foundation
- [x] Qiskit Aer BB84 engine with intercept-resend modelling
- [x] Initial automated tests and GitHub Actions workflow
- [ ] Separate protocol stages and sampled QBER estimation
- [ ] Experiment sweeps and Matplotlib visualizations
- [ ] Streamlit interactive dashboard
- [ ] Expanded documentation, reproducibility report, and demo assets

## License

No open-source license has been selected yet. Until a license is added, standard copyright restrictions apply.
