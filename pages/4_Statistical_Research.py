"""Repeated statistical experiments workspace."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib.pyplot as plt
import streamlit as st
from bb84.dashboard import PAGES, apply_branding, page_header

apply_branding("Statistical research")
page_header(
    "04 / RESEARCH & EVIDENCE",
    "Statistical experiment suite",
    "Run repeatable BB84 attack sweeps and compare three randomness-input conditions with confidence intervals and downloadable trial-level evidence.",
)


@st.cache_data(show_spinner="Running repeated BB84 trials...")
def eve_sweep(n_bits: int, repeats: int, seed: int, bit_noise: float, phase_noise: float):
    from bb84.experiments import run_eve_sweep
    return run_eve_sweep(
        n_bits=n_bits,
        repeats=repeats,
        seed=seed,
        bit_flip_probability=bit_noise,
        phase_flip_probability=phase_noise,
    )


with st.sidebar:
    st.markdown("### Eve-sweep design")
    n_bits = st.select_slider("Signals per trial", [128, 256, 512], value=256)
    repeats = st.slider("Repeats per Eve level", 2, 30, 10)
    seed = st.number_input("Research seed", min_value=0, max_value=999999, value=2026)
    bit_noise = st.slider("Bit-flip noise", 0.0, 0.20, 0.0, 0.01)
    phase_noise = st.slider("Phase-flip noise", 0.0, 0.20, 0.0, 0.01)
    run = st.button("▶ Run 0–100% Eve sweep", type="primary", use_container_width=True)

if run:
    frame = eve_sweep(int(n_bits), int(repeats), int(seed), bit_noise, phase_noise)
    st.session_state["eve_sweep_frame"] = frame

frame = st.session_state.get("eve_sweep_frame")
st.markdown("""<style>table.qc-data-table{width:100%;border-collapse:collapse;color:#e8f0fa;font-size:.86rem}table.qc-data-table th{background:#14263a;color:#8fe9dc;text-align:left;padding:10px}table.qc-data-table td{padding:9px 10px;border-top:1px solid #29445c}table.qc-data-table tr:nth-child(even) td{background:rgba(20,38,58,.55)}</style>""", unsafe_allow_html=True)
st.markdown("## Experiment A · Eavesdropper interception sweep")
st.write("Eleven interception levels are tested. Repeated seeded trials estimate the mean sampled QBER and its 95% confidence interval.")
if frame is not None:
    fig, ax = plt.subplots(figsize=(9, 4.5))
    x = frame["eve_probability"] * 100
    ax.plot(x, frame["mean_qber"] * 100, marker="o", linewidth=2, label="Mean sampled QBER")
    ax.fill_between(x, frame["ci95_low"] * 100, frame["ci95_high"] * 100, alpha=.18, label="95% CI")
    ax.plot(x, frame["mean_simulator_qber"] * 100, marker="s", linestyle=":", label="Simulator-only QBER")
    ax.axhline(11, linestyle="--", label="11% asymptotic reference")
    ax.axhline(25, linestyle=":", label="25% ideal full intercept-resend")
    ax.set(xlabel="Eve interception (%)", ylabel="QBER (%)")
    ax.grid(alpha=.25)
    ax.legend()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)
    st.markdown(frame.to_html(index=False, border=0, escape=True, classes="qc-data-table"), unsafe_allow_html=True)
    st.download_button("Download Eve sweep (CSV)", frame.to_csv(index=False), "q-cryptonix-eve-sweep.csv", "text/csv")
    st.download_button("Download Eve sweep (JSON)", frame.to_json(orient="records", indent=2), "q-cryptonix-eve-sweep.json", "application/json")
else:
    st.info("Choose the sample size and repetitions in the sidebar, then run the Eve sweep.")

