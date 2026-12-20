"""Interactive Streamlit dashboard for the Q-Cryptonix BB84 simulator."""
from __future__ import annotations

import sys
from pathlib import Path

# The project uses a src/ layout. Streamlit Cloud runs app.py from the
# repository root, so add src/ to Python's import path before importing bb84.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from bb84 import simulate_bb84
from bb84.experiments import run_eve_sweep

st.set_page_config(page_title="Q-Cryptonix | BB84 Lab", page_icon="🔐", layout="wide")
st.title("🔐 Q-CRYPTONIX")
st.subheader("BB84 Quantum Key Distribution & Eavesdropper Detection")
st.caption("Educational simulation using Qiskit Aer • Not a real quantum network or security certification")

with st.sidebar:
    st.header("Experiment controls")
    n_bits = st.select_slider("Signals sent", options=[128, 256, 512, 1024], value=256)
    eve = st.slider("Eve interception probability", 0.0, 1.0, 0.0, 0.05)
    bit_noise = st.slider("Bit-flip channel probability", 0.0, 0.20, 0.0, 0.01)
    phase_noise = st.slider("Phase-flip channel probability", 0.0, 0.20, 0.0, 0.01)
    seed = st.number_input("Random seed", min_value=0, max_value=999999, value=2026)
    run = st.button("Run BB84 simulation", type="primary", use_container_width=True)

if run:
    with st.spinner("Preparing and measuring quantum circuits with Qiskit Aer..."):
        result = simulate_bb84(
            n_bits=n_bits, eve_probability=eve,
            bit_flip_probability=bit_noise,
            phase_flip_probability=phase_noise, seed=int(seed)
        )
    st.session_state["result"] = result

result = st.session_state.get("result")
if result is None:
    st.info("Choose experiment settings in the sidebar and click **Run BB84 simulation**.")
else:
    a, b, c, d = st.columns(4)
    a.metric("Signals transmitted", result.transmissions)
    b.metric("Sifted bits", result.sifted_count)
    c.metric("Sample QBER", f"{result.qber:.1%}")
    d.metric("Final key bits", result.final_key_length)
    st.markdown("### Security indicator")
    if result.qber >= 0.11:
        st.error(result.security_status)
    else:
        st.warning(result.security_status)
    st.caption(
        f"QBER estimated from {result.qber_sample_size} disclosed sample bits. "
        "The sample is excluded from the displayed candidate key."
    )
    with st.expander("Inspect candidate keys (educational only)"):
        st.write("Alice:", result.alice_key or "(empty)")
        st.write("Bob:  ", result.bob_key or "(empty)")
        st.write("Candidate keys match:", result.alice_key == result.bob_key)
    st.json(result.to_dict())

st.divider()
st.markdown("### Eve interception experiment")
st.write("Sweep the interception probability and observe how the sampled QBER changes.")
if st.button("Run Eve sweep (0%–100%)"):
    with st.spinner("Running repeated BB84 experiments..."):
        frame = run_eve_sweep(n_bits=min(n_bits, 512), repeats=3, seed=int(seed))
    st.session_state["sweep"] = frame

if "sweep" in st.session_state:
    frame = st.session_state["sweep"]
    st.dataframe(frame, use_container_width=True, hide_index=True)
    fig, ax = plt.subplots()
    ax.plot(frame["eve_probability"] * 100, frame["mean_qber"] * 100, marker="o", label="Mean sampled QBER")
    ax.axhline(11, linestyle="--", label="11% asymptotic reference")
    ax.axhline(25, linestyle=":", label="25% ideal full intercept-resend expectation")
    ax.set(xlabel="Eve interception (%)", ylabel="Mean sampled QBER (%)", title="QBER vs. Eve interception")
    ax.grid(alpha=0.25)
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)

st.divider()
st.markdown("""
**How to interpret this lab**
1. Alice randomly prepares bits in the Z or X basis.
2. Eve may intercept a signal, measure in a random basis and resend a new state.
3. Bob measures in a randomly selected basis.
4. Alice and Bob retain only matching-basis positions (basis sifting).
5. A random sample is disclosed to estimate QBER; those sample bits are excluded from the candidate key.

**Important:** 11% is an asymptotic reference under specific assumptions, not a universal security guarantee. A low sampled QBER does not prove the absence of an attacker. This project does not implement authenticated classical communication, finite-key proofs, error correction, privacy amplification or physical quantum hardware.
""")
