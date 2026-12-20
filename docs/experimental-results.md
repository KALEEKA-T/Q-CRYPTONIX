# Q-CRYPTONIX — Experimental Results

**Experiment date:** 20 December 2026  
**Simulator:** Q-CRYPTONIX Streamlit application  
**Protocol:** BB84 with Qiskit Aer  
**Signals per run:** 512

> These are simulator observations transcribed from the app screenshots. They are not raw quantum-hardware measurements, a finite-key security proof, or evidence of a deployed quantum communication link. The screenshots are the source record. Download and retain each run's JSON export for full raw evidence.

## Summary

| Experiment | Eve | Bit flip | Phase flip | Visual input mixed | Mode | Sifted bits | Sample size | Sample QBER | 95% Wilson interval | Full simulator-only QBER | Candidate bits |
|---|---:|---:|---:|---|---|---:|---:|---:|---:|---:|---:|
| 1. Ideal baseline | 0% | 0% | 0% | No | Seeded research | 255 | 51 | 0.00% | 0.00%–7.00% | 0.00% | 204 |
| 2. Combined channel noise | 0% | 10% | 10% | No | Seeded research | 255 | 51 | 2.02%–15.92% | 5.88% | 8.24% | 204 |
| 3. Full intercept-resend | 100% | 0% | 0% | No | Seeded research | 255 | 51 | 18.71%–43.00% | 29.41% | 27.06% | 204 |
| 4. Lava-lamp visual input | 0% | 0% | 0% | Yes | OS-seeded hybrid RNG | 243 | approx. 49 | 0.00% | Not visible in screenshot | Not visible in screenshot | 194 |
| 5. No-visual hybrid control | 0% | 0% | 0% | No | OS-seeded hybrid RNG | 255 | 51 | 0.00% | 0.00% | 0.00% | 204 |

**Seeded research experiments 1–3:** seed = 2026. The app explicitly ignores visual input in reproducible research mode.

**Hybrid experiments 4–5:** the sidebar seed field displayed 2026, but the selected mode was OS-seeded hybrid RNG. Do not treat these as deterministic seeded repetitions. The visual-input run processed 120 frames (13,363,200 normalized pixel bytes) and reported empirical byte entropy of 2.6855 bits/byte, unique-byte fraction 1.0, and duplicate-frame fraction 0. The app warned that this is diagnostic only, not a validated min-entropy estimate.

## Experiment 1 — Ideal baseline

**Configuration:** 512 signals; Eve = 0%; bit-flip = 0%; phase-flip = 0%; seeded research mode; seed = 2026.

**Observed:** 255 sifted bits, 51 disclosed sample bits, sample QBER = 0.00%, simulator-only full sifted QBER = 0.00%, and 204 candidate bits.

**Interpretation:** With ideal simulated channel conditions and no intercept-resend attacker, Alice's and Bob's sifted bits matched in this run. Zero errors in a 51-bit sample does not prove zero underlying error probability.

## Experiment 2 — Combined channel noise

**Configuration:** 512 signals; Eve = 0%; bit-flip = 10%; phase-flip = 10%; seeded research mode; seed = 2026.

**Observed:** 255 sifted bits, 51 disclosed sample bits, sample QBER = 5.88%, 95% Wilson interval = 2.02%–15.92%, simulator-only full sifted QBER = 8.24%, and 204 candidate bits.

**Interpretation:** The simulated channel produced errors even though Eve interception was disabled. The confidence interval crosses the 11% asymptotic reference, so this finite sample is inconclusive relative to that reference. QBER alone cannot distinguish ordinary channel noise from an attack.

## Experiment 3 — Full intercept-resend attack

**Configuration:** 512 signals; Eve = 100%; bit-flip = 0%; phase-flip = 0%; seeded research mode; seed = 2026.

**Observed:** 255 sifted bits, 51 disclosed sample bits, sample QBER = 29.41%, 95% Wilson interval = 18.71%–43.00%, simulator-only full sifted QBER = 27.06%, and 204 candidate bits.

**Interpretation:** The measured QBER is elevated and consistent with the disturbance expected from random-basis intercept-resend. The ideal asymptotic expectation is approximately 25%; finite sampling causes variation. The app flagged **ELEVATED SAMPLE QBER — ABORT / INVESTIGATE**.

## Experiment 4 — Lava-lamp visual input

