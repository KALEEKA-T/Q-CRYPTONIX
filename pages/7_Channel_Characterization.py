"""Measure how one Pauli-noise axis changes BB84 outcomes."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from bb84.dashboard import apply_branding, page_header
from bb84.experiments import run_channel_noise_sweep

apply_branding("Channel characterization")
page_header(
    "07 / CHANNEL ENGINEERING",
    "Channel characterization",
    "Vary bit-flip or phase-flip noise while holding the other channel setting fixed, then compare repeated Qiskit Aer trials.",
)

with st.sidebar:
    st.markdown("### Probe design")
    n_bits = st.select_slider("Signals per trial", [128, 256, 512, 1024], value=256)
    repeats = st.slider("Independent repeats per level", 2, 12, 4)
    axis = st.radio("Noise axis to vary", ["Bit-flip (Pauli X)", "Phase-flip (Pauli Z)"])
    fixed_noise = st.slider("Fixed other noise", 0.0, 0.20, 0.0, 0.01)
    seed = st.number_input("Research seed", 0, 999999, 2026)
    run = st.button("▶ Characterize channel", type="primary", width="stretch")

if run:
    with st.spinner("Running repeated Qiskit channel probes..."):
        frame = run_channel_noise_sweep(
            n_bits=int(n_bits),
            repeats=int(repeats),
            seed=int(seed),
            varying_noise="bit" if axis.startswith("Bit") else "phase",
            fixed_probability=float(fixed_noise),
        )
    st.session_state["channel_characterization"] = frame
    st.session_state["channel_characterization_settings"] = {
        "signals": int(n_bits), "repeats": int(repeats),
        "axis": axis, "fixed_noise": float(fixed_noise), "seed": int(seed),
    }

frame = st.session_state.get("channel_characterization")
if frame is None:
    st.info("Choose the probe size and noise axis, then run the characterization.")
else:
    settings = st.session_state["channel_characterization_settings"]
    st.caption(
        f'{settings["signals"]} signals · {settings["repeats"]} trials per level · '
        f'{settings["axis"]} varied · other noise {settings["fixed_noise"]:.0%} · seed {settings["seed"]}'
    )
    fig, ax = plt.subplots(figsize=(9, 4.5))
    x = frame["noise_probability"] * 100
    mean = frame["mean_qber"] * 100
    lower = (frame["mean_qber"] - frame["ci95_low"]) * 100
    upper = (frame["ci95_high"] - frame["mean_qber"]) * 100
    ax.errorbar(x, mean, yerr=[lower, upper], fmt="o-", capsize=5,
                label="Mean sampled QBER · 95% t interval")
    ax.plot(x, frame["mean_simulator_qber"] * 100, "s:",
            label="Mean simulator-only full-sifted QBER")
    if settings["fixed_noise"] == 0:
        ax.plot(x, x / 2, "--", alpha=.8, label="Ideal single-axis expectation · p/2")
    ax.set(xlabel=f'{settings["axis"]} probability (%)', ylabel="QBER (%)",
           title="Pauli-noise response across repeated trials")
    ax.set_ylim(bottom=0)
    ax.grid(alpha=.25)
    ax.legend(fontsize=8)
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)

    report = frame.rename(columns={
        "noise_type": "Noise axis",
        "noise_probability": "Noise probability",
        "fixed_other_noise": "Fixed other noise",
        "mean_qber": "Mean sample QBER",
        "qber_std": "QBER standard deviation",
        "ci95_low": "Mean QBER 95% CI low",
        "ci95_high": "Mean QBER 95% CI high",
        "mean_simulator_qber": "Mean simulator-only QBER",
        "repeats": "Independent trials",
    })
    st.markdown(report.to_html(index=False, border=0, escape=True), unsafe_allow_html=True)
    st.download_button("Download channel data (CSV)", report.to_csv(index=False),
                       "q-cryptonix-channel-characterization.csv", "text/csv")
    st.caption(
        "The intervals describe the mean sampled QBER across seeded trials. The dotted "
        "diagnostic uses internal simulator values; it is not visible on a real protocol link."
    )

