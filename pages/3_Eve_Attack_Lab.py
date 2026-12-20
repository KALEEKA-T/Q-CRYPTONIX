"""Guided intercept-resend attack workspace."""
from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib.pyplot as plt
import streamlit as st
from bb84.dashboard import apply_branding, page_header

apply_branding("Eve attack lab")
page_header(
    "03 / THREAT ANALYSIS",
    "Eavesdropper attack laboratory",
    "Understand how an interception attempt can disturb a quantum key exchange—and how the disturbance can be detected.",
)
st.page_link("pages/0_Home.py", label="← Back to project overview")

st.markdown("## First, understand the story")
st.markdown("""
In BB84, **Alice** wants to establish a secret key with **Bob**. Alice encodes random bits
into quantum states (qubits). **Eve**, an eavesdropper, may try to intercept and measure
some of those states before forwarding them to Bob.

A measurement in the wrong basis can disturb a qubit. Alice and Bob can estimate this
disturbance by comparing a small sample of their matching-basis results. The error rate
in that sample is called the **quantum bit error rate (QBER)**.
""")
st.markdown("### The three participants")
a, e, b = st.columns(3)
with a:
    st.markdown("#### 🟦 Alice · sender")
    st.write("Creates random bits and encodes them using randomly selected quantum bases.")
with e:
    st.markdown("#### 🟥 Eve · eavesdropper")
    st.write("Attempts to intercept, measure and resend a selected fraction of the qubits.")
with b:
    st.markdown("#### 🟩 Bob · receiver")
    st.write("Measures incoming qubits. Alice and Bob keep only positions where their bases match.")
st.info("**This experiment demonstrates:** the BB84 intercept–resend attack. It is an educational simulation, not a live quantum network or a security certification.")

st.markdown("---")
st.markdown("## 1 · Configure your experiment")
st.write("Start with **0% Eve** as your baseline. Then try **50%** and **100%** interception and compare the results.")
left, right = st.columns([1.15, 1], gap="large")
with left:
    signals = st.select_slider("How many qubits should Alice send?", options=[256, 512, 1024, 2048], value=1024,
        help="More signals usually make the measured error rate more stable.")
    eve = st.slider("How much does Eve intercept?", 0.0, 1.0, 1.0, 0.05, format="%.0f%%",
        help="0% = Eve does not intercept. 100% = Eve attempts to intercept every qubit.")
    seed = st.number_input("Experiment seed (for repeatability)", min_value=0, max_value=999999, value=84, step=1)
with right:
    st.markdown("### Try these scenarios")
    st.markdown("""
    - **0% interception:** baseline; no Eve attack.
    - **50% interception:** partial attack; some qubits are disturbed.
    - **100% interception:** full attack; ideal BB84 intercept–resend tends toward 25% QBER.
    """)
    st.caption("A single finite run can vary. Repeated experiments are more informative.")
run = st.button("▶ Run intercept–resend experiment", type="primary", use_container_width=True)
if run:
    from bb84.engine import simulate_bb84
    with st.spinner("Simulating Alice, Eve and Bob…"):
        result = simulate_bb84(n_bits=int(signals), eve_probability=float(eve), seed=int(seed))
    st.session_state["eve_attack_result"] = result.to_dict()

result = st.session_state.get("eve_attack_result")
st.markdown("---")
st.markdown("## 2 · Results and what they mean")
if result:
    st.caption("Results from your most recent run.")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Qubits sent", f'{result["transmissions"]:,}')
    c2.metric("Matching-basis bits", f'{result["sifted_count"]:,}')
    c3.metric("Sample QBER", f'{result["qber"]:.1%}')
    c4.metric("Candidate key bits", f'{result["final_key_length"]:,}')
    qber = float(result["qber"])
    if qber >= 0.11:
        st.error("The sample QBER is above the 11% reference used in this educational model. A real system would apply a formally specified abort and post-processing procedure.")
    else:
        st.warning("The sample QBER is below the 11% reference. This does **not** prove that Eve is absent.")
    st.markdown("### Reading the chart")
    st.write("QBER is the percentage of disclosed test bits that disagree between Alice and Bob. Higher QBER can be caused by eavesdropping **or** channel noise.")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    vals = [result["qber"] * 100, result["simulator_qber"] * 100]
    bars = ax.bar(["Public test sample", "Full sifted set*"], vals, width=0.55)
    ax.axhline(11, linestyle="--", label="11% illustrative reference")
    ax.axhline(25, linestyle=":", label="25% ideal full-attack expectation")
    ax.set_ylabel("Bit error rate (%)")
    ax.set_ylim(0, max(30, max(vals) + 5))
    ax.set_title("How often do Alice's and Bob's bits disagree?")
    ax.grid(axis="y", alpha=0.2)
    ax.legend(frameon=False)
    for bar, value in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()+0.5, f"{value:.1f}%", ha="center")
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)
    st.caption("*The full-sifted-set value is visible only because this is a simulator. A real QKD system must not disclose every sifted bit to calculate it.")
    with st.expander("How to interpret this run"):
        st.markdown("""
        1. Run the baseline at 0% interception.
        2. Increase Eve's interception to 50%, then 100%.
        3. Compare the sample QBER values.
        4. Remember: QBER indicates disturbance, but does not identify its cause by itself.
        """)
    with st.expander("Detailed simulator output (technical view)"):
        st.json(result)
else:
    st.info("No results yet. Configure the experiment above and press **Run intercept–resend experiment**. Start at 0%, then compare with 100%.")
st.markdown("---")
st.markdown("## 3 · Key takeaway")
st.markdown("""
In an ideal, noiseless BB84 model, full random-basis intercept–resend tends toward
**25% QBER** over sufficiently large samples. This is the disturbance the experiment
is designed to illustrate.

The **11% value is an educational asymptotic reference**, not a universal security
guarantee. Real QKD also requires authenticated classical communication, error
correction, privacy amplification, finite-key analysis and a defined threat model.
""")
st.page_link("pages/4_Statistical_Research.py", label="Next: explore repeated experiments →")
