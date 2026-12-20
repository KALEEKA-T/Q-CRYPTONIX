"""Interactive Streamlit dashboard for the Q-Cryptonix BB84 simulator."""
from __future__ import annotations

import json
import sys
from pathlib import Path

# Streamlit Cloud runs app.py from the repository root; expose the src/ package.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import matplotlib.pyplot as plt
import streamlit as st

from bb84 import analyse_image_uploads, analyse_video_upload

st.set_page_config(page_title="Q-Cryptonix | Hybrid Entropy QKD Lab", page_icon="🔐", layout="wide")


@st.cache_data(show_spinner="Analysing uploaded visual input...")
def _cached_image_analysis(payloads: tuple[bytes, ...]):
    return analyse_image_uploads(payloads)


@st.cache_data(show_spinner="Decoding and analysing video...")
def _cached_video_analysis(payload: bytes, filename: str):
    return analyse_video_upload(payload, filename=filename)


@st.cache_data(show_spinner=False)
def _cached_eve_sweep(n_bits: int, repeats: int, seed: int, bit_noise: float, phase_noise: float):
    from bb84.experiments import run_eve_sweep
    return run_eve_sweep(
        n_bits=n_bits,
        repeats=repeats,
        seed=seed,
        bit_flip_probability=bit_noise,
        phase_flip_probability=phase_noise,
    )
st.title("🔐 Q-CRYPTONIX")
st.subheader("Hybrid Entropy-Assisted BB84 Quantum Key Distribution")
st.caption("BB84 + visual entropy research + eavesdropper analysis • Educational simulator, not production QKD")

st.markdown("### 1. Visual entropy laboratory")
st.write(
    "Provide a live camera snapshot, multiple image frames, or recorded video. "
    "Visual data is supplemental input; operating-system entropy remains mandatory."
)
left, right = st.columns(2)
with left:
    camera_frame = st.camera_input("Capture a lava-lamp / moving-scene frame")
    image_frames = st.file_uploader(
        "Or upload image frames",
        type=["png", "jpg", "jpeg", "bmp"],
        accept_multiple_files=True,
        key="visual_images",
    )
with right:
    bundled_clips = {
        "Do not use a bundled clip": None,
        "Wikimedia lava lamp clip 01 (55 seconds)": "Lava_lamp_(oT)_01_ies.ogv",
        "Wikimedia lava lamp clip 02 (1 minute 42 seconds)": "Lava_lamp_(oT)_02_ies.ogv",
        "Wikimedia lava lamp clip 05 (3 minutes 48 seconds)": "Lava_lamp_(oT)_05_ies.ogv",
    }
    bundled_choice = st.selectbox(
        "Test with a repository lava-lamp dataset",
        options=list(bundled_clips),
        help="Uses the attributed Wikimedia Commons benchmark clips committed in datasets/lava_lamp/raw. Recorded footage is for repeatable research, not fresh live entropy.",
    )
    video_file = st.file_uploader(
        "Or upload your own recorded footage",
        type=["ogv", "mp4", "mov", "avi", "mkv"],
        accept_multiple_files=False,
        key="visual_video",
    )
    st.caption("Video processing samples up to 120 frames. Camera input is a snapshot, not continuous capture.")

visual_digest = None
visual_report = None
try:
    bundled_filename = bundled_clips[bundled_choice]
    bundled_path = (
        Path(__file__).resolve().parent / "datasets" / "lava_lamp" / "raw" / bundled_filename
        if bundled_filename
        else None
    )
    if bundled_path is not None:
        if not bundled_path.is_file():
            st.error(f"Bundled benchmark file is missing: {bundled_path.name}")
        else:
            visual_digest, visual_report = _cached_video_analysis(
                bundled_path.read_bytes(), bundled_path.name
            )
    elif video_file is not None:
        visual_digest, visual_report = _cached_video_analysis(video_file.getvalue(), video_file.name)
    else:
        payloads = [f.getvalue() for f in (image_frames or [])]
        if camera_frame is not None:
            payloads.append(camera_frame.getvalue())
        if payloads:
            visual_digest, visual_report = _cached_image_analysis(tuple(payloads))
except Exception as exc:
    st.error(f"Could not process visual input: {exc}")

if visual_report is not None:
    st.success(
        f"Processed {visual_report.frames_processed} frame(s); "
        f"{visual_report.bytes_processed:,} normalized pixel bytes."
    )
    st.json(visual_report.to_dict())
    st.caption("The digest is an input to the hybrid RNG, not proof that the footage contains a known amount of entropy.")
else:
    st.info("No visual source loaded. Hybrid mode still uses operating-system randomness.")

