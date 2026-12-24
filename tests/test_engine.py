from io import BytesIO

import pytest
from PIL import Image

from bb84 import analyse_image_uploads, simulate_bb84
from bb84.experiments import run_eve_sweep
from bb84.experiments import run_channel_noise_sweep
from bb84.postprocessing import binary_entropy, estimate_key_budget


def test_reproducible_run():
    assert simulate_bb84(n_bits=64, seed=1234) == simulate_bb84(n_bits=64, seed=1234)


def test_no_eve_ideal_channel_has_matching_candidate_keys():
    result = simulate_bb84(n_bits=256, seed=7)
    assert result.sifted_count > 0
    assert result.alice_key == result.bob_key
    assert result.qber == 0.0
    assert result.simulator_qber == 0.0
    assert result.qber_ci_low <= result.qber <= result.qber_ci_high


def test_sample_is_removed_from_candidate_key():
    result = simulate_bb84(n_bits=256, seed=19)
    assert result.qber_sample_size > 0
    assert result.final_key_length == result.sifted_count - result.qber_sample_size


def test_full_intercept_resend_produces_elevated_errors_statistically():
    result = simulate_bb84(n_bits=4096, eve_probability=1.0, seed=42)
    assert 0.12 <= result.simulator_qber <= 0.38


@pytest.mark.parametrize("kwargs", [
    {"n_bits": 1},
    {"n_bits": 2.5},
    {"eve_probability": 1.1},
    {"eve_probability": float("nan")},
    {"bit_flip_probability": -0.1},
    {"phase_flip_probability": 2.0},
    {"sample_fraction": 0.0},
])
def test_invalid_parameters_are_rejected(kwargs):
    with pytest.raises(ValueError):
        simulate_bb84(**kwargs)


def test_eve_sweep_reports_confidence_intervals():
    frame = run_eve_sweep(n_bits=64, repeats=3, probabilities=(0.0, 1.0))
    assert list(frame.columns) == [
        "eve_probability",
        "mean_qber",
        "qber_std",
        "ci95_low",
        "ci95_high",
        "mean_simulator_qber",
        "repeats",
    ]
    assert len(frame) == 2
    assert (frame["ci95_low"] <= frame["mean_qber"]).all()
    assert (frame["ci95_high"] >= frame["mean_qber"]).all()


def test_eve_sweep_requires_repeats_for_variability():
    with pytest.raises(ValueError):
        run_eve_sweep(n_bits=32, repeats=1)
    with pytest.raises(ValueError):
        run_eve_sweep(n_bits=32, repeats=31)


def test_channel_noise_sweep_reports_repeated_confidence_intervals():
    frame = run_channel_noise_sweep(
        n_bits=64, repeats=2, seed=19, varying_noise="phase",
        fixed_probability=0.01, probabilities=(0.0, 0.10),
    )
    assert len(frame) == 2
    assert set(frame["noise_type"]) == {"phase"}
    assert list(frame["noise_probability"]) == [0.0, 0.10]
    assert (frame["ci95_low"] <= frame["mean_qber"]).all()
    assert (frame["ci95_high"] >= frame["mean_qber"]).all()


@pytest.mark.parametrize("kwargs", [
    {"repeats": 1},
    {"varying_noise": "eve"},
    {"fixed_probability": 0.5},
    {"probabilities": ()},
    {"probabilities": (float("nan"),)},
])
def test_channel_noise_sweep_rejects_invalid_parameters(kwargs):
    with pytest.raises(ValueError):
        run_channel_noise_sweep(**({"n_bits": 32, "repeats": 2} | kwargs))


def test_key_distillation_budget_decreases_with_qber():
    clean = estimate_key_budget(512, 0.0, failure_probability=1e-6)
    noisy = estimate_key_budget(512, 0.15, failure_probability=1e-6)
    assert binary_entropy(0.0) == 0.0
    assert binary_entropy(0.5) == 1.0
    assert clean["estimated_output_bits"] > noisy["estimated_output_bits"]
    assert noisy["estimated_output_bits"] >= 0


@pytest.mark.parametrize("kwargs", [
    {"candidate_bits": -1, "qber": 0.0},
    {"candidate_bits": 64, "qber": 0.7},
    {"candidate_bits": 64, "qber": 0.0, "reconciliation_efficiency": 0.5},
    {"candidate_bits": 64, "qber": 0.0, "failure_probability": 0.0},
])
def test_key_distillation_budget_rejects_invalid_parameters(kwargs):
    with pytest.raises(ValueError):
        estimate_key_budget(**kwargs)