**Configuration:** 512 signals; Eve = 0%; bit-flip = 0%; phase-flip = 0%; OS-seeded hybrid RNG mode; Wikimedia lava-lamp clip 01 selected.

**Visual processing:** 120 frames; 13,363,200 normalized pixel bytes; empirical byte entropy = 2.6855 bits/byte; unique-byte fraction = 1.0; duplicate-frame fraction = 0. The app explicitly warned that these are diagnostic statistics only, not a validated min-entropy estimate.

**Observed BB84 output:** 243 sifted bits, sample QBER = 0.0%, and 194 candidate bits. The screenshot confirms that visual input was mixed. The screenshot does not show the full simulator-only QBER or confidence interval, so those values are intentionally not reported here.

**Interpretation:** This run confirms that the visual-processing pipeline supplied supplemental input to the hybrid RNG path and that the BB84 simulation completed. It does not demonstrate that the video increased cryptographic entropy or improved key security.

## Experiment 5 — No-visual hybrid control

**Configuration:** 512 signals; Eve = 0%; bit-flip = 0%; phase-flip = 0%; OS-seeded hybrid RNG mode; bundled clip set to “Do not use a bundled clip.”

**Observed:** No visual source loaded; 255 sifted bits; sample size = 51; sample QBER = 0.00%; 95% Wilson interval = 0.00%–7.00%; simulator-only full sifted QBER = 0.00%; and 204 candidate bits.

**Interpretation:** The app completed the hybrid-mode run without visual input. This is the corresponding no-visual control observation. One run per condition is not enough to conclude that visual input changes QBER or improves randomness.

## Cross-experiment observations

1. The ideal baseline produced no observed errors.
2. Enabling both bit-flip and phase-flip noise increased the observed error rate without enabling Eve.
3. Full intercept-resend produced a substantially higher sample QBER than the ideal baseline or noise-only run.
4. Both hybrid-mode runs completed, with and without visual input. Their observed sample QBER was 0% in these individual trials.
5. The visual-input run had 243 sifted bits and 194 candidate bits; the no-visual control had 255 sifted bits and 204 candidate bits. Sifted counts naturally vary because basis choices are random.
6. The two hybrid screenshots are single exploratory observations. Because the mode is OS-seeded, the seed field alone does not make them paired deterministic trials. Repeat each condition many times and compare distributions before making claims.
7. The 11% Shor–Preskill value is an asymptotic reference under specific assumptions, not a universal cutoff. These small samples do not establish finite-key security.
8. The simulator-only full QBER is an internal diagnostic that real Alice and Bob would not know without revealing all sifted bits.

## Recommended next experiment

Run at least 30 repetitions in each hybrid condition (visual input enabled vs. no visual input), keeping signal count and channel/Eve parameters fixed. Record sample QBER, sifted count, candidate-key length, and the visual-feature summary for every run. Compare means, standard deviations, and confidence intervals. Do not claim that video improves cryptographic randomness unless a defensible entropy-estimation method and suitable independent validation support that conclusion.

## Important limitations

- These are software-simulation results, not measurements from quantum hardware or a physical QKD channel.
- Recorded lava-lamp footage is replayable visual data, not fresh entropy and not a certified cryptographic randomness source.
- Empirical byte entropy is a descriptive statistic; it is not a validated min-entropy estimate or an entropy-source certification.
- A candidate key is not a final secure key. This project does not implement authenticated classical communication, information reconciliation/error correction, privacy amplification, or finite-key composable security analysis.
- A QBER below 11% does not prove security or absence of an attacker. A QBER above a reference threshold is a reason to abort/investigate under the stated model, not a universal security verdict.

## Reproducibility and raw evidence

The supplied screenshots are the current evidence record. Download the app's JSON result for each run and preserve it with its screenshot and the corresponding app/code commit. The hybrid-mode seed field displayed 2026, but OS-seeded hybrid mode should not be described as deterministic merely because that field is populated.

## Visual benchmark dataset

The repository contains three attributed Wikimedia Commons lava-lamp video clips under `datasets/lava_lamp/raw/`, with source information and SHA-256 checksums in `datasets/lava_lamp/README.md` and `datasets/lava_lamp/checksums.sha256`. The dataset is intended for replayable visual-feature and pipeline testing, not as a stand-alone cryptographic entropy source.
