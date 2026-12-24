"""Q-Cryptonix research-lab home page."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from bb84.dashboard import apply_branding, nav_card

apply_branding("Research overview")

st.markdown(
    """
    <section class="qc-hero">
      <div class="qc-eyebrow">QUANTUM CRYPTOGRAPHY • INTERACTIVE RESEARCH PLATFORM</div>
      <h1>Q-CRYPTONIX</h1>
      <h3>Explore how quantum key distribution detects interception.</h3>
      <p>A modular BB84 laboratory for quantum-state preparation, basis reconciliation,
      channel-noise analysis, eavesdropper detection and reproducible experiments.</p>
      <span class="qc-tag">QISKIT 2.x</span>
      <span class="qc-tag">AER SIMULATOR</span>
      <span class="qc-tag">BB84 PROTOCOL</span>
    </section>
    """,
    unsafe_allow_html=True,
)

st.subheader("Research workspaces")
st.caption("Each workspace has its own focused interface. Choose a module to open it.")
cards = [
    ("01", "BB84 Simulator", "Configure Alice, Bob, Eve and the quantum channel. Run a protocol simulation and inspect QBER and candidate-key metrics.", "CORE PROTOCOL", "pages/1_BB84_Simulator.py"),
    ("02", "Visual Entropy Lab", "Capture or upload visual frames and inspect diagnostic statistics. Use the digest only as supplemental hybrid-mode input.", "ENTROPY INPUT", "pages/2_Visual_Entropy_Lab.py"),
    ("03", "Eve Attack Lab", "Run controlled intercept-resend scenarios and compare the observed disturbance with the ideal 25% expectation.", "THREAT ANALYSIS", "pages/3_Eve_Attack_Lab.py"),
    ("04", "Statistical Research", "Run repeated trials, calculate confidence intervals, plot QBER trends and export experiment datasets.", "EXPERIMENTS", "pages/4_Statistical_Research.py"),
    ("05", "Protocol & Methodology", "Review the BB84 workflow, measurement model, assumptions, limitations and research interpretation.", "DOCUMENTATION", "pages/5_Protocol_Methodology.py"),
    ("06", "Key Distillation Lab", "Estimate how reconciliation leakage and a privacy budget affect candidate-key length.", "POST-PROCESSING", "pages/6_Key_Distillation_Lab.py"),
    ("07", "Channel Characterization", "Vary Pauli bit-flip or phase-flip noise and compare repeated Qiskit channel probes.", "CHANNEL ENGINEERING", "pages/7_Channel_Characterization.py"),
    ("08", "Quantum State Explorer", "Prepare a single-qubit Bloch-sphere state and compare X/Z measurements with Born-rule probabilities.", "QUBIT LAB", "pages/8_Quantum_State_Explorer.py"),
    ("09", "Bell Correlation Lab", "Measure four entangled analyzer settings in Qiskit Aer and inspect the CHSH value.", "ENTANGLEMENT", "pages/9_Bell_Correlation_Lab.py"),
    ("10", "Error Reconciliation Lab", "See which block-parity checks reveal errors, what they disclose, and which even-error cases they miss.", "CLASSICAL CHANNEL", "pages/10_Error_Reconciliation_Lab.py"),
    ("11", "QKD Network Planner", "Sketch a relay path and make intermediate trust assumptions visible.", "ARCHITECTURE", "pages/11_QKD_Network_Planner.py"),
    ("12", "Randomness Diagnostics", "Inspect bit balance, runs and adjacent pairs in reproducible research streams.", "BITSTREAM LAB", "pages/12_Randomness_Diagnostics.py"),
    ("13", "Experiment Report Studio", "Gather current lab outputs into portable JSON and CSV research artifacts.", "RESEARCH ARTIFACTS", "pages/13_Experiment_Report_Studio.py"),
]
for start in range(0, len(cards), 2):
    cols = st.columns(2, gap="large")
    for col, item in zip(cols, cards[start:start+2]):
        with col:
            nav_card(*item)

st.divider()
st.subheader("Platform status")
c1, c2, c3 = st.columns(3)
c1.metric("Protocol", "BB84", help="Bennett–Brassard 1984 quantum key distribution.")
c2.metric("Simulation engine", "Qiskit Aer", help="Single-qubit circuits executed with Qiskit Aer.")
c3.metric("Research modules", "13", help="Dedicated workspaces for the project.")
st.info("Research integrity: this application is a software simulator. It is not a physical quantum link, certified random-number generator, finite-key security proof or production key-generation system.")

