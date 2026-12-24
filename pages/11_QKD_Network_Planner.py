"""Topology sketch and trust-assumption planner for relay QKD paths."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from bb84.advanced_labs import plan_trusted_relay_path
from bb84.dashboard import apply_branding, page_header

apply_branding("QKD network planner")
page_header(
    "11 / NETWORK ARCHITECTURE",
    "QKD network planner",
    "Sketch a point-to-point relay path and make intermediate trust assumptions explicit.",
)

with st.sidebar:
    st.markdown("### Path design")
    relays = st.slider("Intermediate relay nodes", 0, 8, 2)
    trust = st.radio("Trust assumption", ["trusted relays", "research endpoints only"])
    label = st.text_input("Network label", "Recruiter demo path", max_chars=48)

plan = plan_trusted_relay_path(relays, trust)
st.markdown(f"### {label or 'QKD path'}")
st.markdown(
    "<div style='display:flex;flex-wrap:wrap;align-items:center;gap:8px'>" +
    "<span class='qc-tag'>" + "</span><span style='color:#c7ff3d'>→</span><span class='qc-tag'>".join(plan["nodes"]) +
    "</span></div>",
    unsafe_allow_html=True,
)
a, b, c = st.columns(3)
a.metric("Link segments", plan["segments"])
b.metric("Intermediate relays", plan["relay_count"])
c.metric("Trusted relay nodes", plan["trusted_intermediate_nodes"])
st.markdown("### Trust review")
if trust == "trusted relays" and relays:
    st.warning(f"{relays} intermediate node(s) are trusted with key material under this sketch. A compromised relay can expose relayed keys.")
else:
    st.info("The sketch assigns no trusted intermediate key-holding nodes. It does not model how endpoints establish a secure end-to-end key across the path.")
st.write(f"This path has **{plan['segments']}** point-to-point segment(s).")
st.download_button("Download topology sketch (JSON)", json.dumps({"label": label, **plan}, indent=2),
                   "q-cryptonix-network-plan.json", "application/json")
st.caption("Architecture sketch only. It does not estimate distance, throughput, hardware cost, availability, or security guarantees.")

