# Co-Resident Capstone — the whole architecture on one die, self-certifying

Measured on a real AMD Kria KV260 (xck26). One bitstream, one die, one ILA capture — the exact
arithmetic substrate, the native permutation carrier, and **both** programmable CPUs, co-resident,
with the machine certifying itself.

## Verdict (from `captures/capture_cob.csv`, checked by `../sim/compare_coresident.py`)

| Engine | Proves | Result |
|---|---|---|
| Self-cert ARITH | C¹⁵ = −I on all 120 nodes | 120/120 distinct antipodes — PASS |
| Self-cert PERM  | σ¹⁵ = antipode | 120/120, set = {0..119} — PASS |
| Self-cert CROSS | value-index == perm-label (**WHERE = WHAT**) | **1024/1024 — PASS** |
| perm_cpu | group-word CPU runs a loaded program | state=0, tick=15, halted — PASS |
| reg_cpu  | register-ISA CPU, exact arithmetic | factorial(5)=120, halted, z=1 — PASS |

`VERDICT = PASS (sigma and C are one group element on silicon)`

CROSS 1024/1024 is the core claim on hardware: the value the arithmetic engine computes lands on the
exact node the permutation routes to, for all 120 nodes, every sample. Arithmetic-by-algebra and
compute-by-group-action are the same object.

## Fit (post-implementation)

- **DSP: 20 / 1248 (1.6 %)** — the arithmetic certifier is 0 DSP after the const-fold
  (`golden_machine_const`, unit-icosian multiplicands passed as parameters, not wires). The remaining
  DSPs are the reg_cpu runtime multiplier.
- LUT 14.2 %, BRAM 4.5 % — ~85 % of the fabric free.
- Timing MET: WNS +2.522 ns at delivered 29.6 MHz (capture bitstream deliberately throttled to route
  the wide debug fabric; the permutation alone times at ~1.53 GHz).

## Contents

- `rtl/coresident_both.sv` — the co-resident top (arith + permutation + perm_cpu + reg_cpu + FSM + ILA).
- `scripts/cob_build.tcl` — synth→place(AltSpreadLogic_high)→phys_opt→route(AggressiveExplore)→bitstream.
- `scripts/cob_bringup.tcl` — PS→PL isolation removal + PL clock config (Vivado `xsdb`; XSCT is
  disabled in 2026.1).
- `scripts/cob_capture.tcl` — program + ILA capture → `captures/capture_cob.csv`.
- `captures/` — the silicon capture + utilization/timing reports.
- `coresident_both.bit` / `.ltx` — the programmed bitstream and its debug probes.

Depends on the const-fold RTL in `../../rtl/`: `golden_mul_cp`, `golden_qmul_lc`, `golden_qmul_rc`,
`golden_tick_const`, `golden_machine_const`.

## Reproduce

1. `PLFREQ=30 vivado -mode batch -source scripts/cob_build.tcl` (re-stage the 6 `*.hex` first — a build
   consumes them).
2. `xsdb scripts/cob_bringup.tcl`
3. `vivado -mode batch -source scripts/cob_capture.tcl`
4. `python3 ../sim/compare_coresident.py captures/capture_cob.csv coresident`
