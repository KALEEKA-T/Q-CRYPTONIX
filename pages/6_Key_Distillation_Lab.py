"""Educational estimator for reconciliation and privacy-amplification budgets."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import json
import math
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from bb84.dashboard import apply_branding, page_header
from bb84.postprocessing import estimate_key_budget

apply_branding("Key distillation lab")
page_header(
    "06 / CLASSICAL POST-PROCESSING",
    "Key distillation lab",
    "Explore how error-correction leakage and privacy amplification reduce candidate-key length after QBER sampling.",
)

latest = st.session_state.get("bb84_result", {})
default_bits = min(4096, max(128, int(latest.get("final_key_length", 512))))
default_qber = min(0.20, float(latest.get("qber", 0.03)))

with st.sidebar:
    st.markdown("### Distillation assumptions")
    candidate_bits = st.slider("Candidate bits before post-processing", 0, 4096, default_bits, 32)
    qber = st.slider("Observed sample QBER", 0.0, 0.25, default_qber, 0.005, format="%.3f")
    efficiency = st.slider("Reconciliation efficiency factor", 1.0, 1.5, 1.15, 0.05)
    failure_probability = st.select_slider(
        "Privacy failure budget",
        options=[1e-3, 1e-6, 1e-9, 1e-12],
        value=1e-9,
        format_func=lambda value: f"10⁻{int(round(-math.log10(value)))}",
    )

budget = estimate_key_budget(candidate_bits, qber, efficiency, failure_probability)
a, b, c, d = st.columns(4)
a.metric("Candidate bits", budget["candidate_bits"])
b.metric("Reconciliation leakage", budget["reconciliation_leakage_bits"])
c.metric("Privacy penalty", budget["privacy_penalty_bits"])
d.metric("Estimated output bits", budget["estimated_output_bits"])

st.markdown("### What-if curve")
points = []
for point in range(0, 251, 5):
    trial = estimate_key_budget(candidate_bits, point / 1000, efficiency, failure_probability)
    points.append({"Sample QBER (%)": point / 10, "Estimated bits": trial["estimated_output_bits"]})
curve = pd.DataFrame(points).set_index("Sample QBER (%)")
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(curve.index, curve["Estimated bits"], color="#a855f7", linewidth=2.5)
ax.set(xlabel="Sample QBER (%)", ylabel="Estimated output bits",
       title="Estimated output budget as observed QBER changes")
ax.grid(alpha=.25)
fig.tight_layout()
st.pyplot(fig, width="stretch")
plt.close(fig)

st.markdown("### Budget breakdown")
st.markdown(
    pd.DataFrame([budget]).to_html(index=False, border=0, escape=True),
    unsafe_allow_html=True,
)
st.download_button(
    "Download estimate (JSON)",
    json.dumps(budget, indent=2),
    "q-cryptonix-key-distillation-estimate.json",
    "application/json",
)
st.info(
    "This is a teaching estimate using f·n·h₂(QBER) leakage and a 2·log₂(1/ε) "
    "privacy penalty. It does not implement error correction, universal hashing, "
    "composable finite-key analysis or a security proof, and it does not create a secure key."
)

