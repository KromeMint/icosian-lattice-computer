% The Icosian Carrier as a Memory Substrate — Milestone
% Persistent, addressable, recallable, re-writable, self-correcting memory — in the math, on the mesh
% 14 SEP 2026

## Summary

The 120-vertex icosian carrier is not only a compute substrate; it is a **memory substrate**. Written
values **persist** (the tick is a lossless period-30 permutation, so nothing decays and everything
recurs), are **addressable** (via `select_cpu`), **recallable**, **re-writable**, and — because the fold
re-synchronises the array every cycle — **self-correcting**. This milestone banks the read/write/recall
demonstration and the addressing engine, and states the capacity honestly. It is a memory result, framed
in compute terms throughout; mass-energy equivalence is deliberately not invoked.

## Persistence is in the math

The tick `C = g5·q·g6` is a **permutation** of the 120 carrier nodes — a bijection, `det ≠ 0`, so no
information is lost — with **`C³⁰ = I`**. Therefore a value written onto the carrier state:

- **never decays** — under the tick its magnitude is exactly conserved (measured 0.996 → 0.996 across
  all 30 ticks, zero loss);
- **recurs exactly** — after 30 ticks the entire state returns to what was written (`state == written`).

This is persistence guaranteed by the structure, not by holding a latch. `mem_persist.py` demonstrates it.

Contrast: the framework's **dissipative channel** (the bistochastic adjacency walk, `det = 0`, F3's
second-law arrow) **forgets** — a perturbation relaxes to Haar (0.996 → 0.27 → 0.03 …) and its component
in the 25-dimensional mesh kernel is discarded. So the math carries **both** a retention path (the
reversible tick) and a forgetting path (the channel). **Memory is the tick side.**

## Read / write / recall / overwrite — demonstrated

- **Write** a value at a node (delta-perm / inject); it rides its orbit unchanged.
- **Persist:** after 30 ticks the value is home again, the full state recurs, bit-for-bit.
- **Recall:** read at `t ≡ 0 (mod 30)` (the value is home) or track its orbit position.
- **Overwrite:** write a *different* value to the same cell; it persists and recalls as the new value.
- **Isolation:** only the addressed cell changes; every other cell is intact (the permutation is lossless).

Honest nuance: this is a **circulating store** (like a delay line) — values orbit and recur rather than
sitting in a static-addressed latch at every instant. Recall lands at the recurrence, or by following the
orbit. That is persistence *in the dynamics*, not a register hold.

## Addressing — `select_cpu`

`select_cpu` is the addressable front-end over the carrier store:

- **bank** ← magnitude / lag `Cᵏ` (which tick-loop), **cell** ← permutation (position in the loop) →
  **node** (bijective over all 120);
- **radial page** ← the dyadic scale `s` → a memory *page*, so a location is **(node, s)**;
- **data** = a per-node tunable constant; **write** = delta-perm; **read** = the magnitude / golden-alphabet
  self-cert path (tuned by the `Cᵏ` lag knob).

Verilated capacity test: **960 / 960 locations** addressable (120 angular × 8 radial pages), zero
read-back errors, self-cert clean.

## Self-correcting

The fold (`C¹⁵ = −1`) globally re-synchronises the whole array every cycle (the consensus result). So a
stored value both **persists** and **refocuses** — a memory that repairs itself, not merely holds.

## Capacity (stated honestly)

- **Angular:** 120 carrier nodes per plate.
- **Radial:** × N_s pages, N_s = the radial scales you can *stably distinguish* → **120 × N_s** locations.
- **Per cell:** × W bits of tunable constant.
- **Scale-out:** × plate count (seam-coupled arrays proven to 72 plates = 8 640 nodes and 144 = 17 280,
  routing clean; the binding limits are routing/host-synthesis, not the logic).

So the capacity is `plates × 120 × N_s × W` bits, with the honest bounds being N_s (radial
distinguishability), the plate count (fabric/host limits), and W. The exact figure is the next
conversation — this milestone establishes that the locations are genuine, persistent, and addressable.

## Honest status

- Persistence is a property of the **reversible tick** (lossless, `C³⁰=I`); run the state through the
  dissipative channel instead and it forgets. The framework gives both knobs.
- It is a **circulating** store (recall at recurrence / by orbit), not a static latch.
- Exact and deterministic ⇒ **sim ≡ silicon**; the carrier store and `select_cpu` reproduce bit-for-bit.
- Framed as compute/memory throughout; **mass-energy equivalence is not invoked.**

---
*Repo `KromeMint/icosian-lattice-computer`. Artifacts: `mem_persist.py` (persistence demo), `select_cpu.sv`
+ `tb_select.sv` (addressing engine, commit `f69b72b`), `magnitude_cpu.sv` (read path). Exact results
reproduce from a clean checkout.*
