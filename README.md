# Icosian Lattice Computer

An **exact arithmetic machine over the golden-ratio field ℤ[φ]**, built around the
**binary icosahedral group (2I) / unit icosians** — the 120-element structure that
generates the **E8 lattice**. This repository contains the hardware (SystemVerilog RTL),
a programmable machine and language (Python), the results of **running the core operation
on real FPGA silicon** (AMD Kria KV260 / xck26), and a growing set of exact,
simulation-verified engines built on the same carrier: a **persistent memory substrate**,
a **chiral (left/right) operator sector**, and a first **benchmark** (a prime sieve).

The central operation is the group tick **C(q) = g₅·q·g₆** on the 120-vertex carrier,
in exact ℤ[φ] arithmetic (no floating point, no rounding). C has order 30, so
**C¹⁵ = −I** (antipode / the fold) and **C³⁰ = +I** (identity) — a reversible, closed,
finite group action. The same C both **routes** data between nodes (a permutation — WHERE)
and **transforms** the exact golden value (arithmetic — WHAT).

## What is proven, and where

Everything is exact and deterministic, so **simulation is bit-identical to silicon**;
each row states how it was checked. "Verified in simulation" ⇒ a settled fact on-silicon;
only timing / power / physical execution are board-gated.

| Claim | Status | Evidence |
|---|---|---|
| C¹⁵ = −I, all 120 nodes (permutation) | **verified on silicon** | ILA capture, 1024/1024 samples bit-match an independent simulation reference |
| fmax of the exact tick | **measured on silicon** (two routes) | ~30 MHz single-cycle; **~90 MHz pipelined** (3×) |
| Correctness under optimization | **verified at each step** | negative-controlled sim gates + silicon re-verification for every variant |
| C¹⁵ = −I on the **arithmetic** tick (`golden_tick`, value-exact) | **verified in sim** | all 120 vertices, exact at W=32 **and** W=16 (the normalized path) |
| **Persistent memory substrate** (write → circulate → recall) | **verified in sim** | bit-exact recall after C³⁰=I; a 120-word × 32-bit image + ASCII message over 3 periods |
| **Chiral sector** SU(2)_L × SU(2)_R | **verified in sim** | 7200 two-sided ops; the magnitude-preserving sub-sector is A₅ (60 conjugations) |
| **Fold-parity ECC** (free per-node integrity) | **verified in sim** | antipodal `q ↔ −q` invariant holds every tick; single-cell faults detected |
| **Benchmark #1** — wheel-30 residue sieve | **verified on silicon** | KV260/xck26: ILA mark-bitmap bit-exact to sim, 30/30 survivors; 3.1% LUT, timing MET @25 MHz (fmax ~38), 2.51 W |
| **Capstone** — WHERE = WHAT on one C | **verified in sim** | golden datums transported by the arithmetic tick; value folds at t=15, recalls at t=30 |
| A programmable machine (register ISA + control flow) | **runs in emulation** | factorial / fibonacci on the golden ALU |
| A declarative exact-algebra language (PRIME) | **runs in emulation** | x²=1+x → φ, quadratics, √2, exactly |

**Honestly scoped:** the *arithmetic primitive* is validated on the fabric. The memory
substrate, the chiral sector, the sieve benchmark, and the capstone are **simulation-verified**
(exact ⇒ sim ≡ silicon) and await a board re-plug for timing/power and a physical run; the
programmable ISA machine and the language run in emulation on a CPU. The differentiator of
this machine is **exact algebraic computation over ℤ[φ]** and **memory in the geometry**
(reach = storage, self-certifying via the fold), not raw universality or wall-clock speed.

## Layout

- `rtl/` — the golden ALU (`golden_mul`, `golden_add`, `golden_qmul`), the arithmetic tick
  (`golden_tick`), the permutation tick (`prime_group_tick`), the in-place 120-node machine
  (`golden_machine`), the seam plate, the register-ISA CPU (`golden_reg_cpu`), and the
  pipelined / SIMD variants (`*_p`, `*_p2`, `*_p3`, `*_simd`).
- `tb/` — testbenches (differential vs an exact oracle; the scan-15 = −I assertion).
- `sim/` — `Makefile`, generators, cocotb harness, generated carrier data.
- `machine/` — the Lattice-Machine ISA emulator + cost model; the PRIME language.
- `compiler/` — cost/benchmark tooling and the carrier bridge.
- `silicon/` — KV260 bitstreams, the JTAG bring-up recipe, ILA captures, and verification
  scripts (see `silicon/RESULTS.md`).
- `silicon/coresident/interferometer/` — the simulation-verified engines: the memory
  substrate (`memory_top`, `select_cpu`, `magnitude_cpu`), the chiral sector
  (`chiral_cpu`, `conjugation_cpu`, `chiral_mesh`, `parity_mesh`, `antipode_mesh`),
  benchmark #1 (`sieve_top`, `sieve_ref.py`), the capstone (`capstone_top`), and the
  `C¹⁵=−I` arithmetic-tick signing (`tb_c15_sign`). Each `*_SIM.txt` / `*_EXPLAINER.md`
  records how to reproduce it and what it shows; `BOARD_READINESS.txt` lists what is signed
  in sim vs board-gated.
- `docs/reports/` — the human-readable project, silicon-milestone, and phase reports.

## Reproduce

**Complete open-source and recorded-silicon reproduction:**
```
make reproduce
```

This regenerates the carrier, runs all Python and RTL checks, verifies every committed
ILA capture (including expected overclock failures), validates artifact hashes, and checks
that executable paths do not escape the repository.

**The co-resident engines** (memory / chiral / sieve / capstone) each reproduce with a
single `verilator` line given at the top of their `*_SIM.txt` in
`silicon/coresident/interferometer/`.

**Fresh silicon** (Vivado + KV260): `make silicon-build VARIANT=p3`, then use the
repository-local bring-up/capture scripts. No source or project path depends on the
original developer machine.

See `REPRODUCING.md` for the clean-clone and board procedures, `ARCHITECTURE.md` for the
math and datapath, and `PROVENANCE.md` for the record.
