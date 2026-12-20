"""Repeated statistical experiments workspace."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib.pyplot as plt
import streamlit as st
from bb84.dashboard import apply_branding, page_header

apply_branding("Statistical research")
st.markdown(
    """<style>
    .qc-table-wrap { overflow-x:auto; border:1px solid #29445c; border-radius:12px; margin:.5rem 0 1rem; }
    table.qc-data-table { width:100%; border-collapse:collapse; color:#e8f0fa; font-size:.88rem; }
    table.qc-data-table th { background:#14263a; color:#8fe9dc; text-align:left; padding:11px 13px; white-space:nowrap; }
    table.qc-data-table td { padding:10px 13px; border-top:1px solid #29445c; white-space:nowrap; }
    table.qc-data-table tr:nth-child(even) td { background:rgba(20,38,58,.55); }
    </style>""",
    unsafe_allow_html=True,
)
page_header("04 / RESEARCH & EVIDENCE", "Statistical experiment suite", "Measure the relationship between Eve interception and QBER using repeated trials, confidence intervals and downloadable datasets.")

@st.cache_data(show_spinner="Running repeated BB84 trials...")
def eve_sweep(n_bits: int, repeats: int, seed: int, bit_noise: float, phase_noise: float):
    from bb84.experiments import run_eve_sweep
    return run_eve_sweep(n_bits=n_bits, repeats=repeats, seed=seed, bit_flip_probability=bit_noise, phase_flip_probability=phase_noise)

with st.sidebar:
    st.markdown("### Experiment design")
    n_bits = st.select_slider("Signals per trial", [128,256,512], value=256)
    repeats = st.slider("Repeats per Eve level", 2, 30, 10)
    seed = st.number_input("Base seed", min_value=0, max_value=999999, value=2026)
    bit_noise = st.slider("Bit-flip noise", 0.0, 0.20, 0.0, 0.01)
    phase_noise = st.slider("Phase-flip noise", 0.0, 0.20, 0.0, 0.01)
    run = st.button("▶ Run 0–100% Eve sweep", type="primary", use_container_width=True)

if run:
    frame = eve_sweep(int(n_bits), int(repeats), int(seed), bit_noise, phase_noise)
    st.session_state["eve_sweep_frame"] = frame

frame = st.session_state.get("eve_sweep_frame")
if frame is not None:
    st.markdown("### QBER response curve")
    fig, ax = plt.subplots(figsize=(9,4.5))
    x = frame["eve_probability"] * 100
    ax.plot(x, frame["mean_qber"]*100, marker="o", linewidth=2, label="Mean sampled QBER")
    ax.fill_between(x, frame["ci95_low"]*100, frame["ci95_high"]*100, alpha=.18, label="95% Student-t CI")
    ax.plot(x, frame["mean_simulator_qber"]*100, marker="s", linestyle=":", label="Mean simulator-only QBER")
    ax.axhline(11, linestyle="--", label="11% asymptotic reference")
    ax.axhline(25, linestyle=":", label="25% ideal full intercept-resend")
    ax.set(xlabel="Eve interception (%)", ylabel="QBER (%)")
    ax.grid(alpha=.25)
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)
    display = frame.copy()
    for column, fmt in {
        "eve_probability": "{:.0%}", "mean_qber": "{:.2%}", "qber_std": "{:.2%}",
        "ci95_low": "{:.2%}", "ci95_high": "{:.2%}", "mean_simulator_qber": "{:.2%}",
    }.items():
        display[column] = display[column].map(lambda value: fmt.format(value))
    st.markdown(
        '<div class="qc-table-wrap">' + display.to_html(index=False, border=0, escape=True, classes="qc-data-table") + '</div>',
        unsafe_allow_html=True,
    )
    st.download_button("Download Eve sweep (CSV)", frame.to_csv(index=False), "q-cryptonix-eve-sweep.csv", "text/csv")
    st.download_button("Download Eve sweep (JSON)", frame.to_json(orient="records", indent=2), "q-cryptonix-eve-sweep.json", "application/json")
else:
    st.info("Choose the sample size and repetitions, then run the sweep. The default design uses 11 Eve interception levels.")

st.divider()
st.markdown("### Visual-input comparison")
st.write("Compare OS-only hybrid runs with hybrid runs that also receive the current visual digest. Each run still uses fresh OS entropy.")
digest = st.session_state.get("visual_digest")
if not digest:
    st.info("First process a source in the Visual Entropy Lab. Its digest will become available here automatically.")
else:
    visual_repeats = st.slider("Trials per condition", 2, 20, 5)
    if st.button("Run visual-input comparison"):
        from bb84.experiments import run_visual_input_comparison
        with st.spinner("Running paired research conditions..."):
            comparison = run_visual_input_comparison(digest, n_bits=min(int(n_bits),512), repeats=visual_repeats)
        st.session_state["visual_comparison_frame"] = comparison
    comparison = st.session_state.get("visual_comparison_frame")
    if comparison is not None:
        display = comparison.copy()
        for column in ("sample_qber", "simulator_qber"):
            display[column] = display[column].map(lambda value: f"{value:.2%}")
        st.markdown(
            '<div class="qc-table-wrap">' + display.to_html(index=False, border=0, escape=True, classes="qc-data-table") + '</div>',
            unsafe_allow_html=True,
        )
        st.download_button("Download comparison (CSV)", comparison.to_csv(index=False), "q-cryptonix-visual-comparison.csv", "text/csv")
        st.caption("Exploratory application-level comparison only; it does not estimate entropy or prove a security improvement.")
