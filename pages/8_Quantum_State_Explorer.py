"""Prepare a single qubit and compare simulated X/Z measurement outcomes."""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from bb84.dashboard import apply_branding, page_header

apply_branding("Quantum state explorer")
page_header(
    "08 / SINGLE-QUBIT LAB",
    "Quantum state explorer",
    "Prepare a qubit from Bloch-sphere angles, choose an X or Z measurement, and compare the Qiskit Aer result with its Born-rule probability.",
)

with st.sidebar:
    st.markdown("### State and measurement")
    theta = st.slider("Polar angle θ (radians)", 0.0, math.pi, math.pi / 2, 0.01)
    phi = st.slider("Azimuth angle φ (radians)", 0.0, 2 * math.pi, 0.0, 0.01)
    basis = st.radio("Measurement basis", ["Z basis", "X basis"])
    shots = st.select_slider("Measurement shots", [128, 256, 512, 1024, 2048, 4096], value=1024)
    seed = st.number_input("Simulator seed", 0, 999999, 2026)
    run = st.button("▶ Prepare and measure", type="primary", width="stretch")

if run:
    circuit = QuantumCircuit(1, 1)
    circuit.u(theta, phi, 0.0, 0)
    if basis == "X basis":
        circuit.h(0)
    circuit.measure(0, 0)
    counts = AerSimulator().run(circuit, shots=int(shots), seed_simulator=int(seed)).result().get_counts()
    st.session_state["state_explorer_result"] = {
        "counts": {str(key): int(value) for key, value in counts.items()},
        "shots": int(shots), "theta": float(theta), "phi": float(phi),
        "basis": basis, "seed": int(seed),
    }

result = st.session_state.get("state_explorer_result")
if result is None:
    st.info("Adjust the angles and measurement basis, then run the circuit.")
else:
    theta_result, phi_result = result["theta"], result["phi"]
    x_component = math.sin(theta_result) * math.cos(phi_result)
    y_component = math.sin(theta_result) * math.sin(phi_result)
    z_component = math.cos(theta_result)
    p_one = (1.0 - (z_component if result["basis"] == "Z basis" else x_component)) / 2.0
    one_count = result["counts"].get("1", 0)
    observed = one_count / result["shots"]
    a, b, c = st.columns(3)
    a.metric("Born-rule P(1)", f"{p_one:.3f}")
    b.metric("Observed P(1)", f"{observed:.3f}")
    c.metric("Shots", result["shots"])

    left, right = st.columns([1, 1])
    with left:
        fig = plt.figure(figsize=(5.2, 4.6))
        ax = fig.add_subplot(111, projection="3d")
        u = np.linspace(0, 2 * np.pi, 60)
        v = np.linspace(0, np.pi, 35)
        ax.plot_surface(np.outer(np.cos(u), np.sin(v)),
                        np.outer(np.sin(u), np.sin(v)),
                        np.outer(np.ones_like(u), np.cos(v)),
                        color="#9b72cf", alpha=.13, linewidth=0)
        ax.quiver(0, 0, 0, x_component, y_component, z_component,
                  color="#c7ff3d", linewidth=2, arrow_length_ratio=.12)
        ax.set(xlim=(-1, 1), ylim=(-1, 1), zlim=(-1, 1),
               title="Prepared state on the Bloch sphere")
        ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
        fig.tight_layout()
        st.pyplot(fig, width="stretch")
        plt.close(fig)
    with right:
        st.markdown("### Measurement counts")
        count_fig, count_ax = plt.subplots(figsize=(5, 3.3))
        count_ax.bar(["0", "1"], [result["counts"].get("0", 0), one_count],
                     color=["#a855f7", "#c7ff3d"])
        count_ax.set(xlabel="Measurement result", ylabel="Count", title="Observed shots")
        count_ax.grid(axis="y", alpha=.2)
        count_fig.tight_layout()
        st.pyplot(count_fig, width="stretch")
        plt.close(count_fig)
        st.markdown(
            f"State angles: θ = **{theta_result:.3f}** rad, φ = **{phi_result:.3f}** rad. "
            f"Measurement basis: **{result['basis']}**."
        )
        st.caption("The observed frequency varies with finite shot count; the Born-rule value is the ideal probability.")

st.info("This workspace demonstrates single-qubit state preparation and measurement only. It is not a QKD exchange or a security test.")

