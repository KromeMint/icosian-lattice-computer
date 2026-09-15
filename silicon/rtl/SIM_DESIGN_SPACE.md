% Sim design-space: enumeration, buffer envelope, parallel banks, chirality, hunters
% Icosian Lattice Computer · KV260 / xck26 (sim / functional twin)
% 150023Z SEP 26

# What the sim is now

The simulation is a **functional twin of the whole machine**: generate (8 wheel-30 spokes ticking through the
window) → **dynamic-memory buffer** (per-spoke radial φ^{2s} shell FIFOs) → **recall consumer**. Around that
twin sit fast, oracle-checked explorers (`buffer_envelope.py`, `parallel_hunters_chiral.py`) that mirror the
RTL semantics exactly, so the design space can be swept without a board and without a per-config rebuild. Every
result below is validated against an independent Sieve-of-Eratosthenes / primality oracle: **zero false
negatives** throughout.

This is the sim state that precedes the next two silicon builds (the on-chip **sieve finder** and the **RTL
cut** of the two-engine / consumer path). It records where the architecture stands and what is quantified.

# 1. Enumeration has no off-chip wall (RTL sim, `sieve_enum_core.sv`)

Streaming survivors off-chip would be a ~4 Gbit/s boundary. In-framework, each survivor is pushed **one shell
down its own radial stack in one tick** (per-spoke, 8-wide enqueue) and recalled with bounded latency by the
"next scale stack below." The drained-through-memory stream reproduces the sieve's exact survivor set,
losslessly:

| window     | generated       | enumerated (drained) | drops | max_occ | max_lat |
|------------|-----------------|----------------------|-------|---------|---------|
| [2, 8642)  | 1664 / 0x086f   | 1664 / 0x086f (==)   | 0     | 23 / 93 | 30 t    |
| [2,30002)  | 5761 / 0x4046   | 5761 / 0x4046 (==)   | 0     | 23 / 93 | 30 t    |

`max_occ` and `max_lat` are identical at both sizes → occupancy/latency are **window-independent**.

# 2. Buffer envelope (quantified, `buffer_envelope.py`)

- **Shell depth vs recall-lag L (matched drain):** `depth_min ≈ 0.72·L + 1`, latency = L exactly, identical
  across windows. At the belt period L=30 → **23 shells of 93 used** (4× margin; 93 shells cover lag ≤ ~120).
- **Sustained-drain floor: W ≥ 6.** Generation is 5.77 survivors/tick, so a drain of ≥6/tick keeps occupancy
  bounded (depth 23–25, window-independent); W=5 backs up (depth 49→964 as the window grows), W≤4 diverges.
  The natural per-spoke W=8 sits above the floor.
- **Window-independence, definitive:** depth_min=23, lat=30 **constant from 8,642 → 3,000,000 (347×)**, all
  lossless.

# 3. Parallel banks (`parallel_hunters_chiral.py`, vs oracle, 0 FN)

N independent engines each own an interleaved set of 30-blocks; the union equals the whole sieve (disjoint,
lossless) at N = 1, 2, 4, 8. Because each engine's compute is <10 mW against the fixed 3.524 W platform,
throughput **and** candidates/J scale ~linearly:

| N engines | aggregate candidates/s | candidates/J |
|-----------|------------------------|--------------|
| 1         | 7.5×10⁸                | 2.1×10⁸      |
| 2         | 1.5×10⁹                | 4.3×10⁸      |
| 4         | 3.0×10⁹                | 8.5×10⁸      |
| 8         | 6.0×10⁹                | 1.7×10⁹      |

(candidates/J assumes flat platform power; 8 engines add ~80 mW → real ≈1.67×10⁹/J — the platform overhead
amortizes as banks are added.) The loop inventory supports this: 4 H30 tick-loops + the independent chiral-right
diagonal, with the 20 H6 / 24 H5 fibers as memory/routing.

# 4. Left + right chiral engines (`parallel_hunters_chiral.py`)

The carrier is SU(2)_L × SU(2)_R; left and right multiplication **commute**, so a right-hand engine runs
independently of the left with no contention. Left [2,150k) ∥ right [150k,300k) concurrently:

- **disjoint = True**, **union == sieve[2,300k)**, aggregate rate 2× single,
- **0 false negatives** vs the prime oracle.

The chiral second engine is real and free — the long-identified "missing dof" realized as a second sieve.

# 5. Predicate hunters — the enumeration payoff (`parallel_hunters_chiral.py`)

With enumeration on-chip, only the sparse predicate **hits** cross the boundary. Window [2,1,000,000), scanned
in 1.33 ms at 25 MHz:

| hunter          | true hits | export rate    | vs survivor stream | pre-filter FN |
|-----------------|-----------|----------------|--------------------|---------------|
| survivors       | 191,813   | 1.44×10⁸/s     | 1×                 | —             |
| twin primes     | 8,169     | 6.1×10⁶/s      | **23× sparser**    | 0             |
| gaps ≥ 30       | 6,295     | 4.7×10⁶/s      | **30× sparser**    | 0             |

Honest scope: this is a 23–30× reduction, not a collapse to a handful — the reduction deepens with predicate
rarity (gap records, specific large forms drop it orders further). The mechanism is what matters: the boundary
carries answers, not survivors.

# 6. Quantum blocks (native, injection-free, controls green)

Run straight for completeness (`quantum_like_battery.py`, `ks_4d.py`, `offboard_quantum.py`):

| block                    | realist bound | icosian-native            | ceiling            |
|--------------------------|---------------|---------------------------|--------------------|
| CHSH (nonlocal)          | 2.0           | **2.7819** (98.4%)        | Tsirelson 2.8284   |
| Leggett–Garg (temporal)  | 1.0           | **1.4781** @ (12,13)      | quantum 1.5        |
| Kochen–Specker 4D        | —             | **uncolorable** (60/75)   | native, no inject  |
| Ramsey visibility        | —             | 0.9045, non-decaying      | —                  |
| Holonomy / fold          | —             | exact non-decay, refocus  | C¹⁵=−1, C³⁰=I      |
| Self-cert (on die)       | —             | 1024/1024 bit-exact       | —                  |

These are hosted from the carrier's own axes. The value-definite realization is **framework-principled** — a
determinate readout governed by the framework's own physics, not a "classical" fallback. Not-yet-direct: a
swept-inject decoherence path and a both-arms-in-fabric fringe (one new bitstream each).

# Honest status / next

- **Sim-validated, 0 FN:** enumeration-via-memory, the buffer envelope, N-bank scaling, the chiral two-engine,
  the predicate hunters. All mirror the RTL semantics and check against an independent oracle.
- **Next (silicon-grade):** (1) RTL cut of the **two-engine** (left + chiral-right) concurrent sieve;
  (2) on-chip **Miller–Rabin consumer** on the recall port → the **sieve finder** (sieve → confirmed
  primes / sparse hits). Then parallel banks scale free behind the consumer.