def test_secure_mode_uses_os_randomness_without_visual_source():
    result = simulate_bb84(n_bits=64, randomness_mode="hybrid")
    assert result.randomness_mode == "hybrid"
    assert result.visual_entropy_used is False


def test_secure_mode_accepts_supplemental_visual_digest():
    result = simulate_bb84(
        n_bits=64,
        randomness_mode="hybrid",
        visual_entropy_digest=b"sample-visual-entropy-digest",
    )
    assert result.randomness_mode == "hybrid"
    assert result.visual_entropy_used is True


def test_visual_image_ingestion_reports_frames_and_digest():
    payloads = []
    for colour in ("red", "blue"):
        image = Image.new("RGB", (32, 32), colour)
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        payloads.append(buffer.getvalue())

    digest, report = analyse_image_uploads(payloads)
    assert len(digest) == 32
    assert report.frames_processed == 2
    assert report.bytes_processed > 0
    assert 0.0 <= report.duplicate_frame_fraction <= 1.0


def test_visual_entropy_is_rejected_in_research_mode():
    with pytest.raises(ValueError):
        simulate_bb84(
            n_bits=32,
            randomness_mode="research",
            visual_entropy_digest=b"not-allowed-here",
        )


def test_visual_input_comparison_runs_both_conditions():
    from bb84.experiments import run_visual_input_comparison

    frame = run_visual_input_comparison(
        visual_digest=b"test-visual-digest",
        n_bits=64,
        repeats=2,
    )
    assert len(frame) == 4
    assert set(frame["condition"]) == {"OS entropy only", "OS entropy + visual digest"}
    assert frame.groupby("condition").size().to_dict() == {
        "OS entropy + visual digest": 2,
        "OS entropy only": 2,
    }
    assert not frame.loc[frame["condition"] == "OS entropy only", "visual_input_used"].any()
    assert frame.loc[frame["condition"] == "OS entropy + visual digest", "visual_input_used"].all()


@pytest.mark.parametrize("kwargs", [
    {"visual_digest": b"", "repeats": 2},
    {"visual_digest": b"x", "repeats": 1},
    {"visual_digest": b"x", "repeats": 31},
    {"visual_digest": b"x", "n_bits": 1, "repeats": 2},
])
def test_visual_input_comparison_rejects_invalid_parameters(kwargs):
    from bb84.experiments import run_visual_input_comparison

    with pytest.raises(ValueError):
        run_visual_input_comparison(**kwargs)


def test_three_condition_visual_comparison_has_three_conditions_and_fresh_os_entropy():
    from bb84.experiments import run_three_condition_visual_comparison

    frame = run_three_condition_visual_comparison(
        recorded_video_digest=b"recorded-video-digest",
        live_camera_digest=b"live-camera-digest",
        n_bits=64,
        repeats=2,
    )
    assert len(frame) == 6
    assert set(frame["condition"]) == {
        "OS entropy only",
        "Recorded video + OS entropy",
        "Live camera + OS entropy",
    }
    assert frame.groupby("condition").size().to_dict() == {
        "OS entropy only": 2,
        "Recorded video + OS entropy": 2,
        "Live camera + OS entropy": 2,
    }
    assert not frame.loc[frame["condition"] == "OS entropy only", "visual_input_used"].any()
    assert frame.loc[frame["condition"] == "Recorded video + OS entropy", "visual_input_used"].all()
    assert frame.loc[frame["condition"] == "Live camera + OS entropy", "visual_input_used"].all()


def test_three_condition_summary_reports_mean_and_confidence_interval():
    from bb84.experiments import run_three_condition_visual_comparison, summarize_three_condition_comparison

    raw = run_three_condition_visual_comparison(
        recorded_video_digest=b"recorded",
        live_camera_digest=b"camera",
        n_bits=64,
        repeats=3,
    )
    summary = summarize_three_condition_comparison(raw)
    assert len(summary) == 3
    assert (summary["ci95_low"] <= summary["mean_sample_qber"]).all()
    assert (summary["ci95_high"] >= summary["mean_sample_qber"]).all()
    assert (summary["trials"] == 3).all()


def test_three_condition_comparison_requires_both_visual_sources():
    from bb84.experiments import run_three_condition_visual_comparison

    with pytest.raises(ValueError):
        run_three_condition_visual_comparison(b"", b"camera", repeats=2)
    with pytest.raises(ValueError):
        run_three_condition_visual_comparison(b"video", b"", repeats=2)

