# Icosian Lattice Computer

An **exact arithmetic machine over the golden-ratio field ℤ[φ]**, built around the
**binary icosahedral group (2I) / unit icosians** — the 120-element structure that
generates the **E8 lattice**. This repository contains the hardware (SystemVerilog RTL),
a programmable machine and language (Python), and the results of **running the core
operation on real FPGA silicon** (AMD Kria KV260 / xck26).

The central operation is the group tick **C(q) = g₅·q·g₆** on the 120-vertex carrier,
in exact ℤ[φ] arithmetic (no floating point, no rounding). C has order 30, so
**C¹⁵ = −I** (antipode) and **C³⁰ = +I** (identity) — a reversible, closed, finite
group action.

## What is proven, and where

| Claim | Status | Evidence |
|---|---|---|
| C¹⁵ = −I, all 120 nodes, exact ℤ[φ] | **verified on silicon** | ILA capture, 1024/1024 samples bit-match an independent simulation reference |
| fmax of the exact tick | **measured on silicon** (two independent routes) | ~30 MHz single-cycle; **~90 MHz pipelined** (3×) |
| Correctness under optimization | **verified at each step** | negative-controlled sim gates + silicon re-verification for every pipeline/parallel variant |
| A general-purpose programmable machine (register ISA + control flow) | **runs in emulation** | executes factorial / fibonacci correctly on the same golden ALU |
| A declarative exact-algebra language (PRIME) | **runs in emulation** | solves x²=1+x → φ, quadratics, √2, exactly |

**Honestly scoped:** the *arithmetic primitive* is validated on the fabric. The
*programmable machine* and the *language* currently run in emulation on a CPU — the
ISA machine on silicon is the next build, and it sits on an arithmetic core that is
already silicon-proven. The differentiator of this machine is **exact algebraic
computation over ℤ[φ]** (exact roots, no float), not raw universality.

## Layout

- `rtl/` — the golden ALU (`golden_mul`, `golden_add`, `golden_qmul`), the tick
  (`golden_tick`), the in-place 120-node machine (`golden_machine`), the seam plate,
  and the pipelined / SIMD variants (`*_p`, `*_p2`, `*_p3`, `*_simd`).
- `tb/` — testbenches (differential vs an exact oracle; the scan-15 = −I assertion).
- `sim/` — `Makefile`, generators, cocotb harness, generated carrier data.
- `machine/` — the Lattice-Machine ISA emulator + cost model; the PRIME language.
- `compiler/` — cost/benchmark tooling and the carrier bridge.
- `silicon/` — KV260 bitstreams, the JTAG bring-up recipe, ILA captures, and the
  verification scripts (see `silicon/RESULTS.md`).
- `docs/reports/` — the two human-readable project and silicon-milestone reports.

## Reproduce

**Complete open-source and recorded-silicon reproduction:**
```
make reproduce
```

This regenerates the carrier, runs all Python and RTL checks, verifies every committed
ILA capture (including expected overclock failures), validates artifact hashes, and checks
that executable paths do not escape the repository.

**Fresh silicon** (Vivado 2026.1 + KV260): `make silicon-build VARIANT=p3`, then use
the repository-local bring-up/capture scripts. No source or project path depends on the
original developer machine.

See `REPRODUCING.md` for the clean-clone and board procedures, `ARCHITECTURE.md` for the
math and datapath, and `PROVENANCE.md` for the record.