st.divider()
st.markdown("## Experiment B · Three-condition randomness-input comparison")
st.markdown(
    """
    This experiment compares the BB84 simulator under the same protocol and channel
    settings using three input conditions:

    1. **OS entropy only** — no visual digest is supplied.
    2. **Recorded video + OS entropy** — a processed recorded-video digest is supplemental.
    3. **Live camera + OS entropy** — a processed camera snapshot digest is supplemental.

    Every trial still obtains fresh operating-system entropy. This evaluates application
    behavior and BB84 output statistics; it does **not** measure min-entropy or prove that
    visual input improves cryptographic security.
    """
)
sources = st.session_state.get("visual_sources", {})
video_digest = sources.get("recorded_video")
camera_digest = sources.get("live_camera")
if not video_digest or not camera_digest:
    st.warning(
        "The comparison needs both visual sources from the Visual Entropy Lab. "
        "Process a recorded clip and capture a camera snapshot, then return here."
    )
    st.page_link(PAGES["visual"], label="Open Visual Entropy Lab →", icon="🎞️")
else:
    left, right = st.columns(2)
    with left:
        visual_signals = st.select_slider(
            "Signals per visual-comparison trial", [128, 256, 512], value=256, key="visual-signals"
        )
    with right:
        visual_repeats = st.slider(
            "Independent trials per condition", 2, 30, 30, key="visual-repeats"
        )
    visual_eve = st.slider("Eve interception for all conditions", 0.0, 1.0, 0.0, 0.05, key="visual-eve")
    visual_bit_noise = st.slider("Bit-flip channel noise", 0.0, 0.20, 0.0, 0.01, key="visual-bit-noise")
    visual_phase_noise = st.slider("Phase-flip channel noise", 0.0, 0.20, 0.0, 0.01, key="visual-phase-noise")
    if st.button("▶ Run three-condition comparison", type="primary", use_container_width=True):
        from bb84.experiments import run_three_condition_visual_comparison
        with st.spinner("Running independent OS-only, recorded-video and live-camera trials..."):
            raw = run_three_condition_visual_comparison(
                recorded_video_digest=video_digest,
                live_camera_digest=camera_digest,
                n_bits=int(visual_signals),
                repeats=int(visual_repeats),
                eve_probability=float(visual_eve),
                bit_flip_probability=float(visual_bit_noise),
                phase_flip_probability=float(visual_phase_noise),
            )
        st.session_state["three_condition_raw"] = raw

    raw = st.session_state.get("three_condition_raw")
    if raw is not None:
        from bb84.experiments import summarize_three_condition_comparison
        summary = summarize_three_condition_comparison(raw)
        st.markdown("### Summary of observed results")
        st.markdown(summary.to_html(index=False, border=0, escape=True, classes="qc-data-table"), unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(9, 4.5))
        positions = list(range(len(summary)))
        means = summary["mean_sample_qber"] * 100
        lower = (summary["mean_sample_qber"] - summary["ci95_low"]) * 100
        upper = (summary["ci95_high"] - summary["mean_sample_qber"]) * 100
        ax.errorbar(positions, means, yerr=[lower, upper], fmt="o", capsize=6, linewidth=2)
        ax.set_xticks(positions, summary["condition"], rotation=12, ha="right")
        ax.set_ylabel("Mean sampled QBER (%)")
        ax.set_title("Three-condition BB84 output comparison (95% t confidence intervals)")
        ax.grid(axis="y", alpha=.25)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.markdown("### Trial-level evidence")
        st.markdown(raw.to_html(index=False, border=0, escape=True, classes="qc-data-table"), unsafe_allow_html=True)
        st.download_button(
            "Download raw trial results (CSV)",
            raw.to_csv(index=False),
            "q-cryptonix-three-condition-trials.csv",
            "text/csv",
        )
        st.download_button(
            "Download summary (CSV)",
            summary.to_csv(index=False),
            "q-cryptonix-three-condition-summary.csv",
            "text/csv",
        )
        st.download_button(
            "Download raw trial results (JSON)",
            raw.to_json(orient="records", indent=2),
            "q-cryptonix-three-condition-trials.json",
            "application/json",
        )
        st.caption(
            "Confidence intervals describe the mean sampled QBER across independent trials. "
            "They are not entropy estimates, finite-key security proofs or evidence of a "
            "cryptographic advantage from visual input."
        )