st.divider()
st.markdown("### 2. BB84 experiment controls")
with st.sidebar:
    st.header("Experiment controls")
    n_bits = st.select_slider("Signals sent", options=[128, 256, 512, 1024, 2048], value=256)
    eve = st.slider("Eve interception probability", 0.0, 1.0, 0.0, 0.05)
    bit_noise = st.slider("Bit-flip channel probability", 0.0, 0.20, 0.0, 0.01)
    phase_noise = st.slider("Phase-flip channel probability", 0.0, 0.20, 0.0, 0.01)
    randomness_mode = st.radio(
        "Randomness mode",
        ["research", "hybrid"],
        format_func=lambda value: "Reproducible research (seeded)" if value == "research" else "OS-seeded hybrid RNG (experimental)",
    )
    seed = st.number_input("Research seed", min_value=0, max_value=999999, value=2026)
    run = st.button("Run BB84 simulation", type="primary", use_container_width=True)

if run:
    if randomness_mode == "research" and visual_digest is not None:
        st.warning("Visual input is ignored in reproducible research mode. Select hybrid mode to mix it as supplemental input.")
    from bb84.engine import simulate_bb84

    with st.spinner("Preparing and measuring BB84 quantum circuits with Qiskit Aer..."):
        result = simulate_bb84(
            n_bits=n_bits,
            eve_probability=eve,
            bit_flip_probability=bit_noise,
            phase_flip_probability=phase_noise,
            seed=int(seed) if randomness_mode == "research" else None,
            randomness_mode=randomness_mode,
            visual_entropy_digest=visual_digest if randomness_mode == "hybrid" else None,
        )
    st.session_state["result"] = result

result = st.session_state.get("result")
if result is None:
    st.info("Choose experiment settings and click **Run BB84 simulation**.")
else:
    a, b, c, d = st.columns(4)
    a.metric("Signals transmitted", result.transmissions)
    b.metric("Sifted bits", result.sifted_count)
    c.metric("Sample QBER", f"{result.qber:.1%}")
    d.metric("Final candidate bits", result.final_key_length)
    st.markdown("### Security indicator")
    if result.qber >= 0.11:
        st.error(result.security_status)
    else:
        st.warning(result.security_status)
    st.caption(
        f"Randomness mode: {result.randomness_mode} | "
        f"Visual input mixed: {'yes' if result.visual_entropy_used else 'no'}"
    )
    st.caption(
        f"Sample QBER: {result.qber:.2%} | 95% Wilson interval: "
        f"{result.qber_ci_low:.2%}–{result.qber_ci_high:.2%} "
        f"({result.qber_sample_size} disclosed bits). The sample is excluded from the candidate key."
    )
    st.metric("Simulator-only full sifted QBER", f"{result.simulator_qber:.2%}")
    st.caption(
        "Simulator-only ground truth uses all sifted bits internally. A real QKD protocol "
        "must not disclose all sifted bits to calculate this value."
    )
    with st.expander("Inspect candidate keys (educational only)"):
        st.write("Alice:", result.alice_key or "(empty)")
        st.write("Bob:", result.bob_key or "(empty)")
        st.write("Candidate keys match:", result.alice_key == result.bob_key)
    st.json(result.to_dict())
    st.download_button(
        "Download simulation result (JSON)",
        data=json.dumps(result.to_dict(), indent=2),
        file_name="q-cryptonix-bb84-result.json",
        mime="application/json",
    )

st.divider()
st.markdown("### 3. Statistical eavesdropper experiment")
st.write(
    "Compare repeated trials across Eve interception probabilities. The shaded band is a "
    "95% confidence interval for the mean sampled QBER; the simulator-only curve is diagnostic."
)
sweep_repeats = st.slider("Repetitions per interception level", 3, 30, 3, 1)
st.caption("Free-tier-friendly defaults: 256 signals and 3 repeats. Increase these for longer research runs when CPU capacity allows.")
if st.button("Run Eve sweep (0%–100%)"):
    with st.spinner("Running repeated BB84 experiments..."):
        frame = _cached_eve_sweep(
            n_bits=min(n_bits, 512),
            repeats=sweep_repeats,
            seed=int(seed),
            bit_noise=bit_noise,
            phase_noise=phase_noise,
        )
    st.session_state["sweep"] = frame

