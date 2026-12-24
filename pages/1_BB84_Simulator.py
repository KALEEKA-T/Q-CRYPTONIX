"""Focused BB84 simulator workspace."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import streamlit as st
from bb84.dashboard import apply_branding, page_header
from bb84.engine import simulate_bb84

apply_branding("BB84 simulator")
page_header(
    "01 / CORE PROTOCOL",
    "BB84 protocol simulator",
    "Configure the quantum channel, run Alice–Bob key exchange and inspect protocol-facing statistics.",
)

PRESETS = {
    "Ideal channel": {"eve": 0.0, "bit_noise": 0.0, "phase_noise": 0.0},
    "50% intercept-resend": {"eve": 0.5, "bit_noise": 0.0, "phase_noise": 0.0},
    "Full intercept-resend": {"eve": 1.0, "bit_noise": 0.0, "phase_noise": 0.0},
    "Noisy channel": {"eve": 0.0, "bit_noise": 0.05, "phase_noise": 0.05},
}


def apply_preset(name: str) -> None:
    """Apply preset values before Streamlit recreates the keyed widgets."""
    values = PRESETS[name]
    st.session_state["bb84_eve"] = values["eve"]
    st.session_state["bb84_bit_noise"] = values["bit_noise"]
    st.session_state["bb84_phase_noise"] = values["phase_noise"]


with st.sidebar:
    st.markdown("### Run configuration")
    n_bits = st.select_slider(
        "Signals transmitted", [128, 256, 512, 1024, 2048],
        value=512, key="bb84_n_bits",
    )
    eve = st.slider(
        "Eve interception probability", 0.0, 1.0, 0.0, 0.05,
        format="%.2f", key="bb84_eve",
    )
    bit_noise = st.slider(
        "Bit-flip probability", 0.0, 0.20, 0.0, 0.01,
        format="%.2f", key="bb84_bit_noise",
    )
    phase_noise = st.slider(
        "Phase-flip probability", 0.0, 0.20, 0.0, 0.01,
        format="%.2f", key="bb84_phase_noise",
    )
    preset = st.selectbox("Quick preset", list(PRESETS), key="bb84_preset")
    st.button(
        "Apply preset",
        on_click=apply_preset,
        args=(preset,),
        use_container_width=True,
    )
    mode_label = st.radio(
        "Randomness source",
        ["Reproducible research", "Experimental hybrid"],
        key="bb84_randomness_mode",
    )
    seed = st.number_input(
        "Research seed", min_value=0, max_value=999999,
        value=2026, key="bb84_seed",
    )
    run = st.button("▶ Run simulation", type="primary", use_container_width=True)
    compare = st.button(
        "Compare scenarios",
        help="Run no-Eve, current-settings, and full-Eve experiments with the current noise settings.",
        use_container_width=True,
    )
    st.caption("The comparison runs three separate experiments at the selected signal count.")

mode = "research" if mode_label == "Reproducible research" else "hybrid"
visual_digest = st.session_state.get("visual_digest") if mode == "hybrid" else None

if run:
    with st.spinner("Executing quantum circuits with Qiskit Aer..."):
        result = simulate_bb84(
            n_bits=int(n_bits),
            eve_probability=eve,
            bit_flip_probability=bit_noise,
            phase_flip_probability=phase_noise,
            seed=int(seed) if mode == "research" else None,
            randomness_mode=mode,
            visual_entropy_digest=visual_digest,
            trace_limit=32,
        )
    st.session_state["bb84_result"] = result.to_dict()

if compare:
    scenarios = [
        ("No Eve baseline", 0.0),
        (f"Current settings ({eve:.0%} Eve)", eve),
        ("Full intercept-resend", 1.0),
    ]
    rows = []
    with st.spinner("Comparing three Qiskit Aer scenarios..."):
        for index, (name, probability) in enumerate(scenarios):
            result = simulate_bb84(
                n_bits=int(n_bits),
                eve_probability=probability,
                bit_flip_probability=bit_noise,
                phase_flip_probability=phase_noise,
                seed=(int(seed) + index * 7919) if mode == "research" else None,
                randomness_mode=mode,
                visual_entropy_digest=visual_digest,
            )
            rows.append({
                "Scenario": name,
                "Eve interception (%)": round(probability * 100, 1),
                "Sample QBER (%)": round(result.qber * 100, 2),
                "95% Wilson interval": (
                    f"{result.qber_ci_low:.2%}–{result.qber_ci_high:.2%}"
                ),
                "Simulator-only QBER (%)": round(result.simulator_qber * 100, 2),
            })
    st.session_state["bb84_comparison"] = rows

result = st.session_state.get("bb84_result")
if result is None:
    st.markdown("### Ready to run")
    st.info(
        "Set the experiment parameters in the left panel, apply a quick preset if useful, "
        "then select **Run simulation**. Use **Compare scenarios** to compare Eve levels."
    )
    st.markdown("#### What this workspace calculates")
    a, b, c = st.columns(3)
    a.markdown("**01 · Basis sifting**\n\nKeep only positions where Alice and Bob chose the same basis.")
    b.markdown("**02 · QBER sampling**\n\nReveal a random sample to estimate the quantum bit error rate.")
    c.markdown("**03 · Candidate key**\n\nExclude disclosed sample bits from the remaining candidate key.")
else:
    st.markdown("### Simulation outcome")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Signals", result["transmissions"])
    c2.metric("Sifted bits", result["sifted_count"])
    c3.metric("Sample QBER", f'{result["qber"]:.2%}')
    c4.metric("Candidate bits", result["final_key_length"])
    if result["qber"] >= 0.11:
        st.error(result["security_status"])
    else:
        st.warning(result["security_status"])
    st.caption(
        f'Randomness mode: {result["randomness_mode"]} · '
        f'Visual digest mixed: {result["visual_entropy_used"]}'
    )
    st.markdown("#### Statistical evidence")
    x, y, z = st.columns(3)
    x.metric("95% Wilson lower bound", f'{result["qber_ci_low"]:.2%}')
    y.metric("95% Wilson upper bound", f'{result["qber_ci_high"]:.2%}')
    z.metric("Disclosed sample", result["qber_sample_size"])
    st.progress(min(1.0, result["qber"]))
    st.caption(
        "The sample is excluded from the candidate key. The 11% value is an asymptotic "
        "reference under specific assumptions, not a universal security guarantee."
    )
    st.metric("Simulator-only full sifted QBER", f'{result["simulator_qber"]:.2%}')
    st.caption(
        "Internal diagnostic only: a real QKD protocol cannot reveal every sifted bit "
        "to calculate this value."
    )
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
                pd.DataFrame(trace).to_csv(index=False),
                "q-cryptonix-signal-trace.csv",
                "text/csv",
            )
    with st.expander("Inspect candidate keys (educational only)"):
        st.code(
            f'Alice: {result["alice_key"] or "(empty)"}\n'
            f'Bob:   {result["bob_key"] or "(empty)"}'
        )
        st.write("Candidate keys match:", result["alice_key"] == result["bob_key"])
    st.download_button(
        "Download run report (JSON)",
        json.dumps(result, indent=2),
        "q-cryptonix-bb84-result.json",
        "application/json",
    )
    if st.button("Clear current result"):
        st.session_state.pop("bb84_result", None)
        st.rerun()

comparison = st.session_state.get("bb84_comparison", [])
if comparison:
    st.markdown("### Scenario comparison")
    frame = pd.DataFrame(comparison)
    st.bar_chart(frame.set_index("Scenario")["Sample QBER (%)"])
    st.dataframe(frame, hide_index=True, use_container_width=True)
    st.download_button(
        "Download scenario comparison (CSV)",
        frame.to_csv(index=False),
        "q-cryptonix-scenario-comparison.csv",
        "text/csv",
    )
    st.caption(
        "Each bar is one experiment; the Wilson intervals show finite-sample uncertainty. "
        "This is a model comparison, not a security proof."
    )
