# Q-CRYPTONIX
### Hybrid Entropy-Assisted BB84 Quantum Key Distribution Research Lab

Q-Cryptonix is an educational research platform that simulates the **BB84 quantum key distribution protocol** with Qiskit 2.x and Qiskit Aer. Its Streamlit interface is organized into dedicated workspaces for protocol simulation, visual-input diagnostics, intercept-resend attack analysis, statistical experiments and methodology.

## Live application

**[Launch Q-CRYPTONIX on Streamlit Community Cloud](https://q-cryptonix-hdejlmrxu7wznst3pxugcp.streamlit.app/)**

The live deployment runs the `app.py` entry point from the `main` branch. Open the application to explore the BB84 simulator, visual entropy lab, Eve attack lab, statistical research suite and protocol/methodology pages. The app is an educational simulator; results are not a real-world QKD security certification.

> **Scope:** This is a software simulation for learning and research. It is not a physical QKD link, production key-generation system, certified random-number generator, or security certification.

## Features

- Alice prepares random bits in the Z and X (Hadamard) bases.
- Bob independently chooses measurement bases; mismatched positions are discarded.
- Eve can intercept a configurable fraction of signals, measure in a random basis, and resend replacement states.
- A random sample of sifted positions is disclosed for QBER estimation and excluded from the candidate key.
- 95% Wilson confidence interval around the observed sample QBER.
- Simulator-only full-sifted-key QBER diagnostic, clearly separated from protocol-visible measurements.
- Repeated Eve sweeps with Student-t 95% confidence intervals for mean sample QBER and CSV export.
- Optional stochastic Pauli-X (bit-flip) and Pauli-Z (phase-flip) channel events.
- **Research randomness mode:** seeded NumPy generator for reproducible experiments.
- **Experimental hybrid mode:** HMAC-SHA-256 counter stream keyed with operating-system entropy, with an optional digest of visual frames as supplemental input.
- Visual input from a camera snapshot, uploaded image frames, or uploaded recorded video.
- Visual-source diagnostics: processed frame count, duplicate-frame fraction, byte-frequency entropy and unique-byte fraction.
- Repeated Eve-interception experiments with mean/min/max QBER and a variability band.
- Streamlit dashboard, automated tests and GitHub Actions CI.

## Visual entropy design

The visual module normalizes image frames, hashes pixel data and inter-frame differences, and reports basic diagnostic statistics. It accepts:
- a still frame captured with Streamlit's camera widget;
- one or more uploaded image frames;
- recorded footage (sampled up to 120 frames through PyAV).

The resulting SHA-256 digest is **supplemental input only**. The hybrid generator always obtains fresh key material from the operating system; visual footage cannot replace operating-system entropy. The displayed byte-frequency entropy is not a min-entropy estimate and must not be interpreted as a quantity of cryptographic entropy. Camera noise, compression, repeated frames, scene predictability and adversarially chosen footage can all reduce unpredictability.

The custom HMAC counter stream is an experimental educational construction, **not an independently reviewed or certified DRBG**. It has not undergone entropy-source validation, cryptanalysis, state-compromise analysis or formal security evaluation. Do not use it to protect real data or generate production cryptographic keys. For real applications, use a vetted cryptographic library and a reviewed entropy/DRBG design.

## Architecture

~~~text
Q-CRYPTONIX/
├── app.py                         # Research-lab landing page
├── pages/
│   ├── 1_BB84_Simulator.py
│   ├── 2_Visual_Entropy_Lab.py
│   ├── 3_Eve_Attack_Lab.py
│   ├── 4_Statistical_Research.py
│   └── 5_Protocol_Methodology.py
├── src/bb84/
│   ├── dashboard.py                # Shared UI theme and branding
│   ├── __init__.py
│   ├── engine.py
│   ├── entropy.py
│   └── experiments.py
├── tests/test_engine.py
├── docs/technical-design.md
├── examples/run_first_simulation.py
├── .github/workflows/tests.yml
├── pyproject.toml
└── requirements.txt
~~~

## Application workspaces

The Streamlit application uses native multipage navigation. Each module opens as its own focused page, while session state shares the processed visual digest and recent experiment results where appropriate:

1. **Research overview** — entry point and module navigation.
2. **BB84 simulator** — Alice/Bob/Eve controls, channel noise, QBER, confidence interval, candidate-key inspection and JSON export.
3. **Visual entropy lab** — camera snapshot, image/video ingestion, source diagnostics and report export.
4. **Eve attack lab** — focused intercept-resend scenario and disturbance chart.
5. **Statistical research** — repeated Eve sweep, Student-t confidence intervals, visual-input comparison and CSV/JSON exports.
6. **Protocol & methodology** — BB84 sequence, metric definitions, security assumptions and limitations.

## Technology

Python 3.11–3.14 · Qiskit 2.x · Qiskit Aer · NumPy · Pandas · Matplotlib · Streamlit · Pillow · PyAV · pytest

## Run locally (Windows PowerShell)

~~~powershell
git clone https://github.com/KALEEKA-T/Q-CRYPTONIX.git
cd Q-CRYPTONIX
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,dashboard]"
streamlit run app.py
~~~

If PowerShell blocks activation, run:

~~~powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
~~~

Run the CLI demonstration and automated tests:

~~~powershell
python examples/run_first_simulation.py
pytest
~~~

