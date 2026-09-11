# Register-ISA CPU — ON SILICON

**Date:** 11 SEP 26 (capture 112112Z)  **Part:** AMD Kria KV260 / xck26-sfvc784-2LV-c
**By:** RES-COMP (Tally). **A general-purpose exact ℤ[φ] arithmetic CPU running a real program
on the fabric.** RTL realization of `machine/Lattice_Machine_emulator.py`'s ISA on the golden ALU.

## Result — factorial(5) = 120 on silicon

```
ON SILICON:  halted = 1   reg1 = (120, 0) = 120   zflag = 1
every captured ILA sample identical -> single value
VERDICT = PASS   (verified vs the emulator golden model)
```

The factorial(5) program (10 words) — `LOADI/CMP/JZ/GMUL/GSUB/JMP/HALT` — was loaded into program
memory and run; the register-ISA CPU computed 120 exactly. Also sim-verified vs the emulator on
fibonacci(10)=55 and the ring identity φ²==φ+1 (exact, zflag=1); negative control (n=5→4→24) fired.

## Fit + timing (post-route, measured)

| | value |
|---|---|
| Constraint (PS-delivered) | 150.0 MHz (period 6.666 ns) |
| WNS | **−3.918 ns — misses 150** |
| fmax | **≈ 94.5 MHz** = 1/(6.666 + 3.918) |
| CLB LUT | 3,536 (3.0%) |
| DSP48E2 | 20 (1.6%) |

fmax honest note: the single-cycle `GMUL` (a full 32-bit golden multiply, the 20 DSP) is the
critical path — the design does NOT meet the 150 MHz I constrained; its real ceiling is ~94.5 MHz.
Correctness was captured at the slow bring-up clock (well under fmax), so 120 is solid. Pipelining
`GMUL` (multi-cycle) would lift fmax, as tick-pipelining did for the substrate; not needed for
correctness. Still well above the 20 MHz arithmetic-isqrt path.

## Method (three gates, none skipped)

1. **Sim vs emulator:** factorial=120, fibonacci=55, φ²==φ+1 exact — all exact-match; negative
   control (corrupted n) → mismatch caught.
2. **Harness elaborate + functional check:** reg1=(120,0), halts at pc=9.
3. **Silicon:** program hex loaded (8-3876, no 8-4445) → build → bring-up → program → ILA capture
   → halted/reg1=120/zflag=1 stable.

## Artifacts (this folder)
`reg_cpu_top.sv` (harness), `rc2_build.tcl`, `rc2_bringup.tcl`, `rc2_capture.tcl`,
`reg_cpu.bit`/`.ltx`, `capture_rc.csv`, `util_rc_impl.rpt`, `sta_rc.rpt`, `prog_fact.hex`.
CPU (`rtl/golden_reg_cpu.sv`) + `golden_add`/`golden_mul` are in the repo; the CPU is new this watch.

⚠ Board: live, volatile JTAG — nothing written to NV memory; safe to unplug.
