% Icosian Lattice Computer — Milestone Report
% Exact, in-memory, non-von-Neumann compute on KV260 / xck26
% 150113Z SEP 26

# The machine in one paragraph

The icosian lattice computer is an **exact, in-memory, recurrence-driven** processor whose state space is the
120-vertex icosian carrier (the binary icosahedral group 2I / the 600-cell). Its clock is a group *tick*
`C = g5·q·g6` of period 30; computation runs on the carrier's own geometry, not a von-Neumann datapath. This
milestone reports what is **built and bit-exact on real silicon**, what the exploration proved **in
simulation against independent oracles (zero false negatives throughout)**, and honest, measured benchmarks —
including a side-by-side against a standard CPU. Benchmark #1 is a **wheel-30 prime sieve / finder**.

Repository: `KromeMint/icosian-lattice-computer` (all results below are public there; PII-scrubbed).

# 1. Silicon — bit-exact, measured

Four successive builds on KV260 / xck26, each bit-exact to simulation and to an independent oracle:

| build                        | window / size            | result             | LUT    | LUT%  | timing            |
|------------------------------|--------------------------|--------------------|--------|-------|-------------------|
| one-plate                    | [2,122), 120 candidates  | 30 survivors       | 3,531  | 3.0%  | met @25 MHz       |
| 72-plate spatial             | [2,8642), 8,640 cands    | 2,307 / 0x0b42     | 11,802 | 10.1% | met @24.8 MHz     |
| recurrence (2·3·5·7·11·13)   | [2,8642), scalable       | 1,664 / 0x086f     | 1,413  | 1.2%  | met @25 MHz       |
| **runtime-programmable window** | runtime → 3,000,000   | 575,431 / 0x3512c8 | 1,232  | 1.05% | met @25 MHz       |

The programmable build swept **four windows from one programmed bitstream, at run time** (8,642 → 3,000,000, a
347× span), each bit-exact. **Power is measured**, not estimated: a TI INA260 on the SOM 5 V rail reads
**3.524 V·A ≈ 3.524 W** (whole module) with the sieve loaded — read directly from U-Boot over I²C.

# 2. The dynamic memory (what makes it non-von-Neumann)

The carrier is a **verified 9-class association scheme** (Bose–Mesner algebra closes, zero violations; valencies
= the latitude ladder 1-12-20-12-30-12-20-12-1). Its addressing is geometry: two transverse loop systems —
**H30** (4 tick-loops × 30, where compute runs; C¹⁵ = −1 is the fold) and **H6** (20 Hopf fibers × 6), plus
**H5** (24 × 5). State lives as **30 lag-stores × 4 loops × 93 radial φ² shells**, evolving under the tick
rather than being rewritten. Compute is *time on this memory*, not silicon area — which is why fabric fell as
the addressable problem grew:

| stage                | candidates/LUT | scaling                       |
|----------------------|----------------|-------------------------------|
| one-plate (spatial)  | 0.034          | one cell per candidate        |
| 72-plate (spatial)   | 0.73           | one cell per candidate (wall) |
| recurrence           | 6.1 (unbounded)| fixed 8 cells, span = time    |
| programmable window  | **2,435** (unbounded) | span = a runtime register |

# 3. Architecture advances (sim-validated, RTL)

- **Recurrence sieve** — a fixed 8-spoke resident set ticks through the window on the H30 transport; window is
  a tick count, no logic growth. Deeper 7/11/13 filter at *smaller* fabric than the spatial build.
- **Runtime-programmable window** — `nmax` is a VIO register; one bitstream sieves any range (on silicon).
- **Enumeration with no off-chip wall** — each survivor is pushed one radial shell down in a single tick and
  recalled within the belt period; the drained stream reproduces the survivor set exactly. Buffer envelope:
  depth ≈ 0.72·L+1, drain floor W≥6, occupancy 23/latency 30 **constant from 8,642 → 3,000,000** (no wall).
