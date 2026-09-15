% Native compute on the icosian machine — string-math, golden float, and a native prime finder
% Explainer + full benchmark (timing · utilization · power · compute-per-$ / per-joule) — HEAD 0cd3e1f
% 152218Z SEP 26

# 1. What changed

We stopped bolting conventional logic onto the carrier and rebuilt the compute **from the framework's own
math** — String Mathematics on the golden ring ℤ[φ]. Three results, each verified against an independent
oracle, each committed and reproducible:

1. **A structural ISA** — add, subtract, compare, loop computed by *perturb → tick-shift → recall* on the
   carrier (the tick permutation is the shift, no gates), exact vs the ℤ[φ] oracle. Add + subtract +
   compare/loop = a complete instruction set → all math.
2. **Golden float** — real-number ("floating-point") arithmetic as `x = m·φ^s` (golden mantissa in ℤ[φ] ×
   shell exponent). Exact where IEEE-754 rounds: 0.1+0.2 = 3/10, (1/φ)+1 = φ, √5·√5 = 5, φ⁵⁰·φ⁻⁵⁰ = 1.
   FP isn't "a build away" — it's built.
3. **A native prime finder** — instead of a trial-division counter bank, read primality off the carrier's own
   **Fibonacci/Lucas dynamics** (φⁿ = Fₙφ + Fₙ₋₁), computed by golden fast-doubling. Baillie–PSW (strong Lucas
   + base-2) is exact in range (0 FN / 0 FP to 10⁶; no counterexample < 2⁶⁴).

# 2. The native finder — measured, and its honest tradeoff

The conventional deepwheel finder is a **residue-counter bank** (1,320 mod-p counters) — 24,545 LUT, ~75% of
the combined build, and it is *not* framework-native (7,11,13,… have no order in 2I). The native rebuild is a
**golden fast-doubling `Fₙ mod m` core** (`fib_doubling_core.sv`), validated bit-exact (F(1)…F(100000) mod
1e9+7):

| finder | LUT | DSP | native? | throughput | scaling |
|--------|-----|-----|---------|------------|---------|
| deepwheel counter bank (@10⁶) | 24,545 | 0 | no | line-rate (30/tick) | **grows as π(√N)** — 86k @10⁷, > chip @10⁸ |
| **native Lucas fib core** | **922 (0.79%)** | **0** | **yes (φ-recurrence)** | ~2,080 cyc/candidate → 1.2×10⁴/s @25 MHz, 1.2×10⁵/s @241 MHz | **FIXED 922 LUT for any n ≤ 2³²** |

**Honest correction to an earlier claim:** the native finder does *not* line-rate-match the wheel with one
unit — a fast-doubling step is ~3 modmuls (~96 clocks), not one tick. The lag-stores let many candidates share
one ALU cheaply (no idle), but ALU throughput is the limit. So there **is** an area/throughput tradeoff:
the counter bank is big + parallel + line-rate but **grows with √N**; the native core is **tiny, fixed-area,
native, 0 DSP, exact** but per-candidate slower. Its real win is **constant area at unbounded n** — where the
counter bank blows past the chip, the 922-LUT core does not move.

# 3. Full benchmark — timing · utilization · power · compute

**Timing** (software-model harness, ~21–32 s wall for the full suite; the *machine* cost is the tick figure):

| | with Miller–Rabin | **fully native (no MR)** |
|---|---|---|
| machine-equiv ticks | 5.73×10⁸ | **3.89×10⁷** |
| suite on the machine @25 MHz | 22.9 s | **1.56 s** |
| suite on the machine @337 MHz | 1.70 s | **0.12 s** |

**Utilization** (OOC, xck26):

| block | LUT | FF | DSP | BRAM/URAM |
|-------|-----|----|----|-----------|
| native Lucas fib core | 922 (0.79%) | 318 | 0 | 0 |
| combined machine (`fullmath`) | 32,789 (28.0%) | 24,610 (10.5%) | 20 (1.6%) | 0 / 0 |
| golden-float / structural ISA | (runs on the golden ALU / reg-CPU, ~hundreds LUT) | | 0 | 0 |

All state in flip-flops — **0 BRAM, 0 URAM** anywhere. The 20 DSP are `golden_mul`, removable via the φ²-fold.

**Power (MEASURED, INA260 @ 3.524 W) and compute-per-unit:**

| metric | @25 MHz (run) | @337 MHz (core) |
|--------|---------------|-----------------|
| sieve throughput | 7.5×10⁸ int/s | 1.0×10¹⁰ int/s |
| **compute / joule** | **2.1×10⁸ int/J** | ~2.9×10⁹ int/J* |
| **compute / $** (electricity, $0.15/kWh) | **5.1×10¹⁵ int/$** | — |
| golden-float FP ops | exact (0 error vs oracle) | 1–2 ticks/op |

\* @337 MHz reuses the 25 MHz measured power, so it overstates efficiency. The one hard anchor is
**2.1×10⁸ integers/joule at a measured 3.524 W**.

# 4. Honest ledger

- **Measured:** 3.524 W (INA260); fib core 922 LUT / 241 MHz / 0 DSP; combined build 28% LUT / 0 BRAM / 0 URAM;
  golden-float and structural ops exact vs ℤ[φ]; π(N) exact to 10⁸; BPSW finder 0 FN/0 FP to 10⁶.
- **Model (not machine):** the ~21–32 s suite wall time (Python oracle harness); the machine cost is the ~1.6 s
  (@25 MHz, no-MR) tick figure.
- **Corrected:** the earlier "native finder balances the wheel with 120 lanes" — retracted; it conflated a
  fast-doubling step with a clock tick. The native win is fixed-area/unbounded-n, not line-rate parity.
- **Projection (napkin):** anything past one die (rack/room scaling) — labelled elsewhere as guesses.

Everything is public at KromeMint/icosian-lattice-computer, PII-scrubbed, reproducible from the listed scripts.
