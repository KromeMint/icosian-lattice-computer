% sieve72 — full benchmark (72-plate tick-native wheel-30 sieve)
% utilization · timing · power · throughput · compute-per-$/joule · prime + factoring results
% 160045Z SEP 26 · KromeMint/icosian-lattice-computer

# Build

72-plate wheel-30 sieve, **N = 8640 = 72 plates × 120 candidates** (`sieve72_core.sv` / `sieve72_top.sv`).
Each cell self-seeds from ROM, computes the native wheel-30 strike (divisible by 2/3/5, prime-itself exempt),
and marks on a single **1-cycle parallel SIEVE pulse** across all 8640 cells. The survivor count + XOR checksum
is a **sequential** reduction (one cell/cycle) — deliberately serial to avoid the 8640-deep ripple-add cone that
stalled synthesis for 9h and could never close timing. Full route → bitstream on xck26 (KV260), 25 MHz PL clock.
**0 DSP anywhere** — the sieve is adds/counters, never a multiply.

# Utilization (measured, routed)

| resource | used | device | % |
|----------|-----:|-------:|--:|
| CLB LUT | **11,802** | 117,120 | 10.1% |
| CLB Registers (FF) | 23,038 | 234,240 | 9.8% |
| **DSP** | **0** | 1,248 | 0% |
| **URAM** | **0** | 64 | 0% |
| Block RAM | 1 | 144 | 0.7% (ILA debug only) |

# Timing (measured, routed)

Routed **WNS +13.55 ns at 25 MHz — timing MET** (positive slack). The reduction path is a simple registered
accumulate, so the design is far from clock-bound; 25 MHz is the PL constraint, not a ceiling.

# Power (measured)

| figure | value | note |
|--------|------:|------|
| total on-chip (Vivado routed estimate) | 2.517 W | 2.217 W dynamic + 0.299 W static |
| board anchor (INA260, U-Boot) | 3.524 W | the hard wattmeter number |

# Throughput — and an honest split (compute vs readout)

The wheel-30 strike is **8640-wide, one cycle**; the count/readout is **sequential, 8640 cycles**. So there are
two very different numbers, and only the smaller one is observable end-to-end:

| quantity | rate @25 MHz | what it is |
|----------|-------------:|------------|
| **end-to-end throughput** (strike + sequential readout) | **2.50×10⁷ candidates/s** | readout-bound (8640 cand / 8641 cyc) |
| parallel strike rate | 2.16×10¹¹ strikes/s | the *compute* (8640 tests/tick) — **not** observable, readout is serial |

The bottleneck is the **observe fabric (sequential count), not the compute** — the strike has enormous headroom;
a parallel/pipelined readout is where throughput is left on the table. ("candidate" = one wheel-30 test, which
removes multiples of 2/3/5 ≈ 73% of integers; full primality adds the Lucas/BPSW stage — see finder72 below.)

# Compute per unit (measured-anchor power, 3.524 W; $0.15/kWh → 2.4×10⁷ J/$)

| metric | end-to-end (readout-bound) | parallel strike (compute) |
|--------|---------------------------:|--------------------------:|
| compute / joule | 7.09×10⁶ cand/J | 6.13×10¹⁰ strikes/J |
| compute / $ (electricity) | 1.70×10¹⁴ cand/$ | 1.47×10¹⁸ strikes/$ |

# Prime results (oracle-verified reference counts)

The chip runs the wheel-30 stage; these full counts are CPU-oracle verified (segmented sieve) and stand as the
reference the machine's stages reproduce:

| N | π(N) | twin pairs | cousin pairs |
|---|-----:|-----------:|-------------:|
| 10⁸ | 5,761,455 | 440,312 | 440,258 |
| 10⁹ | 50,847,534 | — | — |
| 10¹⁰ | 455,052,511 | 27,412,679 | 27,409,999 |

Full primality (native, exact): wheel-30 + strong-Lucas BPSW — **π(10⁶)=78,498, 0 FN/0 FP**, 0 escapes across
31 base-2 strong pseudoprimes + 33 Carmichael numbers (see finder72 / chiral_finder).

# Tick-native op profile (why 0 DSP)

| method | multiplies | native? |
|--------|-----------:|---------|
| wheel-30 sieve strike (this build) | 0 | yes — parallel counters/compare |
| linear Fibonacci tick (Fₖ₊₁=Fₖ+Fₖ₋₁ mod m) | 0 | yes — add + conditional-subtract (verified 3×10⁵ steps) |
| fast-doubling Fₙ | ~3·log₂n | no — imported binary multiplier |

# Native factoring lane (tick-native, new)

Perfect square = fold-degenerate ⇒ Fermat factoring as two additive counters; **hot loop 0 mul / 0 div**,
10/10 vs sympy.factorint. Honest boundary: fast for close factors, linear in the factor gap otherwise (→
congruence-of-squares is the general lane, same square-detector).

| factor gap | factored | mul | div | adds |
|-----------:|:--------:|:---:|:---:|-----:|
| ~4,000 | yes | 0 | 0 | 0 |
| ~40,000 | yes | 0 | 0 | ~30k |
| ~400,000 | yes | 0 | 0 | ~365k |

# Comparison — sieve72 vs finder72 (same 72 lanes, same board)

| build | method | LUT | DSP | note |
|-------|--------|----:|----:|------|
| **sieve72** (this build) | tick-native wheel-30 | **11,802** | 0 | never multiplies |
| finder72 | Lucas fast-doubling (fixed-area tester) | 42,437 | 0 | imports the multiplier |

**~3.6× less fabric** for the tick-native path. The finder's win is fixed-area/unbounded-n primality; the
sieve's win is being the machine's actual primitive — adds, 0 DSP, parallel strike.

# Honest ledger

- **Measured (routed silicon):** all utilization/timing/power above; reports in `silicon/reports/` +
  `~/Desktop/KV260-scan15/runs/sieve72/`; `.bit` = `silicon/bitstream/sieve72.bit`.
- **Sim, exact vs oracle:** linear-tick 0-multiply; factoring 10/10; BPSW 0/0 to 10⁶ + 0 escapes on 64 hard
  composites; Frobenius-fold signature 2259/2259.
- **Oracle (CPU segmented sieve):** the π/twin/cousin reference counts.
- **Honest limit:** the sieve's observable throughput is **readout-bound** (sequential count), not
  compute-bound; the parallel strike rate is real compute but not end-to-end observable. Fixing readout
  (parallel/pipelined reduction) is the open throughput lever.
