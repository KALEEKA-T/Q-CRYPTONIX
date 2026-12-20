"""Intercept-resend attack workspace."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib.pyplot as plt
import streamlit as st
from bb84.dashboard import apply_branding, page_header

apply_branding("Eve attack lab")
page_header("03 / THREAT ANALYSIS", "Eavesdropper attack laboratory", "Isolate the intercept-resend attack and observe how Eve's measurement disturbance changes the shared-key error rate.")

st.markdown("### Attack scenario")
st.markdown("""
- **Alice** prepares each qubit using a randomly selected Z or X basis.
- **Eve** intercepts a configurable fraction, measures in a random basis and resends a replacement state.
- **Bob** measures using an independently selected basis.
- Matching-basis positions are sifted; a disclosed sample estimates QBER.
""")
with st.sidebar:
    st.markdown("### Attack parameters")
    n_bits = st.select_slider("Signals", [256,512,1024,2048], value=1024)
    eve = st.slider("Intercepted fraction", 0.0, 1.0, 1.0, 0.05)
    seed = st.number_input("Seed", min_value=0, max_value=999999, value=84)
    run = st.button("▶ Execute attack", type="primary", use_container_width=True)

if run:
    from bb84.engine import simulate_bb84
    with st.spinner("Simulating Eve's intercept-resend measurement..."):
        result = simulate_bb84(n_bits=int(n_bits), eve_probability=eve, seed=int(seed))
    st.session_state["eve_attack_result"] = result.to_dict()

result = st.session_state.get("eve_attack_result")
if result:
    a,b,c = st.columns(3)
    a.metric("Eve interception", f'{result["eve_probability"]:.0%}')
    b.metric("Observed sample QBER", f'{result["qber"]:.2%}')
    c.metric("Simulator-only QBER", f'{result["simulator_qber"]:.2%}')
    if result["qber"] >= .11:
        st.error("Elevated sampled QBER: abort / investigate in this educational model.")
    else:
        st.warning("Below the 11% asymptotic reference. This does not prove that Eve is absent.")
    fig, ax = plt.subplots(figsize=(8,3.6))
    ax.bar(["Observed sample", "Simulator diagnostic"], [result["qber"]*100, result["simulator_qber"]*100])
    ax.axhline(25, linestyle="--", label="25% ideal full intercept-resend expectation")
    ax.axhline(11, linestyle=":", label="11% asymptotic reference")
    ax.set_ylabel("QBER (%)")
    ax.set_ylim(0, max(30, result["simulator_qber"]*120))
    ax.legend()
    ax.grid(axis="y", alpha=.2)
    st.pyplot(fig)
    plt.close(fig)
    st.caption("For ideal channels and sufficiently large samples, full random-basis intercept-resend tends toward 25% QBER. Finite samples fluctuate.")
    with st.expander("Full run data"):
        st.json(result)
else:
    st.info("The default scenario uses full intercept-resend. Execute the attack to generate evidence.")
