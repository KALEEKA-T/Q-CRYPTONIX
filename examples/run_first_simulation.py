"""Run a reproducible first Q-Cryptonix BB84 experiment."""
from bb84 import simulate_bb84


def main() -> None:
    result = simulate_bb84(
        n_bits=512,
        eve_probability=1.0,
        bit_flip_probability=0.0,
        phase_flip_probability=0.0,
        seed=2026,
    )
    print("Q-CRYPTONIX | BB84 demonstration")
    print(f"Signals sent:       {result.transmissions}")
    print(f"Sifted bits:        {result.sifted_count}")
    print(f"QBER sample size:   {result.qber_sample_size}")
    print(f"Detected errors:    {result.detected_errors}")
    print(f"Sample QBER:        {result.qber:.2%}")
    print(f"Candidate key bits: {result.final_key_length}")
    print(f"Security indicator: {result.security_status}")
    print("\nEducational simulation only — not a real QKD security certification.")


if __name__ == "__main__":
    main()
