import pytest

from bb84.advanced_labs import (
    diagnose_seeded_bits,
    parity_reconciliation_demo,
    plan_trusted_relay_path,
    simulate_chsh,
)


def test_chsh_qiskit_run_approaches_ideal_singlet_expectation():
    result = simulate_chsh(shots_per_setting=3000, seed=77)
    assert abs(result["expected_s"]) == pytest.approx(2 * 2**0.5)
    assert 2.5 < result["absolute_observed_s"] < 3.1
    assert len(result["settings"]) == 4


def test_parity_demo_reports_leakage_and_block_outcomes():
    result = parity_reconciliation_demo(n_bits=64, error_probability=0.1, block_size=8, seed=8)
    assert result["parity_bits_revealed"] == 8
    assert result["detected_blocks"] + result["undetected_error_blocks"] <= 8
    assert len(result["blocks"]) == 8


def test_seeded_random_diagnostics_repeat_and_count_pairs():
    first = diagnose_seeded_bits(n_bits=256, seed=12)
    second = diagnose_seeded_bits(n_bits=256, seed=12)
    assert first == second
    assert sum(first["adjacent_pairs"].values()) == 255
    assert first["zeros"] + first["ones"] == 256


def test_network_path_counts_trusted_intermediate_nodes():
    path = plan_trusted_relay_path(3, "trusted relays")
    assert path["segments"] == 4
    assert path["trusted_intermediate_nodes"] == 3
    research = plan_trusted_relay_path(3, "research endpoints only")
    assert research["trusted_intermediate_nodes"] == 0


@pytest.mark.parametrize("call", [
    lambda: simulate_chsh(shots_per_setting=99),
    lambda: parity_reconciliation_demo(block_size=1),
    lambda: diagnose_seeded_bits(n_bits=8),
    lambda: plan_trusted_relay_path(relay_count=9),
])
def test_advanced_lab_inputs_reject_invalid_values(call):
    with pytest.raises(ValueError):
        call()

