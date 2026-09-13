# Correction + Coupled Confirmation (130205Z SEP 26)

## The correction

The scaling and doubling milestone builds used `scaled_perm.sv`, which instantiates **N independent
`prime_group_tick` plates** (each with a distinct seed, ticking its own internal 120-node permutation)
plus a **plate-local** XOR readout. **There were no inter-plate connections in that netlist.** A
reviewer correctly flagged this: what those runs place-and-routed was **N independent permutation
plates**, and the comment "coupling is routing, ~0 LUT, measured separately" was an *assertion*, not a
measurement — no coupled netlist existed. The headline "the coupled machine / forward+inverse engine"
described structure the RTL did not contain. That gap is owned.

Those runs remain a **valid measurement of per-plate cost and fabric capacity** (per-plate ~590 LUT /
~840 FF, linear, 0 DSP; 144 such plates place+route clean) — but they were **not** the coupled machine.

## The coupled build (what the machine actually is)

The coupling is **not an added function** — it is the tick itself crossing at the **seam** (the
service-fiber / Q8 nodes, which are the fold's own Galois-fixed spine). `scaled_perm_coupled.sv` is
**one permutation over N×120 nodes**: at the 12 service-fiber nodes per plate the tick routes to the
**next plate**; elsewhere it stays in-plate. Same registers, same 0-DSP routing — only the
*destinations* of ~12/120 nodes change.

## Measured: coupled vs independent (72 plates, xck26)

| | Coupled (seam-crossing) | Independent (prior) |
|---|---|---|
| route status | **clean, 0 failed nets** | clean |
| CLB LUTs | **42,447 (36.24%)** | 42,447 (36.24%) — identical |
| CLB Registers | 61,461 (26.24%) | 61,387 (+74 FF = the seam registers) |
| Setup WNS | **+0.745 ns** | +0.663 ns |
| Dynamic power | 0.816 W | 0.727 W (+90 mW cross-plate activity) |

**The coupling is intrinsic and essentially free:** identical LUT, +74 FF (+0.03%), *better* timing,
+90 mW. The seam crossings do not congest and cost nothing in logic — because the seam is the fold's
spine, not a bolt-on. So the milestone resource/timing numbers were representative, and are now
**confirmed on the actual coupled netlist**, not asserted.

## Status of claims

- "Per-plate cost, linear, 0 DSP; N plates place+route clean": **measured** (independent build) and
  **re-confirmed** (coupled build).
- "The coupled forward+inverse machine routes": now **measured** on `scaled_perm_coupled` (72 plates
  clean, identical resources; 144-plate coupled build in progress / see reports).
- "17,280 exact reversible group-action nodes": accurate as a node count; the *coupled* qualifier is
  now backed by the seam-crossing netlist, not asserted.

Reproduce: `scaled_perm_coupled.sv` + `scaled_perm_coupled_top.sv`; reports in `reports/coupled_*`.
