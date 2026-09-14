% Icosian Lattice Computer — Project Status
% Exact non-von-Neumann compute on KV260 / xck26
% 142322Z SEP 26

# 1. Executive status

The machine is an **exact, in-memory, recurrence-driven** computer whose carrier is the 120-vertex icosian
lattice (the binary icosahedral group 2I / the 600-cell). Benchmark #1 — a **wheel-30 prime sieve** — is
**built and bit-exact on real silicon** across four successive builds. The through-line of the last stretch
is a single result restated three ways: **fabric went down while the addressable compute surface went up**,
because we stopped spending one hardware cell per candidate and instead let a fixed resident set *tick
through* the carrier's dynamic memory. The latest build makes the problem size a **runtime register** — one
bitstream sieves any window with no rebuild.

Everything below is measured off the placed/routed artifacts and the on-board capture, not recited. Where a
number is an estimate (power) it is flagged as such. Every build is a correct prime pre-filter with **zero
false negatives**, and simulation ≡ silicon in every case.

Platform: KV260 / xck26-sfvc784-2LV-c, Vivado 2026.1, PL clock started over JTAG (1 MHz), results read via
on-chip debug (ILA on the fixed builds, VIO on the programmable build).

# 2. Silicon scoreboard

| build | window / size | result (bit-exact) | LUTs | LUT % | regs | BRAM | timing | power* |
|-------|---------------|--------------------|------|-------|------|------|--------|--------|
| **one-plate** | [2,122), 120 candidates | count = 30 (0x1e) | 3,531 | 3.01% | 5,436 | 4.5 | MET @25 MHz, WNS +14.07 ns | 2.511 W |
| **72-plate (spatial)** | [2,8642), 8,640 candidates | count = 2,307 / chk 0x0b42 | 11,802 | 10.08% | 23,038 | 1 | MET @24.8 MHz, +32.4 ns | 2.517 W |
| **recurrence** | [2,8642), full 2·3·5·7·11·13 | count = 1,664 / chk 0x086f | 1,413 | 1.21% | 2,152 | 1 | MET @25 MHz, WNS +13.88 ns | 2.509 W |
| **programmable window** | runtime [2,nmax), swept to 3,000,000 | 575,431 / chk 0x3512c8 | 1,232 | 1.05% | 1,663 | 0 | MET @25 MHz, WNS +12.75 ns | 2.509 W |

\* The per-build column is the Vivado vectorless estimate. It has now been **superseded by a real on-board
measurement** for the running programmable build: **3.524 W** at the SOM input (see §5). The estimate
under-counted the platform (PS + DDR) draw; the measured figure is what the energy/cost numbers below use.

The programmable build swept four windows **from one programmed bitstream, at run time**, each bit-exact to an
independent software oracle: 8,642 → 1,664; 30,002 → 5,761; 300,002 → 57,547; 3,000,002 → 575,431. Span range
**347×, zero rebuild.** It is a strict generalization of the recurrence build (reproduces its 1,664/0x086f
exactly), and the software model is proven to the same recurrence out to 6,000,002 (1,150,854 survivors, still
0 false negatives).

# 3. How the dynamic memory manifests

The carrier is not a flat register file — it is a geometry with a **measured, closed algebraic structure**,
and that structure is the memory.

**Two transverse loop systems (verified, `fiber_incidence.py`).** The tick `C = g5·q·g6` is a Coxeter element
of H4 with Coxeter number 30, so its orbits are **4 loops of 30** — the **H30 equatorial system**, where
computation runs (C¹⁵ = −I is the fold/antipode, C³⁰ = +I). Left-multiplication by g6 (order 6) gives the Hopf
fibration: **20 fibers of 6** — the **H6 system**, running at right angles. 120 = 4·30 = 20·6.

**The addressing structure is a 9-class association scheme (verified, zero violations, `assoc_scheme_test.py`).**
Sorting vertex pairs by inner product gives exactly 9 angular classes whose Bose–Mesner algebra closes with
constant intersection numbers. The valencies are the framework's **latitude ladder** `1-12-20-12-30-12-20-12-1`:
class 0 = identity, class 8 = the antipode (where the fold lives), **class 4 (valency 30) = the equator / the
30-belt** on which the tick advances. The compute grammar (fibers, loops, seams) sits as a sub-structure
inside this scheme — the memory's "address decoder" is the geometry's own latitude relations.

