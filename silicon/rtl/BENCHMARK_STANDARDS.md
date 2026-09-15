% Benchmark standards for the icosian sim — what we can run before silicon
% Icosian Lattice Computer · KV260 / xck26 (sim)
% 151731Z SEP 26

# Purpose

Catalogue the *standard* benchmark suites/metrics the machine can be scored against **in simulation, before
silicon**, and record what we ran, the honest results (including where the machine is weak), and what needs an
external binary. Scripts: `more_primes.py`, `benchmark_standards.py` (plus the earlier `prime_benchmark_strong.py`,
`shader_cache_model.py`, `parallel_hunters_chiral.py`).

# A. Number theory — strongest fit (ran, all exact vs oracle/known)

| standard | result |
|----------|--------|
| π(N) vs OEIS A006880 | exact to 10⁸ (5,761,455) |
| π(N) vs Li(N) / N·ln⁻¹N (PNT) | π−Li = −16/−37/−144/−533 at 10⁴–10⁷; π/(N/lnN)→1.071 |
| maximal prime gaps vs **OEIS A002386/A005250** | exact (86→155921 … 154→4652353) |
| twin primes vs **Hardy–Littlewood** 2·C₂·Li₂(N) | 58,980 vs 59,193 → ratio 0.9964 |
| k-tuples: cousin/sexy/Sophie-Germain/safe/triplet | 58,622 / 117,207 / 30,657 / 30,657 / 8,543 |
| Goldbach [4,10⁶] | 0 exceptions |
| factorization (smallest factor ≤ √N, cheap-divide byproduct) | exact on all tests |

Number theory is the machine's home turf: exact, deterministic, oracle-checkable, and it exercises the native
cheap-divide directly.

# B. Non-crypto hashing — SMHasher-style (ran; honest, mixed)

The tick-hash fingerprint scored against SMHasher-style metrics:

- **Collision / keyset / distribution: ideal.** 2²⁰ sequential keys → 115 collisions (birthday ideal 128);
  bucket distribution = FNV-1a = birthday ideal (earlier). **Good distributor.**
- **Avalanche: weak spot.** Full 64×64 flip matrix on single-word inputs shows **max bias ≈ 0.49** — some
  output bits barely flip under specific input-bit flips (minimal 8.9-tick depth doesn't fully diffuse a
  single word). Multi-word keys avalanche well (0.502 measured earlier).
- **Verdict:** a strong *distributor* (fit for cache keys, Bloom, dedup) but **not a crypto/PRNG-grade
  diffuser** at minimal depth. More finalization rounds fix the avalanche at a cost of ticks/key.

# C. PRNG statistical tests — NIST-style (ran; bulk PASS, correlation FAIL)

Tick stream g(i)=tick_hash(i), sequential seed:

| test | result |
|------|--------|
| monobit / frequency | z=0.579 **PASS** |
| runs | z=0.750 **PASS** |
| byte chi-square (255 dof) | 203.1 **PASS** |
| gzip compressibility | 1.0003 (incompressible) |
| **serial correlation lag-1** | **−0.159 — FAIL** (ideal ~0) |

Honest: bulk bit-statistics pass, but consecutive outputs from consecutive counters are anticorrelated → the
tick-hash is **not a drop-in PRNG for sequential seeding**. It is a distributor, not a generator, at this depth.

# D. Set membership — Bloom filter (ran; matches theory)

m=2²⁰, k=7, n=80,000: measured **FPR 0.0021 vs theory 0.0021 (ratio 1.016)**. Bloom/set-membership depends on
distribution (which is ideal), not diffusion — so this is a genuine fit.

# E. Standards that need an external binary (not installed here → later)

- **SMHasher** (full: BIC, differential, more keysets, speed) — rigorous hash grading.
- **PractRand / TestU01 (SmallCrush→BigCrush) / dieharder** — rigorous PRNG grading (would confirm the lag-1
  correlation and quantify how many finalization rounds reach "no anomalies").
- **STREAM / LINPACK / SPEC** — do **not** fit (FP/HPC, von-Neumann memory hierarchy); out of scope.
- **Crypto hashing (SHA family)** — characterized separately; the carrier is a mixer, not a cipher break; kept
  out of this repo.

# Honest bottom line

- **Run + exact:** the full number-theory battery, Bloom FPR, hash collision/keyset distribution.
- **Run + weak (reported):** hash avalanche (single-word) and PRNG serial correlation — the tick-hash is a
  distributor, not a diffuser/generator, at minimal depth.
- **Fit ranking:** number theory ≫ set-membership/cache-index ≈ distribution-hashing ≫ PRNG/crypto (poor).
  The machine's edge is exact deterministic arithmetic + cheap modular reduction, not statistical generation.
