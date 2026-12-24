# Q-Cryptonix technical design

## Objective

Build an educational BB84 QKD simulator using Python, Qiskit 2.x and Qiskit Aer, extended with a visual-input research pipeline. The system demonstrates state preparation, basis sifting, intercept-resend eavesdropping, sample-based QBER estimation, illustrative channel noise, and comparison of reproducible and experimental randomness modes.

## System architecture

1. **Visual acquisition:** Streamlit camera snapshot, uploaded still-image frames, or recorded video.
2. **Frame normalization:** Convert frames to RGB, resize to a bounded resolution, and extract pixel bytes.
3. **Visual digest:** SHA-256 over normalized frame data and inter-frame differences.
4. **Diagnostics:** Frame count, duplicate-frame fraction, empirical byte-frequency entropy and unique-byte fraction.
5. **Randomness interface:**
   - Research mode: seeded NumPy generator for reproducible experiments.
   - Experimental hybrid mode: HMAC-SHA-256 counter stream keyed using fresh operating-system entropy, with optional visual digest as supplemental input.
6. **BB84 simulation:** Generate Alice's bits/bases, Eve's interception decisions/bases, Bob's bases, sample positions and Aer simulator seeds.
7. **Analysis:** Basis sifting, sample-based QBER, candidate-key display and repeated Eve sweeps.

### System architecture diagram

```mermaid
flowchart TB
    U[Researcher / Student] --> UI[Streamlit multipage application]
    U --> PREVIEW[GitHub Pages static browser preview]
    UI --> NAV[14 registered pages: Home + 13 workspaces]
    NAV --> CORE[BB84 simulation engine]
    NAV --> LABS[Research and teaching labs]
    NAV --> VIS[Visual entropy acquisition]
    CORE --> QISKIT[Qiskit 2.x + Qiskit Aer]
    CORE --> RNG[Randomness interface]
    LABS --> EXP[NumPy / Pandas / Matplotlib]
    VIS --> FRAME[Image and video frame processing]
    FRAME --> DIGEST[Supplemental SHA-256 visual digest]
    DIGEST --> RNG
    RNG --> OS[Operating-system entropy in hybrid mode]
    CORE --> ANALYSIS[QBER, Wilson interval, candidate-key metrics]
    LABS --> EXPORT[CSV / JSON reports]
    ANALYSIS --> EXPORT
    PREVIEW --> JS[Browser-side educational JavaScript model]
    JS -. "Not the Qiskit engine" .-> PREVIEW
```

The Streamlit application runs the Python/Qiskit implementation. The GitHub Pages preview is a separate browser-side educational model and must not be represented as the full Qiskit application.

## Visual entropy assumptions and limitations

The visual digest is supplemental input, not an entropy guarantee. The OS entropy source is mandatory even when no visual input is supplied. The current diagnostic byte-frequency entropy is a Shannon statistic over observed bytes, not a min-entropy estimate and not an entropy-source certification. Repeated frames, compression, predictable scene motion, lighting, camera pipeline behavior and attacker-selected footage can make the visual source predictable.

Streamlit camera input captures a still snapshot; it is not a continuous video stream. Recorded footage is sampled up to 120 frames with PyAV. This is a prototype acquisition path, not a validated physical entropy appliance.

The custom HMAC counter stream is an experimental educational construction. It has not been independently reviewed, certified, formally analyzed, or validated as a DRBG. It must not be used for production cryptographic keys or protection of real data. A production design should use a vetted cryptographic library, a reviewed DRBG, documented entropy-source assessment and health tests.

## BB84 protocol workflow

1. Alice generates random bit and basis arrays.
2. Alice prepares each signal in Z or X basis: Z maps 0/1 to |0>/|1>; X maps 0/1 to |+>/|->.
3. Eve optionally intercepts a signal, measures in a random basis and resends a replacement state.
4. Bob independently chooses a measurement basis and measures.
5. Alice and Bob compare basis choices publicly and retain matching positions.
6. A random sample of sifted positions is disclosed to estimate QBER. The sample is excluded from the candidate key.