**The wiring grammar is a tick-invariant equitable partition (verified across all 480 valid ticks).** The 20
fibers fall into exactly three channel shapes — 2 **service loops** (a seam's local bus, flat in one loop), 6
**short bridges** (2-loop), 12 **even bridges** (3-loop) — counts 2/6/12 fixed for every tick. So when the
machine scales, the routing does not have to be rediscovered: every cross-cell channel is named by the
geometry. The **Re=0 icosidodecahedron (30 nodes)** is the perpendicular fiber that threads all four tick-loops
— the single structure that couples the four banks.

**Physical layout of state.** 120 angular positions = **30 phase (the tick belt) × 4 loops (banks)**, times
radial golden shells φ^{2s} (NS = 93 depth). That yields **30 lag-stores per loop × 4 loops × 93 shells** of
persistent, addressable state — a dynamic memory whose contents *evolve under the tick* rather than being
rewritten.

# 4. How the dynamic memory is used (and why fabric falls as compute rises)

The spatial sieve spent **one physical cell per candidate**: 120 cells for one plate, 8,640 for 72 plates. That
is why 72 plates cost 11,802 LUTs and why the next window up hit the host synth-RAM wall. The recurrence build
replaces spatial replication with **time-multiplexing on the dynamic memory**:

- **Resident set = the 8 wheel-30 spokes** (residues coprime to 30 — the only integers >5 that can be prime).
  A **fixed** 8-cell working set, held in the lag-stores.
- **TICK = the H30 equatorial transport** ("advance to the next integer"). One tick advances all eight
  carried residues by +30 (≡ +2 mod 7, +8 mod 11, +4 mod 13) — **pure recurrence, never a divide/modulo
  recompute.** The window is just the number of ticks.
- **MARK / survivor state persists in the memory lane** (a reversible OR, recalled at t ≡ 0 mod 30) instead of
  a wide combinational reduction.
- **Cross-cell aggregation rides the icosidodecahedron fiber** — the geometry's own connective tissue — which
  is also what removed the 8,640-wide combinational cone that stalled the spatial synth.

The consequence is the headline of this report:

| | candidates per LUT | scaling | one-bitstream reach |
|---|---|---|---|
| one-plate | 120 / 3,531 = 0.034 | 1 cell / candidate | 120 |
| 72-plate spatial | 8,640 / 11,802 = 0.73 | 1 cell / candidate → RAM wall | 8,640 |
| recurrence | 8,640 / 1,413 = 6.1 (and **unbounded** — window = ticks) | fixed 8 cells, span = time | any (rebuild for width) |
| programmable | 3,000,000 / 1,232 = **2,435**, unbounded | fixed 8 cells, span = **runtime register** | any window, no rebuild |

Fabric fell **11,802 → 1,413 → 1,232 LUTs** while the addressable problem size went **8,640 → unbounded**. The
compute surface is no longer the silicon area — it is *time on the dynamic memory*. Adding the deeper 7/11/13
filter (a strictly harder computation) happened **while shrinking** the fabric, because those lanes are three
small carried counters per resident cell, not per-candidate logic.

# 5. Throughput, energy, and cost — measured

Measured run clock **25 MHz**; the recurrence advances **30 integers per cycle** (one wheel-turn), one tick per
clock. **Power is now a real measurement, not an estimate:** the KV260 SOM carries a TI **INA260** power
monitor (I²C addr 0x40, mfr "TI"/die 0x2270) on the 5 V module input. Read directly from U-Boot over the PS
console while the sieve bitstream was loaded: **V = 5.065 V, I = 696 mA, P = 3.524 W** (mean of 5 samples,
stable to ±10 mW = the INA's 10 mW LSB). This is the **whole compute-module power** (PS + DDR + PL). It runs
*higher* than the earlier 2.509 W Vivado estimate because that estimate under-modeled the always-on PS/DDR;
all figures below use the measured 3.524 W.

**Candidates per second** (integers scanned):
- at the measured 25 MHz: 30 × 25×10⁶ = **7.50×10⁸ integers/s**
- at the ~38 MHz fmax headroom: 30 × 38×10⁶ = **1.14×10⁹ integers/s**
- useful **survivors** emitted (full wheel keeps 19.2%): ≈ **1.44×10⁸ survivors/s** at 25 MHz

**Candidates per joule** (÷ measured 3.524 W):
- **≈ 2.13×10⁸ integers/J** at 25 MHz (≈ 3.24×10⁸/J at 38 MHz)
- ≈ 4.09×10⁷ survivors/J
- energy per integer ≈ **4.70×10⁻⁹ J**
- **The measurement cuts our way structurally:** 3.524 W is almost entirely PS + DDR (always-on platform), not
  the ~1% compute fabric — the loaded-idle draw and the running draw are indistinguishable at the 10 mW INA
  resolution, i.e. the sieve's own dynamic power is **below ~10 mW against a 3.5 W platform**. So the same
  ~3.5 W would carry many parallel engines nearly for free (this is the parallel-banks argument in §6): the
  candidates/J figure is bounded by platform overhead, and rises almost linearly as compute is added.

**Work per dollar** — two honest framings (KV260 list ≈ **$249**; electricity assumed **$0.15/kWh**):
- **Energy cost:** 1 kWh = 3.6×10⁶ J → 2.13×10⁸ integers/J × 3.6×10⁶ = **7.66×10¹⁴ integers/kWh** →
  **≈ 5.1×10¹⁵ integers per dollar** of electricity. (≈ $2.0×10⁻¹⁶ per integer.)
- **Capital, amortized:** one board scans 7.50×10⁸ integers/s continuously → **2.37×10¹⁶ integers/year**;
  energy for a full year ≈ 30.9 kWh ≈ **$4.63**. Year-one work-per-dollar (board + energy) ≈ 2.37×10¹⁶ / $253.6
  ≈ **9.3×10¹³ integers per dollar**, rising toward the ~5.1×10¹⁵/$ energy asymptote as the one-time board cost
  amortizes over subsequent years.

**Honest framing (enforced).** This is an **architecture demonstrator** — exact, in-memory, recurrence-driven,
self-checked against an independent primality oracle. The load-bearing metrics are *exactness* (0 false
negatives, sim ≡ silicon) and *measured energy per candidate*. What is now measured: whole-module power
(3.524 W, INA260). What is still **not** taken: a per-rail split isolating PL-only power (the compute is below
the INA's resolution against the platform, so this needs a finer shunt or the PMBus rails), and a tuned-CPU
baseline — so **no head-to-head speedup claim** is made here. The candidates/J and $/candidate above are
measured-power × clock-derived throughput × stated unit prices.

# 6. Where we are and what's next

**Done and pushed (GitHub, bit-exact on silicon):** one-plate, 72-plate spatial, recurrence (2·3·5·7·11·13),
and runtime-programmable window. Explainers: `SIEVE72_ON_SILICON.md`, `RECURRENCE_SIEVE_ON_SILICON.md`,
`PROGRAMMABLE_WINDOW_ON_SILICON.md`. Dynamic-memory grammar: `coresident/analysis/fiber_loop_incidence_grammar.md`.

**Next levers (not built), in recommended order:**
1. **Parallel banks** — at ~1% LUT the fabric has room for dozens of independent engines (and the 4 tick-loops
   + the icosidodecahedron fiber give a native 4-bank layout). This raises candidates/s and candidates/J
   roughly linearly with almost no per-engine overhead.
2. **Deeper wheel (17, 19, 23, …)** — a few more carried counters per resident cell tighten the filter (higher
   yield, bigger reduction to the downstream test) while staying at 8 cells.
3. **On-chip primality stage** — a Miller–Rabin unit after the pre-filter turns the sieve into a full finder.
4. **Measured power — done** (INA260 @0x40, 3.524 W whole-module; §5). Remaining: a **per-rail split** to
   isolate PL-only compute power (currently below the INA's 10 mW resolution against the 3.5 W platform) via
   the SOM PMBus rails or a finer shunt — this is what would turn the conservative whole-module candidates/J
   into the true compute-only figure.

# 7. Reproduce

```
source <vivado>/settings64.sh ; cd silicon
vivado -mode batch -notrace -source scripts/sieve_recur_prog_build.tcl     # build (VIO, small, fast)
xsdb scripts/bringup.tcl                                                   # PL clock
BITF=$PWD/bitstream/sieve_recur_prog.bit LTXF=$PWD/bitstream/sieve_recur_prog.ltx \
  WINDOWS="8642 30002 300002 3000002" \
  vivado -mode batch -notrace -source scripts/sieve_recur_prog_sweep.tcl   # program once, sweep at runtime
```

Silicon capture: `silicon/rtl/sieve_recur_prog_sweep_silicon.csv`. Software oracle cross-check reproduces
every window exactly.
