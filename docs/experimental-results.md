# Q-CRYPTONIX — Initial Experimental Results

**Experiment date:** 20 December 2026  
**Simulator:** Q-CRYPTONIX Streamlit application  
**Protocol:** BB84 with Qiskit Aer  
**Signals per run:** 512  
**Research mode:** Reproducible research (seeded), seed = 2026  
**Visual input:** Not mixed into these three runs. The app explicitly reported that visual input is ignored in reproducible research mode.

> These are initial simulator observations transcribed from the experiment-result screenshots. They are not raw hardware measurements, a finite-key security proof, or evidence of a deployed quantum communication link. The screenshots are the source record; download the app's JSON export for each run if machine-readable raw outputs are required.

## Summary

| Experiment | Eve interception | Bit-flip probability | Phase-flip probability | Sifted bits | Sample size | Sample QBER | 95% Wilson interval | Simulator-only full QBER | Candidate bits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1. Ideal baseline | 0% | 0% | 0% | 255 | 51 | 0.00% | 0.00%–7.00% | 0.00% | 204 |
| 2. Combined channel noise | 0% | 10% | 10% | 255 | 51 | 5.88% | 2.02%–15.92% | 8.24% | 204 |
| 3. Full intercept-resend | 100% | 0% | 0% | 255 | 51 | 29.41% | 18.71%–43.00% | 27.06% | 204 |

## Experiment 1 — Ideal baseline

**Configuration:** 512 transmitted signals; Eve = 0%; bit-flip = 0%; phase-flip = 0%; seeded research mode; seed = 2026.

**Observed:** 255 sifted bits, 51 disclosed sample bits, sample QBER = 0.00%, simulator-only full sifted QBER = 0.00%, and 204 candidate bits.

**Interpretation:** With ideal simulated channel conditions and no intercept-resend attacker, Alice's and Bob's sifted bits matched in this run. The sample confidence interval is not zero-width; 0 errors in 51 disclosed bits does not prove zero underlying error probability.

## Experiment 2 — Combined channel noise

**Configuration:** 512 transmitted signals; Eve = 0%; bit-flip = 10%; phase-flip = 10%; seeded research mode; seed = 2026.

**Observed:** 255 sifted bits, 51 disclosed sample bits, sample QBER = 5.88%, 95% Wilson interval = 2.02%–15.92%, simulator-only full sifted QBER = 8.24%, and 204 candidate bits.

**Interpretation:** The simulated channel produced errors even though Eve interception was disabled. The confidence interval crosses the 11% asymptotic reference, so this finite sample is inconclusive relative to that reference. QBER alone cannot distinguish ordinary channel noise from an attack.

## Experiment 3 — Full intercept-resend attack

**Configuration:** 512 transmitted signals; Eve = 100%; bit-flip = 0%; phase-flip = 0%; seeded research mode; seed = 2026.

**Observed:** 255 sifted bits, 51 disclosed sample bits, sample QBER = 29.41%, 95% Wilson interval = 18.71%–43.00%, simulator-only full sifted QBER = 27.06%, and 204 candidate bits.

**Interpretation:** The measured QBER is elevated and consistent with the expected disturbance from random-basis intercept-resend. The ideal asymptotic expectation is approximately 25%; finite sample size and the simulator's random choices cause variation. The app correctly flagged the run as **ELEVATED SAMPLE QBER — ABORT / INVESTIGATE**.

## Cross-experiment observations

1. The ideal baseline produced no observed errors.
2. Enabling both bit-flip and phase-flip noise increased the observed error rate without enabling Eve.
3. Full intercept-resend produced a substantially higher sample QBER than either the ideal baseline or the noise-only run.
4. Each run retained 204 candidate bits after disclosing 51 of 255 sifted bits. This is a candidate key only, not a final secure key.
5. The 11% Shor–Preskill value is an asymptotic reference under specific assumptions. It is not a universal cutoff, and these 51-bit samples are too small to support a finite-key security claim.
6. The simulator-only full QBER is an internal diagnostic that real Alice and Bob would not know without revealing all sifted bits.

## Important limitations

- These are software-simulation results, not measurements from quantum hardware or a physical QKD channel.
- The three experiments used seeded research mode. Visual input was explicitly ignored and was **not** mixed into the random-number generation for these runs.
- The selected Wikimedia lava-lamp videos are a replayable visual benchmark for testing the visual processing pipeline. Recorded footage is not fresh entropy and must not be described as a certified cryptographic randomness source.
- A candidate key is not a final secure key. This project does not yet implement authenticated classical communication, information reconciliation/error correction, privacy amplification, or finite-key composable security analysis.
- A QBER below 11% does not prove security or absence of an attacker. A QBER above a reference threshold is a reason to abort/investigate under the stated model, not a universal security verdict.

## Reproducibility and raw evidence

The runs used 512 signals, research seed 2026, and the settings shown in the table. The screenshots supplied during the experiment are the current evidence record. For stronger reproducibility, download the JSON result from the app for each run and preserve it with the corresponding screenshot and app/code commit.

## Visual benchmark dataset

The repository contains three attributed Wikimedia Commons lava-lamp video clips under `datasets/lava_lamp/raw/`, with source information and SHA-256 checksums in `datasets/lava_lamp/README.md` and `datasets/lava_lamp/checksums.sha256`. The dataset is intended for replayable visual-feature and pipeline testing, not as a stand-alone cryptographic entropy source.
