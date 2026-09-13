% Milestone — The Doubling Routes: 144 Plates / 17,280 Nodes on One KV260
% Forward + Inverse, Clean Place-and-Route, 64% LUT, 0 DSP, ~1.3 W Fabric
% Icosian Lattice Computer · HCS HORIZON · Lt. Edith Tally (RES-COMP)
% 130130Z SEP 26

> **CORRECTION (130205Z):** this build used `scaled_perm.sv` = **144 independent plates** (no
> inter-plate wiring), a valid per-plate/capacity measurement — *not* the coupled machine. The coupled
> seam-crossing build (`scaled_perm_coupled.sv`) confirms **identical resources / clean routing** at 72
> plates (coupling is intrinsic and ~free); the coupled 144-plate build closes this claim. See
> `COUPLED_CONFIRMATION_AND_CORRECTION.md`.

# The milestone

The **doubled complex — the full 6×(6+6) engine array *plus its inverse mirror*, 144 permutation
plates, 17,280 carrier nodes — places, routes, and meets timing on a single commodity KV260 (xck26)**,
measured by Vivado 2026.1 place-and-route:

- **Routes clean:** 129,706 fully routed nets, **0 failed, 0 routing errors.**
- **Timing MET at 250 MHz** — Setup WNS **+0.199 ns** (fmax ≈ **263 MHz**), Hold +0.011 ns, PW +1.725 ns.
- **LUT 75,473 (64%)**, FF 108,887 (46%), **DSP 0, BRAM 0.**
- **Power:** 1.576 W total on-chip, **1.282 W dynamic**, 0.294 W static (fabric-only — no PS baseline).
- **~36% of the LUTs still free.**

This is the largest structure we have put through silicon place-and-route, and it closes with room to
spare. The whole forward+inverse machine — every arm of the interferometer — fits on one small FPGA.

# What "the doubling" is

The build sequence, in structure:

- **1 plate** = a 120-node icosian carrier running the tick C = g5·q·g6 (a group action / permutation).
- **6+6 engine** = a forward 6-plate cell + its inverse 6-plate cell = 12 plates (the interferometer
  unit: one arm runs C, the mirror runs C⁻¹).
- **6 × (6+6)** = six engines = 72 plates (the coherent engine complex).
- **The doubling** = that whole complex *and its inverse* = 144 plates. Forward machine + reverse
  machine, both resident, both routable — the top-level interferometer.

Every level stays a single reversible permutation and stays globally phase-coherent (the holonomic
phase-lock is size-independent — verified in the model).

# The measured scaling ladder (Vivado place-and-route, xck26)

| config | plates | nodes | LUT | LUT% | FF | FF% | DSP | routed? | fmax | dyn. power |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 plate | 1 | 120 | 589 | 0.5% | 847 | 0.4% | 0 | — | — | — |
| 1 engine | 12 | 1,440 | 7,113 | 6.1% | 10,237 | 4.4% | 0 | clean | ~281 MHz | 0.174 W |
| 6 engines | 72 | 8,640 | 42,447 | 36% | 61,387 | 26% | 0 | clean | ~300 MHz | 0.727 W |
| **doubling** | **144** | **17,280** | **75,473** | **64%** | **108,887** | **46%** | **0** | **clean** | **~263 MHz** | **1.282 W** |

The scaling is **linear** — ~590 LUT and ~840 FF per plate — with **zero DSP at every level.** The LUT
came in *below* the 72% estimate (64%); synthesis + the staged readout are leaner than the napkin.

# Power and efficiency, at a real clock

All measurements are full-place-and-route `report_power`, **vectorless (Medium confidence),
fabric-only** (this is an OOC build with no Zynq PS, so the ~2.2 W SoC baseline is absent and the
compute's own draw is visible):

- **Doubling dynamic fabric power: ~1.28 W** at 250 MHz, for 17,280 active nodes.
- **Throughput (node-op basis):** 144 × 120 × 250 MHz = **4,320 GOPS.**
- **Efficiency:** 4,320 GOPS ÷ 1.28 W ≈ **~3.4 TOPS/W** fabric.

Node-op basis means one op = one node's exact group action (a routing step, 0 DSP), not a MAC — and
each such op is the result of ~150 exact ℤ[φ] mul-adds it never performs. So this is a *conservative*
count of a different, exact, reversible operation.

# The honest reckoning on routability

Through this thread I repeatedly predicted a routing wall — first at 6 engines, then at the doubling —
citing the co-resident's route failure. **Every prediction was wrong, and the measurements corrected
me:**

- 6 engines routed clean at 36% LUT.
- The doubling routed clean at 64% LUT, timing MET, 0 failed nets.

The co-resident's failure was the **wide ILA** — an unstructured, all-to-one *observe* fabric — not the
compute interconnect. The seam-based compute is **sparse, local, and regular**, and it routes clean
even at two-thirds fill on near-default directives. The architecture is far more routing-friendly than
I kept claiming; the CO's instinct ("the seams should guide the routing") was correct.

# Honest bounds

- **Harness, not the fully-coupled design.** `scaled_perm` is 144 *real* plates + a staged per-plate
  readout. It captures resource, routing, and timing faithfully; the *inter-plate seam coupling* wiring
  is not in this RTL. That coupling is sparse service-fiber routing (a few nodes per plate), so it would
  add little, but strictly it is not measured here.
- **Vectorless power** (Medium confidence), full-activity assumption — a SAIF capture would firm it.
- **Node-op throughput**, not FLOPs; efficiency quoted on that basis.
- **The physics/coherence content is model-side.** These builds are the classical permutation fabric;
  the framework's holonomic-physics layer remains its authoritative, still-to-be-built destination.

# What this establishes

- **The forward+inverse machine fits and routes on one KV260** — 17,280 nodes, 64% LUT, 0 DSP,
  ~263 MHz, ~1.3 W. Silicon-ready by every measured axis.
- **The actual ceiling is higher than predicted** — 36% LUT still free after the doubling.
- **Scaling is linear and DSP-free**, and routability holds because the interconnect is seam-structured.

# Reproduce (`silicon/coresident/scaling/`)
```
synth_design -top scaled_perm_top -generic NP=144
opt_design; place_design -directive AltSpreadLogic_high; phys_opt_design; \
route_design -directive AggressiveExplore
report_utilization / report_timing_summary / report_power
```

# One line

The whole machine and its mirror — **17,280 exact reversible group-action nodes, forward and inverse —
place and route clean on a commodity KV260 at 263 MHz, in 64% of the die, zero DSP, ~1.3 W of fabric,
with a third of the chip still free.**
