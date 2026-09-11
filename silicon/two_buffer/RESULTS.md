# Two-Buffer Value+Validity Controller — ON SILICON

**Date:** 11 SEP 26 (capture 112004Z)  **Part:** AMD Kria KV260 / xck26-sfvc784-2LV-c
**By:** RES-COMP (Tally). **The roadmap's step-1 milestone: the first compiled finite String
executed end-to-end on the physical carrier — on the native permutation substrate.**

## Result — 29 exact closures on the fabric

A 30-term geometric String with ratio φ, run through the two-buffer controller on real silicon:

```
ON SILICON (done=1):  closures = 29   ovf = 0   node_closed popcount = 29
every captured sample identical -> (done=1, closures=29, ovf=0, 29 closed)
VERDICT = PASS
```

`routed − φ·current == 0` in exact ℤ[φ] on all 29 valid adjacent pairs. The 30th (closing edge)
is rejected by the validity bit `node_v = cur_v & routed_v` — not a loop bound. Matches the bridge
golden model (`string_carrier_bridge.lineage`, 29) exactly, and the host sim (29 + negative control).

## Native path — no square root

- **Shift E:** `prime_group_tick` (the carrier permutation, routing `{valid,a,b}` per node; its
  baked perm was verified == `perm.hex` == bridge `TICK` before wiring).
- **Relationship:** `golden_mul` (by φ) + `golden_add` (negated) = `routed − φ·current`. φ·(a,b)=(b,a+b).
- **No isqrt, no discriminant, no seam/fold authored.** The compute rides the permutation; the
  golden ALU does the relationship; validity masks the edge.

## Timing + fit (post-route, measured — optimized/published build)

| | value |
|---|---|
| WNS @ 213.356 MHz | **+0.754 ns — MEETS**, 0 of 8,423 endpoints failing (fmax ≈ **254 MHz**) |
| CLB LUT | 6,182 (5.3%) |
| DSP48E2 | **0** |
| CLB Registers | 4,400 (1.9%) |
| Block RAM | 4.5 (ILA) |

**254 MHz at 0 DSP vs 20 MHz / 318 DSP for the arithmetic isqrt solver on the same part** — the
native permutation path, as ruled. Two optimizations before publish, both in the controller (the
verified sub-modules untouched):
1. **r=φ const-folded** — the tuning is a compile-time parameter, so `golden_mul` by φ=(0,1) folds
   to `φ·(a,b)=(b,a+b)` (pure adds): DSP 318 → **0**, LUT 22% → 5.3%.
2. **Popcount pipelined** off the routed register — the 120→8 closure reduction was the 137 MHz
   limiter in one cycle; split into its own stage it no longer caps the shift+relate path.

First (unpipelined) build measured 137 MHz / 318 DSP; the values above are the optimized build.
Correctness captured at a slow bring-up clock (well under fmax); timing meets at the delivered
213.356 MHz constraint.

> **Note on the clock, corrected before publication.** The build script requests a PL0 reference
> frequency via `PSU__CRL_APB__PL0_REF_CTRL__FREQMHZ`, but that is a *request*: the Zynq PLL has
> discrete divider steps and cannot synthesise 250 MHz. It delivered **213.356 MHz (4.687 ns)**,
> and Vivado constrained STA to the delivered period — see `reports/sta_tb.rpt`. An earlier draft
> of this file computed fmax from the *requested* 250 MHz and reported 308 MHz. The reproducible
> figure is `1 / (4.687 - 0.754) = 254.3 MHz`. Anyone opening the STA report gets 254, so that is
> the number quoted here.

## Method (gates, none skipped)

1. Bridge golden model: 30-term r=φ → 29 closures; negative control (r=2) → 0.
2. RTL sim (`tb/two_buffer_controller_tb.sv`): 29 closures + negative control fired; no absolute
   paths, `check_repo.py` SELF-CONTAINMENT-PASS.
3. Silicon: build (meets 100 MHz) → bring-up (isolation removal) → program → ILA capture →
   closures=29 stable across the buffer.

## Artifacts (this folder)
`two_buffer_top.sv` (harness), `tb_build.tcl`, `tb_bringup.tcl`, `tb_capture.tcl`,
`two_buffer.bit`/`.ltx`, `capture_tb.csv`, `util_tb_impl.rpt`, `sta_tb.rpt`, `two_buffer_phi.hex`.
Controller + instantiated modules are upstream in the repo (`rtl/two_buffer_controller.sv` etc.),
unmodified.

⚠ Board: live, programmed over volatile JTAG — nothing written to NV memory; safe to unplug.