## Experiments and expected observations

- With ideal channels and no Eve in research mode, Alice's and Bob's remaining candidate keys match and sampled QBER is 0%.
- With full random-basis intercept-resend, expected QBER approaches 25% over sufficiently many sifted signals.
- For partial interception, the ideal expected contribution approaches approximately 25% × interception probability, before other channel noise.
- Basis sifting retains roughly half of transmitted signals on average.
- Compare research mode against experimental hybrid mode using the same BB84 settings.
- The sample QBER is the protocol-facing estimate; the full-sifted QBER is an internal simulator diagnostic unavailable to real participants.
- The sweep's 95% interval describes uncertainty in the mean across repeated trials; it is not a finite-key security proof. Research mode is repeatable for a fixed seed; hybrid mode is intentionally non-repeatable and always uses OS entropy.
- Compare OS-only hybrid mode against hybrid mode with visual input. The visual digest changes the supplemental input, but this does not prove that the footage added a known number of entropy bits or increased security.

## Recorded experimental results

The initial three seeded experiments (ideal baseline, combined channel noise, and full intercept-resend) are documented in [`docs/experimental-results.md`](docs/experimental-results.md), with a machine-readable summary in [`docs/experimental-results.csv`](docs/experimental-results.csv). These values were transcribed from the app screenshots; the screenshots and downloadable per-run JSON exports should be retained as primary evidence. The three runs used reproducible research mode, so visual footage was not mixed into their random-number generation.

## QBER and security interpretation

The simulator estimates QBER from a random sample of sifted bits and excludes the disclosed sample from the candidate key. The 11% Shor–Preskill figure is an **asymptotic reference under specific assumptions**, not a universal cutoff or a finite-key security proof. Sampling variation is significant for small experiments. QBER can arise from channel noise and does not uniquely identify Eve; a low QBER does not prove that no attacker is present.

This implementation does not include authenticated classical communication, information reconciliation/error correction, privacy amplification, finite-key composable security proofs, detector side-channel analysis, photon-source imperfections, or a calibrated physical noise model. The candidate key displayed by the app is not a final secure key.

## Research questions

1. How do different random-input modes affect repeatability and observed BB84 statistics?
2. How do visual frame count, duplicate-frame rate and scene changes affect diagnostic source metrics?
3. How does sample size and repetition count affect confidence in estimated QBER?
4. How do channel noise and intercept-resend disturbance interact in the observed QBER?

## References

- Bennett and Brassard, *Quantum Cryptography: Public Key Distribution and Coin Tossing* (1984).
- Shor and Preskill, *Simple Proof of Security of the BB84 Quantum Key Distribution Protocol* (2000).
- Qiskit documentation: quantum circuits, measurement and Aer simulation.
- Cloudflare, LavaRand / randomness wall technical material (conceptual inspiration for visual entropy; not a claim of equivalent implementation).

## License

No license is declared in this repository. Unless a license is added, standard copyright restrictions apply.


### Repeated visual-input comparison

When an image, camera snapshot, or recorded clip has been processed, the dashboard can run repeated hybrid-mode trials under two conditions: (1) operating-system entropy only and (2) operating-system entropy plus the same visual digest as supplemental input. It reports each trial's sampled QBER, simulator-only QBER, sifted-bit count and candidate-key length, with a descriptive summary and CSV export. Every trial still obtains fresh operating-system entropy. This is an exploratory application-level comparison, not a controlled entropy-source experiment, a min-entropy estimate, or evidence that visual input improves cryptographic security.


## Three-condition visual-input experiment

The Statistical Research workspace supports a repeated comparison across three conditions:

1. **OS entropy only** — hybrid mode obtains fresh operating-system entropy without a visual digest.
2. **Recorded video + OS entropy** — a processed recorded-video digest is supplied as supplemental input.
3. **Live camera + OS entropy** — a processed camera snapshot digest is supplied as supplemental input.

Process a recorded clip and capture a camera snapshot in the Visual Entropy Lab during the same browser session. Then open Statistical Research, choose the same signal count and channel settings for every condition, and run 2–30 independent trials per condition (30 is the recommended default). The application exports both trial-level CSV/JSON data and condition-level summaries with 95% Student-t confidence intervals for mean sampled QBER.

These intervals describe simulator output variability; they do not estimate source min-entropy, certify a random-number generator, or demonstrate a cryptographic security improvement. Recorded video is replayable and must not be treated as a trusted entropy source.

## Deployment and verification

- Streamlit Community Cloud entrypoint: `app.py` on the `main` branch.
- The application uses one registered page list and a single branded sidebar menu. Navigation targets use the same registered Streamlit Page objects to avoid invalid page-switch paths.
- Statistical tables are rendered as HTML rather than Arrow-backed Streamlit dataframes, avoiding a known failure path seen in the hosted app traceback.
- GitHub Actions compiles the source, runs the unit suite and starts the Streamlit server for a health-endpoint smoke test.
- A successful CI run confirms repository-level checks only. Camera permissions, video decoding in the hosted environment and actual browser navigation must still be verified in a browser session.

If Streamlit Community Cloud is configured with an incompatible Python/dependency combination, select Python 3.12 in the app's Advanced settings. Community Cloud's Python version is selected in its deployment settings; a `runtime.txt` file does not override that setting.
