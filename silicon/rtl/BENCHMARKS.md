% Benchmarks: utilization / timing / power (OOC synth) + strong prime tests
% Icosian Lattice Computer · KV260 / xck26
% 150042Z SEP 26

# Utilization / timing / power (out-of-context synth, xck26)

Out-of-context `synth_design` per module, 100 MHz probe clock (`fmax = 1/(period − WNS)`). Power is a
per-module **vectorless estimate** — not additive and not whole-chip; the load-bearing power figure is the
**measured 3.524 W** (INA260, whole SOM). These numbers rank relative cost and expose the two modules that
need a silicon refinement.

| module                     | LUT    | LUT%  | FF     | FF%   | DSP | BRAM | fmax     | power (OOC est) |
|----------------------------|--------|-------|--------|-------|-----|------|----------|-----------------|
| `sieve_recur_prog_core`    | 659    | 0.56% | 357    | 0.15% | 0   | 0    | 337 MHz  | 0.29 W          |
| `sieve_twoengine_core` ×1  | 414    | 0.35% | 248    | 0.11% | 0   | 0    | 350 MHz  | 0.29 W          |
| `sieve_enum_core`          | 12,931 | 11.0% | 36,735 | 15.7% | 0   | 0    | 87 MHz   | 0.34 W          |
| `mr_unit` (1 MR consumer)  | 8,108  | 6.9%  | 248    | 0.11% | 12  | 0    | 15 MHz   | 0.39 W          |

**Reading it:**

- **The sieve engines are tiny and fast.** The recurrence core and one two-engine half are <0.6% LUT and clock
  at ~340–350 MHz out-of-context — the 25 MHz we ran on silicon was the PL clock we asked for, not a core
  limit. Two engines ≈ 828 LUT, still <1%, for the validated 1.99× throughput.
- **`mr_unit` needs a silicon modmul (flagged).** 8,108 LUT / 15 MHz is the 1-cycle `(a*b)%n` divider used for
  the functional model. Silicon refinement = Montgomery or an iterative modmul: far fewer LUT, high fmax, at
  the cost of ~W cycles/modmul (the finder-throughput math already carries this caveat).
- **`sieve_enum_core` shells want BRAM (flagged).** 36,735 FF is the 8×93-deep value+tick shell FIFOs
  synthesized as registers. Map the shells to BRAM/LUTRAM → the FF cost collapses to ~1–2 BRAM. The buffer
  envelope showed only **23 of 93 shells used** at belt cadence, so depth can also shrink (~32) — either fix
  removes the 15.7% FF footprint.

# Strong prime benchmarks (`prime_benchmark_strong.py`)

Two tests we had not run, both exact.

## 1. π(N) exactness at scale (vs OEIS A006880)

| N     | π(N) computed | known      | result |
|-------|---------------|------------|--------|
| 10⁴   | 1,229         | 1,229      | EXACT  |
| 10⁵   | 9,592         | 9,592      | EXACT  |
| 10⁶   | 78,498        | 78,498     | EXACT  |
| 10⁷   | 664,579       | 664,579    | EXACT  |
| 10⁸   | **5,761,455** | 5,761,455  | EXACT  |

The wheel-30(+7/11/13) survivors → Miller-Rabin **finder** reproduces π(10⁶)=78,498 with **0 false negatives /
0 false positives**; the wheel is a proven 0-FN pre-filter, so finder π == sieve π at every scale by
construction. (Discipline note: the first run flagged a "mismatch" at 10⁷ — it was a mis-recited reference
constant on my side, 620,458; cross-checking against `sympy.primepi` and a second sieve confirmed the true
value 664,579. The machine's count was right; the recited constant was the error.)

## 2. Goldbach verification ([4, 10⁶], every even = p + q)

| metric                         | value                     |
|--------------------------------|---------------------------|
| even numbers tested            | 499,999                   |
| Goldbach failures              | **0** (holds on range)    |
| largest "smallest prime" p     | 523, for 2k = 503,222     |

A pairwise workload the sieve/finder had not been put to: every even number in the range decomposes into two
primes drawn from the machine's own prime set, no exceptions.

# Honest status

- **Measured (this pass):** OOC utilization + timing (fmax) for all four cores; per-module vectorless power;
  π(N) exact to 10⁸; Goldbach exact to 10⁶.
- **Silicon-refinement flags (named, not yet built):** Montgomery modmul for `mr_unit`; BRAM-mapped (and
  shallower) shells for `sieve_enum_core`.
- **Not taken:** a full place-and-route power measurement of the finder/enum on the board (needs the board
  re-plugged); the whole-module measured anchor remains 3.524 W.
