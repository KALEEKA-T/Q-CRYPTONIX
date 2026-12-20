# Lava Lamp Visual Motion Benchmark Dataset

This folder defines a reproducible, non-Kaggle source collection for evaluating Q-CRYPTONIX's visual-feature extraction pipeline.

## Source

The benchmark uses real recorded lava-lamp footage hosted by Wikimedia Commons, authored by Frank Vincentz (uploaded 11 October 2012). The source files are published under **Creative Commons Attribution-ShareAlike 3.0 (CC BY-SA 3.0)** and GNU Free Documentation License 1.2+ as listed on each file page. Reuse requires attribution and ShareAlike compliance. See each source page before redistribution.

Selected clips:

| File | Duration | Resolution | Source page | Original size |
|---|---:|---:|---|---:|
| Lava lamp 01 | 55 s | 1270×720 | https://commons.wikimedia.org/wiki/File:Lava_lamp_(oT)_01_ies.ogv | 2.81 MB |
| Lava lamp 02 | 1 min 42 s | 1270×720 | https://commons.wikimedia.org/wiki/File:Lava_lamp_(oT)_02_ies.ogv | 5.18 MB |
| Lava lamp 05 | 3 min 48 s | 1270×720 | https://commons.wikimedia.org/wiki/File:Lava_lamp_(oT)_05_ies.ogv | 9.83 MB |

The files are original recorded footage (not synthetic animation). The collection is a small benchmark subset, not a formally curated scientific entropy dataset and not a source of certified cryptographic randomness.

## Download

From the repository root, run:

```bash
python datasets/lava_lamp/download_dataset.py
```

The script downloads the three Commons originals into `datasets/lava_lamp/raw/`, records SHA-256 checksums in `checksums.sha256`, and writes source attribution alongside the files. Internet access is required.

Then upload one downloaded `.ogv` clip in the Q-CRYPTONIX **Visual entropy laboratory**.

## Correct research interpretation

- These clips are suitable for repeatable algorithm development, benchmarking, feature extraction, and replay/determinism tests.
- A recorded file is deterministic and replayable. It **must not** be described as fresh live entropy or used alone as a cryptographic random-number generator.
- For a stronger experiment, compare recorded clips with live camera capture from a physical lava lamp, then mix any assessed visual contribution with operating-system CSPRNG output.
- Report min-entropy estimates, sample sizes, temporal autocorrelation, repeated-frame detection, and the exact conditioning/mixing method. Shannon entropy alone does not establish cryptographic unpredictability.

## Attribution

Video author: **Frank Vincentz**.  
Source: Wikimedia Commons, individual file pages linked above.  
License: **CC BY-SA 3.0** (and GFDL 1.2+ as stated on the Commons pages).  
Changes: the download script only retrieves the original video files; it does not modify them.

License text: https://creativecommons.org/licenses/by-sa/3.0/
