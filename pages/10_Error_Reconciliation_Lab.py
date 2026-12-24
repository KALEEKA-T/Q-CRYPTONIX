"""Parity-check teaching lab for reconciliation leakage and misses."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import streamlit as st
from bb84.advanced_labs import parity_reconciliation_demo
from bb84.dashboard import apply_branding, page_header

apply_branding("Error reconciliation lab")
page_header(
    "10 / CLASSICAL RECONCILIATION",
    "Error reconciliation lab",
    "Explore how public block-parity checks reveal odd numbers of errors and can miss even numbers inside the same block.",
)

with st.sidebar:
    st.markdown("### Parity experiment")
    n_bits = st.select_slider("Sifted bits", [128, 256, 512, 1024, 2048], value=512)
    qber = st.slider("Injected bit-error probability", 0.0, 0.30, 0.05, 0.01)
    block_size = st.select_slider("Bits per parity block", [4, 8, 16, 32, 64], value=8)
    seed = st.number_input("Research seed", 0, 999999, 2026)
    run = st.button("▶ Compare block parities", type="primary", width="stretch")

if run:
    st.session_state["parity_result"] = parity_reconciliation_demo(
        int(n_bits), float(qber), int(block_size), int(seed)
    )

result = st.session_state.get("parity_result")
if result is None:
    st.info("Choose the block size and injected error rate, then run the parity demonstration.")
else:
    a, b, c, d = st.columns(4)
    a.metric("Injected bit errors", result["total_bit_errors"])
    b.metric("Parity mismatches", result["detected_blocks"])
    c.metric("Even-error misses", result["undetected_error_blocks"])
    d.metric("Parity bits revealed", result["parity_bits_revealed"])
    frame = pd.DataFrame(result["blocks"])
    st.markdown(frame.head(32).to_html(index=False, border=0, escape=True), unsafe_allow_html=True)
    st.download_button("Download block report (CSV)", frame.to_csv(index=False),
                       "q-cryptonix-parity-reconciliation.csv", "text/csv")
    st.download_button("Download full run (JSON)", json.dumps(result, indent=2),
                       "q-cryptonix-parity-reconciliation.json", "application/json")
    st.warning("A parity mismatch detects odd errors in a block but does not identify their positions. Even numbers of errors can escape this check. This teaching model does not correct errors or implement a secure reconciliation protocol.")

