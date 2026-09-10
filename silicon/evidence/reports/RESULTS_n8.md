# N=8 Parallel Icosian Machine — Silicon Verification

**Date:** 2026-09-10  **Part:** AMD Kria KV260 / xck26-sfvc784-2LV-c (Zynq UltraScale+)
**Design:** 8 parallel exact-ℤ[φ] icosian tick engines (`golden_machine_simd`, N=8, W=16),
pipelined tick core (`golden_tick_p3`), PS-sourced fabric clock, ILA readout.

## Result

The 8-engine parallel machine computes **C¹⁵ = −I** on real silicon, bit-exact, over all
120 carrier nodes.

```
samples = 1024   match = 1024/1024   unknown = 0   distinct = 120/120   VERDICT = PASS
```

Every captured sample equals the sim antipode reference (node *i* = −vertex\_*i*) as a single
consistent cyclic rotation — an ordered match, not merely a set match (the antipode set equals
the vertex set, so set-equality alone would not discriminate). This certifies the group
identity C¹⁵ = −I on hardware for the parallel design.

## Performance and resources (post-route, measured)

| Metric | N=8 SIMD | single engine (ref) |
|---|---|---|
| Correctness | **PASS — 1024/1024, 120/120 distinct** | PASS |
| fmax (STA) | **96.4 MHz** (WNS −0.060 ns @ 96.97 MHz constraint) | 141 MHz |
| DSP48E2 | **1024 / 1248 = 82.1%** | 128 = 10.3% |
| CLB LUT | 60,762 / 117,120 = 51.9% | ~11% |
| CLB Registers (FF) | 23,892 / 234,240 = 10.2% | — |
| Block RAM | 4.5 / 144 = 3.1% | 3.1% |
| CARRY8 | 1,337 / 14,640 = 9.1% | — |

**Peak arithmetic throughput:** 1024 DSP × 96.4 MHz × 2 ops/MAC ≈ **197 GOPS** (STA peak,
counting each DSP multiply-accumulate as two operations) — ≈ 5.5× the single engine's 36 GOPS
(128 DSP × 141 MHz × 2). Silicon correctness was captured at a conservative bring-up clock
(well below fmax); throughput figures are the static-timing ceiling.

DSP is the only near-full resource (82%); LUT is at ~52% and FF/BRAM are nearly untouched, so
the fabric as a whole is far from full — the design is multiplier-bound, not glass-bound.

### Synth estimate vs post-route (N=8, for later comparison)

| Resource | Synth estimate | Post-route (final) | Δ |
|---|---|---|---|
| DSP48E2 | 1,024 (82.05%) | 1,024 (82.05%) | 0 |
| LUT as Logic | 60,302 (51.49%) | 60,533 (51.68%) | +231 |
| CLB LUTs (total) | — | 60,762 (51.88%) | — |
| CLB Registers (FF) | 22,965 (9.80%) | 23,892 (10.20%) | +927 |
| CARRY8 | 1,330 (9.08%) | 1,337 (9.13%) | +7 |
| Block RAM | 4.5 (3.13%) | 4.5 (3.13%) | 0 |
| Timing (WNS) | +0.329 ns (post-placement est.) | −0.060 ns (post-route) | −0.389 ns |

DSP/BRAM are fixed at synth; LUT/FF grow slightly through placement/phys-opt (net replication,
BUFG/pipeline balancing), and the post-placement timing estimate (+0.329 ns) tightened to a
60 ps miss after routing congestion at 82% DSP density — the expected direction.

## Optimization headroom

- **Permutation representation** (all 120 nodes advance per cycle as a pure permutation of the
  carrier, 0 DSP, LUT/routing only) is the dominant lever: ~100× throughput potential and it
  returns the entire DSP array. The arithmetic engine's role is the value-exact *proof*; the
  permutation is the throughput path. This is the next direction.
- **Fixed-multiplicand + width reduction:** the tick multiplies each node by *constant* unit
  icosians (g₅, g₆) and carrier values are small; constant multiplication and a narrower word
  should cut DSP/engine well below 128. Worth measuring.
- **A 9th engine (N=9 → 92% DSP)** and **deeper SIMD pipelining** are low-value (routing-bound
  at 82% DSP density; ~10–15% for real effort) and are not recommended.

Note: one arithmetic engine already proves C¹⁵ = −I; eight over-prove it. Further throughput
optimization of the *arithmetic* SIMD polishes the certifier. Compute throughput belongs to the
permutation path and the programmable machine.

## Artifacts (this folder)

| File | What |
|---|---|
| `scan15_n8.bit` / `scan15_n8.ltx` | bitstream + debug probes (N=8) |
| `capture_n8.csv` | 1024-sample ILA capture from silicon |
| `expected_scan15.txt` | independent sim antipode reference (120 nodes) |
| `sta_n8.rpt` / `util_n8_impl.rpt` | post-route timing + utilization |
| `build_n8.out` / `capture_n8.log` | full build + program/capture logs |
| `scan15_build_simd.tcl` / `scan15_top_simd.sv` | build script + top |
| `bringup.tcl` / `scan15_capture.tcl` / `compare_silicon.py` | bring-up, capture, checker |

## Method

Host-side synth/impl/bitstream (Vivado 2026.1). Board bring-up over JTAG (xsdb): PS-PL isolation
removal + reset config + PL clock enable — required because the stock boot loads no PL and leaves
the fabric isolated from its clock. Program + ILA capture via the Vivado hardware manager at 1 MHz
JTAG TCK. Correctness checked by exact cyclic-rotation match of the capture against an independent
simulation reference (`compare_silicon.py`). Every figure above is a silicon capture or a
post-route static-timing/utilization measurement.
