"""Focused BB84 simulator workspace."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
from bb84.dashboard import apply_branding, page_header

apply_branding("BB84 simulator")
page_header("01 / CORE PROTOCOL", "BB84 protocol simulator", "Configure the quantum channel, run Alice–Bob key exchange and inspect the protocol-facing security statistics.")

with st.sidebar:
    st.markdown("### Run configuration")
    n_bits = st.select_slider("Signals transmitted", [128, 256, 512, 1024, 2048], value=512)
    eve = st.slider("Eve interception probability", 0.0, 1.0, 0.0, 0.05, format="%.2f")
    bit_noise = st.slider("Bit-flip probability", 0.0, 0.20, 0.0, 0.01, format="%.2f")
    phase_noise = st.slider("Phase-flip probability", 0.0, 0.20, 0.0, 0.01, format="%.2f")
    mode_label = st.radio("Randomness source", ["Reproducible research", "Experimental hybrid"])
    seed = st.number_input("Research seed", min_value=0, max_value=999999, value=2026)
    run = st.button("▶ Run simulation", type="primary", use_container_width=True)

mode = "research" if mode_label == "Reproducible research" else "hybrid"
visual_digest = st.session_state.get("visual_digest") if mode == "hybrid" else None
if run:
    from bb84.engine import simulate_bb84
    with st.spinner("Executing quantum circuits with Qiskit Aer..."):
        result = simulate_bb84(
            n_bits=int(n_bits), eve_probability=eve,
            bit_flip_probability=bit_noise, phase_flip_probability=phase_noise,
            seed=int(seed) if mode == "research" else None,
            randomness_mode=mode, visual_entropy_digest=visual_digest,
            trace_limit=32,
        )
    st.session_state["bb84_result"] = result.to_dict()

result = st.session_state.get("bb84_result")
if result is None:
    st.markdown("### Ready to run")
    st.info("Set the experiment parameters in the left panel, then select **Run simulation**. The results will appear here.")
    st.markdown("#### What this workspace calculates")
    a,b,c = st.columns(3)
    a.markdown("**01 · Basis sifting**\n\nKeep only positions where Alice and Bob chose the same basis.")
    b.markdown("**02 · QBER sampling**\n\nReveal a random sample to estimate the quantum bit error rate.")
    c.markdown("**03 · Candidate key**\n\nExclude disclosed sample bits from the remaining candidate key.")
else:
    st.markdown("### Simulation outcome")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Signals", result["transmissions"])
    c2.metric("Sifted bits", result["sifted_count"])
    c3.metric("Sample QBER", f'{result["qber"]:.2%}')
    c4.metric("Candidate bits", result["final_key_length"])
    if result["qber"] >= .11:
        st.error(result["security_status"])
    else:
        st.warning(result["security_status"])
    st.caption(f'Randomness mode: {result["randomness_mode"]} · Visual digest mixed: {result["visual_entropy_used"]}')
    st.markdown("#### Statistical evidence")
    x,y,z = st.columns(3)
    x.metric("95% Wilson lower bound", f'{result["qber_ci_low"]:.2%}')
    y.metric("95% Wilson upper bound", f'{result["qber_ci_high"]:.2%}')
    z.metric("Disclosed sample", result["qber_sample_size"])
    st.progress(min(1.0, result["qber"]))
    st.caption("The sample is excluded from the candidate key. The 11% value is an asymptotic reference under specific assumptions, not a univ    st.metric("Simulator-only full sifted QBER", f'{result["simulator_qber"]:.2%}')
    st.caption("Internal diagnostic only: a real QKD protocol cannot reveal every sifted bit to calculate this value.")
    trace = result.get("signal_trace", [])
    if trace:
        with st.expander(f"Inspect signal-by-signal trace (first {len(trace)} signals)"):
            st.dataframe(trace, hide_index=True, use_container_width=True)
            st.caption(
                "This educational simulator trace exposes internal values for inspection. "
                "It is not a real protocol transcript or a secure key."
            )
            st.download_button(
                "Download signal trace (CSV)",
                __import__("pandas").DataFrame(trace).to_csv(index=False),
                "q-cryptonix-signal-trace.csv",
                "text/csv",
            )
    with st.expander("Inspect candidate keys (educational only)"):
        st.code(f'Alice: {result["alice_key"] or "(empty)"}\nBob:   {result["bob_key"] or "(empty)"}')
        st.write("Candidate keys match:", result["alice_key"] == result["bob_key"])
    st.download_button("Download run report (JSON)", json.dumps(result, indent=2), "q-cryptonix-bb84-result.json", "application/json")
    if st.button("Clear current result"):
        st.session_state.pop("bb84_result", None)
        st.rerun()
