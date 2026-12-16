import pytest

from bb84 import simulate_bb84


def test_reproducible_run():
    first = simulate_bb84(n_bits=64, seed=1234)
    second = simulate_bb84(n_bits=64, seed=1234)
    assert first == second


def test_sifted_keys_match_without_eve_or_noise():
    result = simulate_bb84(n_bits=128, seed=7)
    assert result.sifted_count > 0
    assert result.alice_key == result.bob_key
    assert result.qber == 0.0


def test_full_intercept_resend_creates_errors_statistically():
    result = simulate_bb84(n_bits=1200, eve_probability=1.0, seed=42)
    assert 0.12 <= result.qber <= 0.38


@pytest.mark.parametrize(
    "kwargs",
    [
        {"n_bits": 0},
        {"eve_probability": 1.1},
        {"bit_flip_probability": -0.1},
        {"phase_flip_probability": 2.0},
    ],
)
def test_invalid_parameters_are_rejected(kwargs):
    with pytest.raises(ValueError):
        simulate_bb84(**kwargs)
