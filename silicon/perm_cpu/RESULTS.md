# perm_cpu (group-word CPU) — ON SILICON

**Date:** 11 SEP 26 (capture 112055Z)  **Part:** AMD Kria KV260 / xck26-sfvc784-2LV-c
**By:** RES-COMP (Tally). **The native programmable machine: instructions = group generators
applied as routing (0 DSP). A LOADED program runs on the fabric.**

## Result — a loaded group-word program runs to the antipode on silicon

```
ON SILICON:  halted = 1   state = 0 (NEG/antipode)   tick_count = 15
every captured ILA sample identical -> single value
VERDICT = PASS
```

The program (`prog.hex`, 4 words) is a conditional loop — `TICK; JEQ(state==0 -> halt); JMP back;
HALT` — loaded into program memory over `prog_we`, then run. It ticks the group action until the
state reaches the antipode (node 0 = NEG) and halts at tick 15. This is **general programmability**:
the machine executes a loaded program, not fixed logic. Program memory is 256 words (PA=8); this
uses 4 — room for richer programs.

## Fit + timing (post-route, measured)

| | value |
|---|---|
| Constraint (PS-delivered) | 213.4 MHz (period 4.687 ns) — PLL step nearest requested 250 |
| WNS | +1.568 ns — MEETS |
| fmax | **≈ 320.6 MHz** = 1/(4.687 − 1.568) |
| CLB LUT | 1,518 (1.3%) |
| DSP48E2 | **0** |
| CLB Registers | 2,430 (1.0%) |

Native: instructions are generators applied as routing (perm ROMs), so **0 DSP** and 1.3% of the
part. fmax read from the PS-delivered period, not the requested (per the corrected build script).

## Method (three gates, none skipped)

1. **Sim:** real `perm_cpu` (not `perm_cpu_v2`, confirmed unused) → PASS (antipode, 15 ticks); a
   corrupted program → FAIL (negative control fired). `perm_cpu_v2` (Cayley drift) stays untested/WIP.
2. **Harness elaborate + functional check** (stubbed BD/ILA): `state=0, pc=3, tick_count=15`.
3. **Silicon:** all 4 hex loaded (8-3876, zero 8-4445) → build (meets, fmax 320.6 MHz, 0 DSP) →
   bring-up (isolation removal) → program → ILA capture → halted/state=0/tick=15 stable.

## Artifacts (this folder)
`perm_cpu_top.sv` (harness), `pc_build.tcl`, `pc_bringup.tcl`, `pc_capture.tcl`,
`perm_cpu.bit`/`.ltx`, `capture_pc.csv`, `util_pc_impl.rpt`, `sta_pc.rpt`,
`rom_g5/g6/tick.hex` + `prog.hex` (baked). `perm_cpu.sv` is upstream in the repo, unmodified.

⚠ Board: live, volatile JTAG — nothing written to NV memory; safe to unplug.