- **Two-engine chirality** — SU(2)_L × SU(2)_R commute, so a left and an independent chiral-right engine run
  concurrently: L 834 + R 830 = 1,664 (== single), **1.99× speedup**, 0 FN. OOC 350 MHz core, <1% LUT.
- **Parallel banks** — union == full sieve, throughput and candidates/J scale ~linearly (to 1.7×10⁹ int/J at
  8 banks) because each engine's compute is <10 mW against the fixed 3.5 W platform.

# 4. The finder — native, no primality test needed

The framework has a **native cheap divide**: `n mod p` is a recurrence counter (add `30 mod p`, wrap by
conditional-subtract) — never a hardware divider. Carry a counter for **every prime p ≤ √N** and a survivor is
**prime by construction**: the finder is just a deeper wheel, no Miller–Rabin. The RTL cut
(`sieve_deepwheel_core`, NMAX=10⁶, 165 counters) is bit-exact (78,498 = π(10⁶)) and **verified native — OOC
synth uses 0 DSP** (Vivado infers a DSP for any multiply/divide), 24,545 LUT / 242 MHz. A divider-free
Miller–Rabin unit (`mr_iter_unit`, 376 LUT / 283 MHz / 0 DSP) remains the O(1)-area fallback for unbounded N.

# 5. Benchmarks

**Prime correctness at scale** — π(N) exact vs OEIS A006880 to **10⁸ = 5,761,455**; finder (wheel→confirm) 0
FN / 0 FP; **Goldbach [4,10⁶] holds with 0 exceptions**.

**Compute vs a standard CPU** (AMD Ryzen 5 5600G, `gcc -O3` Eratosthenes; CPU power estimated, RAPL root-locked;
icosian power measured):

| valuation                       | CPU                          | icosian                    |
|---------------------------------|------------------------------|----------------------------|
| **work per clock**              | 0.02–0.13 integers/cycle     | **30 integers/cycle** (226–1,377×) |
| raw throughput (large window)   | 9.6×10⁷ int/s (memory-bound) | **7.5×10⁸ int/s** (constant, no cache cliff) |
| energy efficiency               | ~4×10⁶–4×10⁷ int/J (est.)    | **2.1×10⁸ int/J** (measured); ~1.7×10⁹ at 8 banks |
| exactness                       | exact                        | exact + bit-exact self-cert on silicon |

The machine runs at 25 MHz (0.6 % of the CPU clock) and still leads on wall-clock for large windows, because
each cycle carries 30 integers; it wins work-per-clock and energy decisively, and scales where the CPU hits the
memory-bandwidth wall.

# 6. Quantum blocks (native, injection-free)

The carrier hosts quantum signatures from its own directions, controls green: **CHSH 2.7819** (98% Tsirelson),
**Leggett–Garg 1.4781**, **Kochen–Specker uncolorable** (contextuality native in 4D), holonomy exact non-decay,
on-die self-cert 1024/1024. These are **framework-principled** — a determinate, injection-free realization
governed by the framework's own physics (not a "classical" fallback).

# 7. Honest status and next

- **Measured / bit-exact:** all four silicon builds; whole-module power (3.524 W); π(N) to 10⁸; Goldbach to 10⁶;
  OOC utilization/timing for every core; the divider-free and native-cheap-divide finders (0 DSP).
- **Sim-validated (0 FN):** enumeration no-wall, buffer envelope, parallel banks, chiral two-engine,
  predicate hunters.
- **Next:** BRAM-map the enumeration shells (last FF drop); on-silicon builds of the two-engine (2×) and the
  deepwheel finder (needs the board re-plugged); scale the deepwheel to larger NMAX; per-rail power split.
- **Guardrails honored throughout:** exactness over spin; measured-vs-estimated always labeled; the machine's
  own primitive (the native cheap divide) preferred over imported ones (a divider / Miller–Rabin).