if "sweep" in st.session_state:
    frame = st.session_state["sweep"]
    # Avoid Streamlit's Arrow-backed dataframe renderer on Python 3.14
    # environments where the installed PyArrow binary may fail to initialise.
    # A plain-text results table is robust and keeps all experiment values visible.
    st.code(frame.to_string(index=False), language="text")
    fig, ax = plt.subplots()
    x_values = frame["eve_probability"] * 100
    ax.plot(x_values, frame["mean_qber"] * 100, marker="o", label="Mean sampled QBER")
    ax.fill_between(
        x_values,
        frame["ci95_low"] * 100,
        frame["ci95_high"] * 100,
        alpha=0.18,
        label="95% CI for mean sampled QBER",
    )
    ax.plot(
        x_values,
        frame["mean_simulator_qber"] * 100,
        marker="s",
        linestyle=":",
        label="Mean simulator-only QBER",
    )
    ax.axhline(11, linestyle="--", label="11% asymptotic reference")
    ax.axhline(25, linestyle=":", label="25% ideal full intercept-resend expectation")
    ax.set(xlabel="Eve interception (%)", ylabel="Sampled QBER (%)", title="QBER vs. Eve interception")
    ax.grid(alpha=0.25)
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)
    st.download_button(
        "Download experiment results (CSV)",
        data=frame.to_csv(index=False).encode("utf-8"),
        file_name="q-cryptonix-eve-sweep.csv",
        mime="text/csv",
    )

st.divider()
st.markdown("### 4. Repeated visual-input comparison")
st.write("Compare independent hybrid-mode trials using operating-system entropy alone against trials that also receive the same uploaded visual digest.")
if visual_digest is None:
    st.info("Upload image frames, capture a camera snapshot, or select a recorded clip above to enable this experiment.")
else:
    visual_repeats = st.slider("Trials per visual-input condition", 2, 20, 5, 1)
    if st.button("Run visual-input comparison"):
        from bb84.experiments import run_visual_input_comparison
        with st.spinner("Running OS-only and visual-assisted hybrid trials..."):
            comparison = run_visual_input_comparison(
                visual_digest=visual_digest,
                n_bits=min(n_bits, 512),
                repeats=visual_repeats,
                eve_probability=eve,
                bit_flip_probability=bit_noise,
                phase_flip_probability=phase_noise,
            )
        st.session_state["visual_comparison"] = comparison

if "visual_comparison" in st.session_state:
    comparison = st.session_state["visual_comparison"]
    summary = comparison.groupby("condition").agg(
        trials=("trial", "count"),
        mean_sample_qber=("sample_qber", "mean"),
        sd_sample_qber=("sample_qber", "std"),
        mean_sifted_bits=("sifted_bits", "mean"),
        mean_candidate_key_bits=("candidate_key_bits", "mean"),
    ).reset_index()
    st.dataframe(summary, use_container_width=True, hide_index=True)
    fig, ax = plt.subplots()
    for condition, group in comparison.groupby("condition"):
        ax.plot(group["trial"], group["sample_qber"] * 100, marker="o", label=condition)
    ax.set(xlabel="Trial", ylabel="Sample QBER (%)", title="Repeated BB84 runs by randomness-input condition")
    ax.grid(alpha=0.25)
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)
    st.dataframe(comparison, use_container_width=True, hide_index=True)
    st.download_button("Download visual-input comparison (CSV)", data=comparison.to_csv(index=False).encode("utf-8"), file_name="q-cryptonix-visual-input-comparison.csv", mime="text/csv")
    st.caption("Each run obtains fresh OS entropy. This is an exploratory comparison of simulator outputs, not a controlled test of entropy contribution, a min-entropy estimate, or evidence of improved cryptographic security.")

st.divider()
st.markdown("""
### 5. How to interpret this research lab
1. Alice prepares random bits in the Z or X basis.
2. Eve may intercept a signal, measure in a random basis and resend a new state.
3. Bob measures in a randomly selected basis.
4. Alice and Bob retain only matching-basis positions (basis sifting).
5. A random sample is disclosed to estimate QBER; sample bits are excluded from the candidate key.

**Randomness research note:** Research mode uses a seeded NumPy generator for reproducibility. Experimental hybrid mode uses an HMAC-SHA-256 counter stream keyed from operating-system entropy and optionally mixes a digest of visual frames. The visual input is supplemental and receives no assumed entropy credit. This custom generator is not independently validated or certified as a DRBG; use a vetted cryptographic library and reviewed entropy design for real security applications.

**QBER measurement note:** Sample QBER and its 95% Wilson interval are the protocol-facing estimate. The simulator-only full sifted QBER is an internal diagnostic made possible because the simulator knows both parties' bits; a real QKD system cannot obtain it without revealing the key material.

**Security note:** 11% is an asymptotic reference under specific assumptions, not a universal security guarantee. A low sampled QBER does not prove the absence of an attacker. This project does not implement authenticated classical communication, finite-key proofs, error correction, privacy amplification or physical quantum hardware.
""")
