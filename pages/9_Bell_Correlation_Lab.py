"""Qiskit Aer singlet correlations and CHSH scenario workspace."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from bb84.advanced_labs import simulate_chsh
from bb84.dashboard import apply_branding, page_header

apply_branding("Bell correlation lab")
page_header(
    "09 / ENTANGLEMENT & CORRELATION",
    "Bell correlation lab",
    "Measure four entangled-singlet analyzer settings with Qiskit Aer and calculate the CHSH correlation value.",
)

with st.sidebar:
    st.markdown("### Measurement settings")
    shots = st.select_slider("Shots per setting", [256, 512, 1024, 2048, 4096], value=1024)
    seed = st.number_input("Simulator seed", 0, 999999, 2026)
    st.caption("Default angles: A=0°, A′=90°, B=45°, B′=−45°.")
    run = st.button("▶ Run Bell test", type="primary", width="stretch")

if run:
    with st.spinner("Simulating four entangled measurement settings..."):
        st.session_state["bell_result"] = simulate_chsh(int(shots), int(seed))

result = st.session_state.get("bell_result")
if result is None:
    st.info("Run the four-setting Qiskit experiment to see correlations and the CHSH value.")
else:
    value = result["absolute_observed_s"]
    a, b, c = st.columns(3)
    a.metric("Observed |S|", f"{value:.3f}")
    b.metric("Ideal singlet |S|", f'{abs(result["expected_s"]):.3f}')
    c.metric("Shots per setting", result["shots_per_setting"])
    if value > 2:
        st.success("This sampled run is above the local-bound reference of 2.")
    else:
        st.warning("This finite-shot run did not exceed 2; increase shots to reduce sampling variation.")
    frame = pd.DataFrame(result["settings"])
    fig, ax = plt.subplots(figsize=(8, 4))
    x = range(len(frame))
    ax.bar([i - .18 for i in x], frame["expected_correlation"], width=.36, label="Ideal")
    ax.bar([i + .18 for i in x], frame["observed_correlation"], width=.36, label="Observed")
    ax.set_xticks(list(x), frame["setting"])
    ax.set_ylabel("Correlation E(a,b)")
    ax.set_ylim(-1.1, 1.1)
    ax.grid(axis="y", alpha=.2)
    ax.legend()
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)
    st.markdown(frame.to_html(index=False, border=0, escape=True), unsafe_allow_html=True)
    st.download_button("Download Bell run (JSON)", json.dumps(result, indent=2),
                       "q-cryptonix-bell-run.json", "application/json")
    st.session_state["bell_result"] = result
    st.caption("The ideal singlet model can reach 2√2 for these settings. This simulation is not a loophole-free Bell experiment or a security proof.")

