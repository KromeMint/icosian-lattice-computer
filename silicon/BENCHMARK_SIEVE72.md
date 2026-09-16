% IAM / sieve72 — full benchmark (72-plate tick-native wheel-30 sieve, permutation readout)
% utilization · timing · power · throughput · compute-per-$/joule · prime + factoring results
% 160300Z SEP 26 · KromeMint/icosian-lattice-computer (updated: routed permutation readout + native QS)

# Build

72-plate wheel-30 sieve, **N = 8640 = 72 plates × 120 candidates** (`sieve72_core.sv` / `sieve72_top.sv`).
Each cell self-seeds from ROM, computes the native wheel-30 strike (divisible by 2/3/5, prime-itself exempt),
and marks on a single **1-cycle parallel SIEVE pulse** across all 8640 cells. The survivor count + XOR checksum
is a **sequential** reduction (one cell/cycle) — deliberately serial to avoid the 8640-deep ripple-add cone that
stalled synthesis for 9h and could never close timing. Full route → bitstream on xck26 (KV260), 25 MHz PL clock.
**0 DSP anywhere** — the sieve is adds/counters, never a multiply.

# Utilization (measured, ROUTED — two readout variants)

The **permutation readout** (the tick/shift, 0 on-chip arithmetic) is the current one; the sequential scan is the
baseline it replaces.

| resource | sequential scan | **permutation (current)** | device |
|----------|-----:|-----:|-------:|
| CLB LUT | 11,802 (10.1%) | **17,509 (15.0%)** | 117,120 |
| CLB Registers (FF) | 23,038 (9.8%) | **23,105 (9.9%)** | 234,240 |
| DSP | 0 | **0** | 1,248 |
| URAM | 0 | **0** | 64 |
| Block RAM | 1 (ILA) | 2.5 (ILA) | 144 |

Permutation costs **+48% LUT for identical FF** and drains a window in 120 cycles instead of 8,640 — with zero
adders/XOR (see §Throughput). (Note: the perm core's *OOC* synth read 34,575 LUT / 77,775 FF; P&R collapsed it to
the routed figures above — read the routed artifact.)

# Timing (measured, routed)

Both readouts meet timing at 25 MHz with large margin: sequential **WNS +13.55 ns**, permutation **WNS +13.47 ns**
— MET. 25 MHz is the PL constraint, not a ceiling.

# Power (measured)

| figure | value | note |
|--------|------:|------|
| total on-chip, permutation (Vivado routed) | 2.518 W | 2.219 W dynamic + 0.299 W static (sequential: 2.517 W — identical) |
| board anchor (INA260, U-Boot) | 3.524 W | the hard wattmeter number |

# Throughput — the permutation readout unblocks it

The wheel-30 strike is **8640-wide, one cycle**; the sequential scan drained it in 8,640 cycles (readout-bound).
The **permutation readout drains it in 120 cycles** (72 survivor bits/cycle), so end-to-end throughput jumps ~72×:

| readout | rate @25 MHz | window cost |
|---------|-------------:|------------|
| sequential scan | 2.50×10⁷ candidates/s | 8,641 cyc |
| **permutation (current)** | **1.79×10⁹ candidates/s** | **121 cyc** |
| parallel strike ceiling | 2.16×10¹¹ strikes/s | 1 cyc (compute, if the drain were free) |

The bottleneck moved from the (now-fixed) sequential count to the 72-bit/cycle **drain width** — widening the
drain or holding state in the mass memory is the next lever. ("candidate" = one wheel-30 test, ≈73% of integers
removed; full primality adds the Lucas/BPSW stage — see finder72 below.)

# Compute per unit (permutation readout; measured-anchor power 3.524 W; $0.15/kWh → 2.4×10⁷ J/$)

| metric | end-to-end (permutation) | parallel strike (compute ceiling) |
|--------|-------------------------:|----------------------------------:|
| compute / joule | 5.07×10⁸ cand/J | 6.13×10¹⁰ strikes/J |
| compute / $ (electricity) | 1.22×10¹⁶ cand/$ | 1.47×10¹⁸ strikes/$ |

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
10/10 vs sympy.factorint. Fast for close factors, linear in the factor gap otherwise.

| factor gap | factored | mul | div | adds |
|-----------:|:--------:|:---:|:---:|-----:|
| ~4,000 | yes | 0 | 0 | 0 |
| ~40,000 | yes | 0 | 0 | ~30k |
| ~400,000 | yes | 0 | 0 | ~365k |

The general lane (any factor gap) is the **quadratic sieve, fully native**: smoothness by the wheel sieve, and
the square-subset search by **online ledger-relaxation + antipode tie-break** — relations processed as a tick
sequence, the fold (XOR) its own inverse, halt at the balanced ledger (0), the trivial x≡−y root rejected as the
antipode. **No static matrix / Gaussian elimination.** Deterministic, 6/6 far-apart + 6/6 balanced vs sympy in
0.34 s (`compiler/congruence_squares.py`).

# Comparison — sieve72 vs finder72 (same 72 lanes, same board)

| build | method | LUT | DSP | note |
|-------|--------|----:|----:|------|
| sieve72 (sequential readout) | tick-native wheel-30 | 11,802 | 0 | never multiplies; 8,641-cyc readout |
| **sieve72 (permutation readout, current)** | tick-native wheel-30 | **17,509** | 0 | 120-cyc readout, 0 arithmetic |
| finder72 | Lucas fast-doubling (fixed-area tester) | 42,437 | 0 | imports the multiplier |

**2.4–3.6× less fabric** than the multiplier-based finder (permutation vs sequential readout). The finder's win is
fixed-area/unbounded-n primality; the sieve's win is being the machine's actual primitive — adds, 0 DSP, parallel
strike, and now a 72× faster arithmetic-free readout.

# Honest ledger

- **Measured (routed silicon):** all utilization/timing/power above; reports in `silicon/reports/` +
  `~/Desktop/KV260-scan15/runs/sieve72/`; `.bit` = `silicon/bitstream/sieve72.bit`.
- **Sim, exact vs oracle:** linear-tick 0-multiply; factoring 10/10; BPSW 0/0 to 10⁶ + 0 escapes on 64 hard
  composites; Frobenius-fold signature 2259/2259.
- **Oracle (CPU segmented sieve):** the π/twin/cousin reference counts.
- **Readout (fixed this build):** the sequential-count bottleneck is gone — the **permutation readout** drains
  a window in 120 cycles (72×), routed at 17,509 LUT / same FF / same power / MET, zero arithmetic. The
  remaining throughput lever is the **72-bit/cycle drain width** (widen it, or hold state in the mass memory so
  the readout is the memory advancing under the tick).
- **Still not native:** state lives in ~23k fabric FFs, not the mass memory (11,160 golden cells/carrier); that
  migration is the next build.
