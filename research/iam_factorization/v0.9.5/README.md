# IAM v0.9.5-envelope — complete recursive width envelope

A separate experimental successor to v0.9.4. Recursively absorb prime
power events through W, producing phi^lcm(1..W). Seed-test at each
public width shell; fold once at the terminal shell unless a seed
closes earlier. See PROOFS.md and PROTOCOL.md for the exact law and
same-input, still-sealed retest protocol.

```sh
python verify_envelope.py
python run.py N --max-width W --max-gaps B --backend gmp
python benchmark.py
```

The --cycles-cap parameter controls shell count. --base-atlas is
accepted for the shared benchmark CLI but does not govern the
envelope; periods through the shell width are included regardless.
The reported period_envelope and extra_index specify the exact
original Fibonacci witness index lcm(1..W)*j, with an exponent hash.
Only post-run audit sees the shared witness manifest. Earlier
checkpoint sources and results are unchanged.
