% Benchmark results — current simulation state
% Full suite re-run at repo HEAD 3d545e7 · KV260 / xck26
% 152036Z SEP 26

# What this is

The full benchmark suite run fresh against the current sim state (HEAD `3d545e7`), all checked against
independent oracles / known values. The combined build it corresponds to (`fullmath_top`: math CPU + sieve +
two-engine + enum memory + fingerprint + MR + 10⁶ finder) measures **LUT 28.0%, FF 10.5%, DSP 1.6% (all
`golden_mul`), BRAM 0, URAM 0** on the xck26 — every bit of state in flip-flops, no hardware memory blocks.

# 1. Prime battery (exact vs known values)

| benchmark | result | check |
|-----------|--------|-------|
| π(N) to 10⁸ | 1,229 / 9,592 / 78,498 / 664,579 / **5,761,455** | EXACT vs OEIS A006880 |
| finder (wheel→confirm) π(10⁶) | 78,498 | **0 false-neg / 0 false-pos** |
| native cheap-divide finder | π(10⁴/10⁵/10⁶) exact | counters = π(√N)−3 = 22 / 62 / 165 |
| maximal prime gaps ≤10⁷ | 86→155921 … 154→4652353 | EXACT vs OEIS A002386/A005250 |
| twin primes < 10⁷ | 58,980 | vs Hardy–Littlewood 59,193 → **ratio 0.9964** |
| k-tuples < 10⁷ | cousin 58,622 · sexy 117,207 · Sophie-Germain 30,657 · triplet 8,543 | vs oracle |
| Goldbach [4,10⁶] | 0 exceptions | conjecture holds on range |
| factorization (cheap-divide) | 91=7×13, 8051=83×97, 3000009=3×1000003, … | exact smallest factor ≤ √N |

# 2. Structural arithmetic (compute from the carrier, exact ℤ[φ])

| benchmark | result |
|-----------|--------|
| add + sub + compare, 60,000 ops | **0 errors — EXACT** vs Golden ℤ[φ] |
| Root-Theorem loop, k=1..8 | Root = k! at depth k (k ticks each) |
| lineage round-trip ×2,000 | **0 errors — exactly reversible** |
| cost | 1 tick/binop, k ticks/degree-k, 0 DSP, 0 float |

# 3. Other standards

| standard | result | reading |
|----------|--------|---------|
| **Bloom filter FPR** (m=2²⁰,k=7,n=80k) | measured 0.0021 vs theory 0.0021 (**ratio 1.016**) | ideal — set-membership fits |
| hash keyset collisions (2²⁰, 32-bit) | 115 vs birthday-ideal 128 | good distributor |
| hash avalanche (SMHasher-style, single-word) | mean 0.479, **max bias 0.49** | weak diffuser (flagged) |
| PRNG monobit / runs / byte-χ² | all PASS | bulk bits ok |
| PRNG serial correlation (lag-1) | **−0.159** (ideal ~0) | fails — not a PRNG at min depth |

Honest fit ranking, unchanged and re-confirmed: **number theory ≫ set-membership/cache ≈ distribution-hashing
≫ PRNG/crypto.** The tick-hash is a strong distributor (Bloom/collisions ideal) but a weak diffuser at minimal
depth (avalanche/serial-correlation), and we report that rather than bury it.

# Provenance

Every prime/number-theory figure is exact against OEIS / Hardy–Littlewood / an Eratosthenes oracle; the
structural arithmetic against the `Golden` ℤ[φ] ALU; the standards against analytic values. Scripts (all at
`3d545e7`): `silicon/rtl/prime_benchmark_strong.py`, `more_primes.py`, `native_divide_finder.py`,
`benchmark_standards.py`, `compiler/bench_structural.py`. Combined utilization: `silicon/rtl/fullmath_top.sv`.
