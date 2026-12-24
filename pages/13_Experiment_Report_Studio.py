"""Collect recent lab outputs into a portable report file."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import streamlit as st
from bb84.advanced_labs import diagnose_seeded_bits, parity_reconciliation_demo, plan_trusted_relay_path, simulate_chsh
from bb84.dashboard import apply_branding, page_header
from bb84.engine import simulate_bb84

apply_branding("Experiment report studio")
page_header(
    "13 / RESEARCH ARTIFACTS",
    "Experiment report studio",
    "Gather recent workspace results or generate a small reproducible showcase bundle, then export the evidence as JSON and CSV.",
)

def build_report(showcase: bool = False) -> dict:
    data = {}
    if showcase:
        data["bb84_showcase"] = simulate_bb84(n_bits=256, eve_probability=0.5, seed=2026).to_dict()
        data["bell_showcase"] = simulate_chsh(shots_per_setting=512, seed=2027)
        data["parity_showcase"] = parity_reconciliation_demo(n_bits=256, error_probability=0.05, block_size=8, seed=2028)
        data["randomness_showcase"] = diagnose_seeded_bits(n_bits=1024, seed=2029)
        data["network_showcase"] = plan_trusted_relay_path(2, "trusted relays")
    else:
        for key in (
            "bb84_result", "bb84_comparison", "bb84_sweep", "channel_characterization",
            "state_explorer_result", "bell_result", "parity_result", "randomness_diagnostics",
        ):
            value = st.session_state.get(key)
            if value is None:
                continue
            if isinstance(value, pd.DataFrame):
                value = value.to_dict(orient="records")
            data[key] = value
    return {
        "schema": "q-cryptonix-lab-report-v1",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source": "Reproducible showcase" if showcase else "Current Streamlit session",
        "results": data,
    }

with st.sidebar:
    st.markdown("### Report contents")
    include_showcase = st.checkbox("Generate showcase results if the session is empty", value=True)

if st.button("▶ Assemble report", type="primary", width="stretch"):
    report = build_report()
    if not report["results"] and include_showcase:
        report = build_report(showcase=True)
    st.session_state["experiment_report"] = report

report = st.session_state.get("experiment_report")
if report is None:
    st.info("Assemble a report to export the latest results from this session.")
else:
    results = report["results"]
    st.metric("Included workspace results", len(results))
    st.caption(f'{report["source"]} · created {report["created_utc"]}')
    if not results:
        st.warning("No lab output is available yet. Run a workspace experiment or enable the showcase bundle.")
    else:
        summary = pd.DataFrame([{"Workspace result": key, "Record type": type(value).__name__} for key, value in results.items()])
        st.markdown(summary.to_html(index=False, border=0, escape=True), unsafe_allow_html=True)
        st.download_button("Download complete report (JSON)", json.dumps(report, indent=2),
                           "q-cryptonix-experiment-report.json", "application/json")
        st.download_button("Download report index (CSV)", summary.to_csv(index=False),
                           "q-cryptonix-experiment-report-index.csv", "text/csv")
    with st.expander("Inspect report JSON"):
        st.json(report)
st.caption("The report is generated in this session and contains only the selected simulation outputs. It is not independently validated research or a security certification.")

