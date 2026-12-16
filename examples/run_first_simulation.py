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
    print(f"Detected errors:    {result.detected_errors}")
    print(f"Measured QBER:      {result.qber:.2%}")
    print(f"Security indicator: {result.security_status}")
    print("\nThis is a simulator result, not a real QKD security certification.")


if __name__ == "__main__":
    main()
