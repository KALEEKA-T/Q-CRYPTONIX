"""Descriptive diagnostics for a reproducible seeded bit stream."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import streamlit as st
from bb84.advanced_labs import diagnose_seeded_bits
from bb84.dashboard import apply_branding, page_header

apply_branding("Randomness diagnostics")
page_header(
    "12 / BITSTREAM DIAGNOSTICS",
    "Randomness diagnostics",
    "Inspect bit balance, runs, longest run and adjacent-pair counts for a reproducible research stream.",
)

with st.sidebar:
    st.markdown("### Stream configuration")
    n_bits = st.select_slider("Bitstream length", [128, 256, 512, 1024, 4096, 8192], value=1024)
    seed = st.number_input("Research seed", 0, 999999, 2026)
    run = st.button("▶ Analyze bitstream", type="primary", width="stretch")

if run:
    st.session_state["randomness_diagnostics"] = diagnose_seeded_bits(int(n_bits), int(seed))

result = st.session_state.get("randomness_diagnostics")
if result is None:
    st.info("Run the seeded diagnostic to inspect the generated bitstream.")
else:
    a, b, c, d = st.columns(4)
    a.metric("Bits", result["bits"])
    b.metric("Ones", result["ones"], f'{result["one_fraction"]:.1%}')
    c.metric("Runs", result["runs"])
    d.metric("Longest run", result["longest_run"])
    pairs = pd.DataFrame([{"Pair": key, "Occurrences": value} for key, value in result["adjacent_pairs"].items()])
    st.markdown("### Adjacent pairs")
    st.markdown(pairs.to_html(index=False, border=0, escape=True), unsafe_allow_html=True)
    st.download_button("Download diagnostics (JSON)", json.dumps(result, indent=2),
                       "q-cryptonix-randomness-diagnostics.json", "application/json")
    st.info("These are descriptive summaries of a seeded research stream. They are not a NIST test suite, entropy estimate, or proof of cryptographic randomness.")

