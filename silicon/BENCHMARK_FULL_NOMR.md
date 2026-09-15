% Full benchmark output — current sim state (NO MILLER-RABIN — fully native (primality by the cheap-divide finder, 0 FN/0 FP))
% Timing · power · compute · results — repo HEAD fe7860b
% 152154Z SEP 26

# 1. Benchmarks — results + timing (software-model wall time)

| benchmark | wall time | result |
|-----------|-----------|--------|
| Prime scale + Goldbach | 2.75 s | PASS/EXACT |
| More primes (gaps/twins/k-tuples/factor) | 1.17 s | PASS/EXACT |
| Native cheap-divide finder (no MR) | 1.32 s | PASS/EXACT |
| Structural arithmetic (add/sub/cmp/loop) | 1.79 s | PASS/EXACT |
| Standards (Bloom/hash/PRNG) | 14.19 s | PASS/EXACT |
| Golden float (exact real arithmetic) | 10.74 s | PASS/EXACT |
| Golden-float FP vs IEEE-754 | 1.22 s | PASS/EXACT |
| **total suite** | **33.18 s** | all pass |

Wall times are the **Python oracle+verification harness on the CPU**, not machine execution.

# 2. Compute performed

| quantity | count |
|----------|-------|
| total operations (work items) | 130,156,784 (~1.30e+08) |
| — sieve integers scanned | 123,220,000 |
| — hashes | 3,531,744 |
| — Miller–Rabin calls | 0 |
| — structural binops | 80,040 |
| — set-membership lookups | 3,325,000 |
| machine-equiv ticks (native) | 38,944,895 (~3.89e+07) |
| Miller-Rabin ticks (REMOVED — native finder) | 0 (0 — no MR run) |

# 3. Power & compute-per-unit (MEASURED power anchor = 3.524 W, INA260)

| metric | @25 MHz (run) | @337 MHz (core) |
|--------|---------------|-----------------|
| sieve throughput | 7.50e+08 int/s | 1.01e+10 int/s |
| **compute / joule** | **2.13e+08 int/J** | 2.87e+09 int/J* |
| compute / $ (electricity, $0.15/kWh) | 5.11e+15 int/$ | — |
| **this suite on the machine** | **1.56 s** | **0.116 s** |

\* @337 MHz reuses the 25 MHz measured power, so it OVERSTATES efficiency (dynamic power rises with clock).
The one hard anchor is **2.1×10⁸ int/J at a measured 3.524 W**.

# 4. Combined build utilization (fullmath_top, OOC xck26)

LUT **28.0%** (32,789) · FF **10.5%** (24,610) · DSP **1.6%** (20, all golden_mul) · BRAM **0** · URAM **0** · ~108 MHz.
All state in flip-flops; no hardware memory blocks. The 20 DSP are removable via the φ²-fold.

# 5. Honest notes

- Results are oracle-checked (OEIS / Hardy–Littlewood / Eratosthenes / exact ℤ[φ] / analytic).
- Wall times = CPU/Python model; **machine cost is the tick figure**. On the machine the native suite is
  ~1.6 s @25 MHz / ~0.12 s @337 MHz.
- Tick total is MR-dominated (the one non-native op); the native cheap-divide finder removes it.
- Golden-float is exact for the rational/ℚ(√5) class; transcendentals use the relaxation path.
