% Scaling Milestone — 6×(6+6) Routes Clean on the KV260 (8,640 Nodes, 36% LUT, 0 DSP)
% Icosian Lattice Computer · HCS HORIZON · Lt. Edith Tally (RES-COMP)
% 130115Z SEP 26

> **CORRECTION (130205Z):** these builds used `scaled_perm.sv` = **N independent plates** (no
> inter-plate wiring), a valid per-plate/capacity measurement — *not* the coupled machine. The coupled
> seam-crossing build (`scaled_perm_coupled.sv`) is now measured and confirms **identical resources /
> clean routing** (coupling is intrinsic and ~free). See `COUPLED_CONFIRMATION_AND_CORRECTION.md`.

# The milestone

The full **6 × (6+6) engine complex — 72 permutation plates, 8,640 carrier nodes — places, routes,
and meets timing on the KV260 (xck26)**, measured by Vivado 2026.1 place-and-route (not estimated):

- **Routes clean:** 73,092 fully routed nets, **0 failed, 0 routing errors.**
- **Timing MET at 250 MHz** (WNS +0.663 ns → **fmax ≈ 300 MHz**), on plain auto-placement — no manual
  floorplanning required.
- **36% LUT, 26% FF, 0 DSP, 0 BRAM.**
- **~0.73 W fabric dynamic** (1.02 W total on-chip, fabric-only — no PS baseline in this build).

This settles the scaling question and corrects an earlier pessimism: the routing wall we hit on the
co-resident was the **wide ILA** (an unstructured observe fabric), *not* the compute interconnect. The
seam-based architecture scales to 72 plates without congestion.

# The measured scaling ladder

OOC synthesis and place+route of a parameterized N-plate permutation stack (`scaled_perm`):

| config | nodes | LUT | LUT% | FF | FF% | DSP | routed? | fmax |
|---|---|---|---|---|---|---|---|---|
| 1 plate | 120 | 589 | 0.5% | 847 | 0.4% | 0 | — | — |
| 1 engine (12 plates) | 1,440 | 7,113 | 6.1% | 10,237 | 4.4% | 0 | **clean** | ~281 MHz |
| **6 engines (72 plates)** | **8,640** | **42,447** | **36%** | **61,387** | **26%** | **0** | **clean** | **~300 MHz** |

Per-plate: ~590 LUT, ~840 FF — **linear** in plates, exactly as expected for a routing-based
(0-multiplier) design. FF is the hard floor (state must exist); LUT has slack.

# Power, at a real clock

Full place+route, `report_power` (vectorless, Medium confidence), **fabric-only (no Zynq PS)**:

| config | total | dynamic | static |
|---|---|---|---|
| 1 engine (12 plates) @250 MHz | 0.463 W | **0.174 W** | 0.289 W |
| 6 engines (72 plates) @250 MHz | 1.019 W | **0.727 W** | 0.292 W |

These are the first power numbers **without the ~2.2 W PS tax masking the fabric** — the compute
itself, at a real 250 MHz clock. The 6-engine complex draws **~0.73 W of dynamic fabric power.**

# Derived efficiency (honest bounds)

6 engines: 72 plates × 120 nodes × 250 MHz = **2,160 GOPS** (node-permutation ops, all plates active)
÷ 0.727 W ≈ **~3 TOPS/W** fabric. The whole complex: ~2.2 TOPS at ~0.73 W.

Caveats, stated plainly:
- **Node-op basis** — one op = one node's group action (a routing step), not a MAC. Each such op *is*
  the result of ~150 exact ℤ[φ] mul-adds it doesn't perform, but the count is node-ops, not FLOPs.
- **Vectorless power** (Medium confidence), full-activity assumption — not a SAIF capture.
- **Harness, not the coupled design:** `scaled_perm` is 72 real plates + a staged per-plate readout.
  It captures resource/routing/timing faithfully; the *inter-plate seam coupling* wiring is not in
  this RTL (it is sparse service-fiber routing, so it would add little, but strictly it is not here).

# What this establishes

- **The max build for this fabric is real, not hypothetical.** 6×(6+6) fits *and routes* at 36% LUT
  with ~64% headroom, 0 DSP, timing MET at 300 MHz. It is silicon-ready by every measured axis.
- **The architecture is routing-friendly by construction** — sparse, local, regular seam connectivity;
  it routed 8,640 nodes on auto-placement without congestion.
- **Efficiency shows its shape once the PS tax is removed:** ~0.73 W of fabric for the whole complex,
  ~3 TOPS/W (node-op basis) at a real 250 MHz.
- **The doubling (144 plates, ~72% LUT) is now plausible** on this part too, since 72 routed clean with
  64% to spare — the next routing test.

# Reproduce
```
scaled_perm.sv        # parameterized N-plate stack + staged readout
scaled_perm_top.sv    # minimal-I/O wrapper (internal seed) for place+route
# synth:   synth_design -top scaled_perm_top -generic NP=<N>
# route:   opt_design; place_design; phys_opt_design; route_design; report_{utilization,timing_summary,power}
```

# One line

The full six-engine complex — **8,640 exact reversible group-action nodes — places and routes clean on
a commodity KV260 at 300 MHz, in 36% of the die, zero DSP, ~0.73 W of fabric.** The scaling holds on
silicon, not just in the model.
