"""Protocol and research-methodology reference."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from bb84.dashboard import apply_branding, page_header

apply_branding("Protocol and methodology")
page_header("05 / TECHNICAL REFERENCE", "Protocol & research methodology", "A concise technical guide to the model, its assumptions, the meaning of the metrics and the limits of the current implementation.")

st.markdown("### BB84 protocol sequence")
steps = [
    ("01 · State preparation", "Alice generates random classical bits and random Z/X preparation bases. A bit is encoded as a computational-basis state or a Hadamard-basis state."),
    ("02 · Quantum channel", "The signal may be affected by Eve's intercept-resend action and stochastic Pauli-X / Pauli-Z channel events."),
    ("03 · Measurement", "Bob independently selects Z/X measurement bases and measures each received qubit using Qiskit Aer."),
    ("04 · Basis reconciliation", "Alice and Bob compare basis choices over a classical channel and retain only matching-basis positions."),
    ("05 · Parameter estimation", "A random sample of sifted positions is disclosed. The sample QBER and 95% Wilson interval estimate the observed disturbance."),
    ("06 · Candidate key", "The disclosed sample is excluded from the remaining candidate key. This project does not perform full post-processing to create a secure final key."),
]
for title, body in steps:
    with st.expander(title, expanded=True):
        st.write(body)

st.markdown("### How to interpret the metrics")
st.markdown("""
| Metric | Meaning |
|---|---|
| Transmissions | Number of single-qubit signals simulated. |
| Sifted bits | Positions where Alice and Bob selected the same basis. |
| Sample QBER | Fraction of disclosed sample bits that disagree. |
| Wilson interval | Approximate 95% confidence interval for the sampled error proportion. |
| Simulator-only QBER | Full sifted-key error rate; available only because the simulator knows both bit strings. |
| Candidate key length | Sifted bits remaining after the disclosed sample is removed. |
""")

st.markdown("### Security interpretation")
st.warning("The 11% Shor–Preskill figure is an asymptotic reference under specific assumptions. It is not a universal threshold, finite-key proof or guarantee that a low-QBER run is secure.")
st.markdown("""
- Full random-basis intercept-resend introduces an ideal expected QBER approaching 25% on sifted bits.
- Channel noise can also increase QBER; the observed error rate does not uniquely identify Eve.
- Finite samples fluctuate. A low sample QBER does not prove that no attacker is present.
- The simulator-only QBER must never be presented as a value available to real protocol participants.
""")

st.markdown("### Scope and limitations")
st.error("This is an educational software simulator, not a physical quantum communication system or production cryptographic key generator.")
st.markdown("""
Not implemented: authenticated classical communication, information reconciliation/error correction, privacy amplification, finite-key composable security proofs, detector side-channel analysis, photon-source imperfections, calibrated hardware noise, or independent validation of the experimental HMAC counter generator.

Visual-frame byte-frequency entropy is a diagnostic statistic, not a validated min-entropy estimate. Visual data is supplemental input only; operating-system entropy remains mandatory. The custom hybrid generator is educational and is not a certified DRBG.

### References
- C. H. Bennett and G. Brassard (1984), *Quantum Cryptography: Public Key Distribution and Coin Tossing*.
- P. W. Shor and J. Preskill (2000), *Simple Proof of Security of the BB84 Quantum Key Distribution Protocol*.
- IBM / Qiskit documentation for quantum circuits, measurement and Qiskit Aer.
- Cloudflare LavaRand technical material as conceptual inspiration for visual randomness input, not as an implementation equivalence claim.
""")