### BB84 workflow diagram

```mermaid
flowchart TD
    A[Alice: generate random bits and Z/X bases] --> B[Prepare BB84 qubit states]
    B --> C{Eve intercepts this signal?}
    C -- Yes --> D[Eve: choose random basis, measure, prepare and resend]
    C -- No --> E[Transmit prepared state]
    D --> F[Bob: choose random measurement basis]
    E --> F
    F --> G[Measure with Qiskit Aer]
    G --> H[Public basis comparison]
    H --> I[Discard mismatched-basis positions]
    I --> J[Randomly disclose configured sample of sifted positions]
    J --> K[Estimate sample QBER and Wilson interval]
    J --> L[Remove disclosed positions from both candidate strings]
    K --> M{Evidence / reference assessment}
    L --> N[Candidate key only]
    M --> O[Investigate or abort when error evidence is elevated]
    N --> P[Further reconciliation and privacy amplification required]
    P --> Q[Not implemented as a complete secure-key protocol]
```

## Quantum circuit mapping

- Z-basis encoding: apply X for bit 1; leave |0> for bit 0.
- X-basis encoding: apply H after Z encoding.
- X-basis measurement: apply H before computational-basis measurement.
- Qiskit Aer executes each prepare/channel/measure circuit.

## Experiments

The dashboard sweeps Eve interception probability from 0% to 100% and supports 3–30 repetitions. Under ideal assumptions, full random-basis intercept-resend produces an expected QBER near 25%; partial interception contributes approximately 25% times the intercepted fraction. Finite sample size causes statistical variation. Bit-flip and phase-flip channel events can be varied independently.

Compare:
- seeded research mode versus experimental hybrid mode;
- OS-only hybrid mode versus hybrid mode with visual digest;
- image frame count and duplicate-frame fraction;
- small versus large QBER samples and repeated Eve sweeps.

The comparison measures simulation behavior and reproducibility. It does not establish that visual footage adds a quantified amount of entropy or improves BB84 security.

## Repeated visual-input comparison

The dashboard can repeat hybrid-mode BB84 runs in two conditions: OS entropy only, and OS entropy plus a fixed digest derived from the selected visual input. Each run creates a fresh OS-entropy-seeded generator. The report records sample QBER, simulator-only QBER, sifted bits and candidate-key length per trial, and exports the raw trial table as CSV. Since the underlying OS entropy differs on every run and the visual digest is supplemental, this is an exploratory comparison of application outputs—not a controlled measurement of entropy contribution, min-entropy, or security improvement.

## Metrics

- Transmissions: signals sent by Alice.
- Sifted count: positions where Alice and Bob chose the same basis.
- Sample QBER: mismatches in the publicly disclosed sample divided by sample size.
- Sample-QBER interval: 95% Wilson score interval for the observed binomial error proportion.
- Simulator-only QBER: mismatches over all sifted bits, exposed only as a simulation oracle/diagnostic; not protocol-visible in a real QKD link.
- Eve sweep interval: normal-approximation 95% confidence interval for the mean sample QBER across repeated seeded trials.
- Candidate key length: sifted bits remaining after removing the disclosed sample.
- Security indicator: flags sample QBER at or above the 11% asymptotic reference for investigation. This is not a proof of security or a universal threshold.
- Visual diagnostics: processed frame count, duplicate-frame fraction, empirical byte-frequency entropy and unique-byte fraction.

## Limitations

This simulator is educational, not a real photon link or production QKD implementation. It does not implement authenticated classical communication, error correction/information reconciliation, privacy amplification, finite-key composable security proofs, detector side-channel analysis, photon-source imperfections, or a calibrated physical noise model. A low QBER cannot prove that Eve is absent, and QBER alone cannot distinguish an attacker from ordinary channel noise. The candidate key displayed by the app is not a final secure key.

## Reproducibility

Set an integer seed in research mode or call simulate_bb84(..., seed=...). Experimental hybrid mode obtains fresh operating-system entropy and is intentionally non-repeatable. The optional visual digest is mixed only in experimental hybrid mode.
