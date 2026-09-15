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
| `mr_unit` (1 MR, divider)  | 8,108  | 6.9%  | 248    | 0.11% | 12  | 0    | 15 MHz   | 0.39 W          |
| `mr_iter_unit` (divider-free)| 376  | 0.32% | 333    | 0.14% | 0   | 0    | 283 MHz  | —               |

**Reading it:**

- **The sieve engines are tiny and fast.** The recurrence core and one two-engine half are <0.6% LUT and clock
  at ~340–350 MHz out-of-context — the 25 MHz we ran on silicon was the PL clock we asked for, not a core
  limit. Two engines ≈ 828 LUT, still <1%, for the validated 1.99× throughput.
- **`mr_unit` divider replaced — flag CLOSED.** The 1-cycle `(a*b)%n` divider (8,108 LUT / 15 MHz / 12 DSP,
  fails timing) is replaced by `mr_iter_unit`, a **divider-free double-and-add modmul**: **376 LUT (0.32%),
  283 MHz, 0 DSP** — 21.6× smaller, 18.9× faster clock, timing-clean — at 2,783 cyc/candidate (vs 31). Net
  **~4.5× better throughput per LUT** and ~21× more units per unit area. Same verdicts: 25/25 incl 7 Carmichael
  numbers, 0 FN / 0 FP (`tb_mr_iter_unit`).
- **`sieve_enum_core` shells — depth-reduced (flag improved).** The buffer envelope showed only **23 of 93
  shells used** at belt cadence, so depth 93→32 is safe (still lossless). Re-synth at DEPTH=32: **5,390 LUT /
  12,999 FF / 89.8 MHz** vs 12,931 LUT / 36,735 FF at depth 93 — **2.4× LUT, 2.8× FF** reduction. Remaining
  further win: map the shells to BRAM/LUTRAM (they're still registers) to collapse the FF to ~1–2 BRAM.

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

# The framework's native cheap divide — the finder needs no Miller-Rabin

**Honesty boundary (first-principles):** only **mod 2/3/5 is framework-native** — the tick period is
30 = 2·3·5, so those residues are the carrier geometry itself. Counters for **7, 11, 13, …, √N are engineered**
(|2I| = 120 = 2³·3·5 has no 7/11/13; the carrier cannot produce those residues geometrically). They use a
framework-consistent recurrence form but are conventional modular counters — which is why the deepwheel's LUT
cost grows like ordinary logic past mod-5. The machine is *natively* a wheel-30 sieve; the deeper wheel is an
engineered extension, valuable for demonstrations and clean oracles, not a native-math claim.

`n mod p` in this machine is a **recurrence counter** (add `(step mod p)`, wrap by conditional-subtract) —
never a hardware divider. The c7/c11/c13 lanes already do this for 7/11/13. Carry a counter for **every prime
p ≤ √N** and a survivor (coprime to all of them) is **prime by construction** — no primality test at all
(`native_divide_finder.py`, exact 0 FN/0 FP):

| N     | π(N)    | cheap-divide counters = π(√N)−3 |
|-------|---------|---------------------------------|
| 10⁴   | 1,229   | 22                              |
| 10⁵   | 9,592   | 62                              |
| 10⁶   | 78,498  | 165                             |

Each counter is a ⌈log₂p⌉-bit register + adder + comparator; all advance in **parallel**, one wheel-turn
(30 integers) per tick → **full sieve throughput**, no modexp. Counter count grows only as π(√N) (10⁸ → 1,229;
10¹² → ~78,498). This **removes the 2,783-cyc/candidate MR** for bounded N: the finder is just a deeper wheel.
`mr_iter_unit` remains the O(1)-area choice for unbounded / very-large N where π(√N) counters won't fit; for
the machine's windowed regime, the native cheap divide is strictly better (exact + full throughput).

**RTL cut built + verified NATIVE** (`sieve_deepwheel_core.sv`, generated by `gen_deepwheel.py`; NMAX=10⁶,
165 counters): verilator `count=78498 (=π(10⁶)) / chk=0x045507` PASS. OOC synth **24,545 LUT (21%), 14,396 FF,
0 BRAM, 242 MHz, and 0 DSP** — the 0-DSP result *proves* native: Vivado infers a DSP for any multiply/divide,
so zero DSP means the only runtime ops are add / conditional-subtract / compare / XOR (`STEP=30 mod p` and the
seeds `n mod p` are compile-time constants, never computed in fabric). A full prime finder with **no divider,
no multiplier, no modulo** — the cheap divide is literally `c ← (c+step ≥ p) ? c+step−p : c+step`.

**Scaling law (measured, OOC synth across NMAX; verilator-validated π at 10⁴/10⁵/10⁶):**

| range | counter-primes π(√N)−3 | LUT | LUT/counter | fmax | DSP |
|-------|------------------------|-----|-------------|------|-----|
| 10⁴ | 22  | 2,340  | 106 | 301 MHz | 0 |
| 10⁵ | 62  | 8,285  | 134 | 264 MHz | 0 |
| 10⁶ | 165 | 24,545 | 149 | 242 MHz | 0 |
| 10⁷ | 443 | 86,294 (74% of chip) | 195 | 192 MHz | 0 |

Fabric grows ~linearly in the counter count (which is π(√N)), **0 DSP at every scale** (native confirmed
across the curve). The mild superlinearity in LUT/counter and the fmax drift (301→192 MHz) are the widening
per-spoke strike-OR fan-in.

**Known inefficiency — an 8× redundancy (fixable).** Every counter-prime is currently instantiated **once per
spoke** (443 × 8 = 3,544 physical counters at 10⁷, ≈24 LUT each). But all 8 spokes advance by the same +30 step
and sit at fixed offsets, so per prime only **one** base counter + 8 cheap fixed-offset comparisons are needed,
not 8 full counters. De-duplicating collapses the counter adders/registers ~8× (net ~3–4× LUT after the
compares/OR), and an OR-tree pipeline recovers fmax. Estimated 10⁷ point after de-dup: ~20–30k LUT (from 86k),
fmax back toward ~300 MHz. This is the next optimization, not yet built.

# Honest status

- **Measured (this pass):** OOC utilization + timing (fmax) for all four cores; per-module vectorless power;
  π(N) exact to 10⁸; Goldbach exact to 10⁶.
- **Silicon-refinement flags (named, not yet built):** Montgomery modmul for `mr_unit`; BRAM-mapped (and
  shallower) shells for `sieve_enum_core`.
- **Not taken:** a full place-and-route power measurement of the finder/enum on the board (needs the board
  re-plugged); the whole-module measured anchor remains 3.524 W.
