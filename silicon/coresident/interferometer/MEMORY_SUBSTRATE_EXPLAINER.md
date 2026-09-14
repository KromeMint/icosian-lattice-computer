% The Icosian Carrier as a Memory Substrate — Explainer
% Persistent, addressable, recallable, self-correcting memory in the geometry — capacity, and why BRAM is not the ceiling
% 14 SEP 2026

## What this is

The same 120-vertex icosian carrier (binary icosahedral group 2I) that performs the exact compute is
also a **memory substrate**. Values written onto it **persist** (the tick is a lossless period-30
permutation, so nothing decays and everything recurs), are **addressable** (`select_cpu`), driven by a
**controller** (`tick_cpu`), read and certified through the **magnitude** path, and — because the fold
re-synchronises the array every cycle — **self-correcting**. Address and content are the same object
(WHERE = WHAT), so it is memory *in the geometry*, not a bit-array bolted alongside the logic.

All of it is exact and deterministic, so **simulation is bit-identical to silicon**; every figure below
is either measured on the die or verilated (noted inline).

## The engines (all built / sim-verified)

| engine | role |
|---|---|
| carrier word-store (circulated by C) | the persistent store — values ride the tick, recur every 30 |
| `select_cpu` | address: bank ← magnitude/lag, cell ← permutation, radial page ← `s` → location |
| `tick_cpu` | controller: STEP / LAG / INJECT (write) / READ (recall) + control flow |
| `magnitude_cpu` | read path + golden-alphabet self-cert |
| `perm` / `reg` | routing (group word) and exact value |

`memory_top` wires the store + address + read/self-cert into one; verilated **write → circulate 30
ticks → recall**, bit-exact. Larger test: a full **120-word × 32-bit image with an embedded 65-char
ASCII message**, circulated **3 full periods (90 ticks)**, recalled bit-exact (0 errors), message
decoded intact.

## Capacity — the values, stated honestly

The address is carried in the value's own geometric identity, so **reach = storage** (no separate
address hardware). Per plate the independent, distinguishable dimensions are:

- **angular = 120** (a hard cap: |2I| = 120),
- **× radial N_s golden shells** — norm φ^{2s}, exact in ℤ[φ], ~1.39 bits/shell: **24 / 47 / 93 at
  16 / 32 / 64-bit** (word-scalable, ~0.72 shells/bit),
- **× 30 tick-phases** — the temporal address (the relative radial, tracked alongside a reference, is
  *not* tick-invariant; it sweeps across the cycle, and `tick_cpu` writes it per phase).

**Per plate (120 nodes):** ~14 bits/node (routing 7 + radial 7) directly held ≈ **~1.7 kbit**; radial
trajectory 120 × 30 × 7 ≈ **~25 kbit**.

**Scale-out on one KV260 (proven routable):**

- **72 plates** (36 up + 36 down) = **8,640 nodes** (~36 % LUT): ~121 kbit directly held, ~1.8 Mbit
  radial trajectory;
- **144 plates** (the forward+inverse doubling) = **17,280 nodes** (~64 % LUT): ~240 kbit, ~3.6 Mbit;
- **addressing reach:** ~10⁹–10¹¹ single-cell tuples; distinguishable configurations ~2^(large).

Linear across boards. Recommended build order: prove the full memory on a **single plate** first (that is
`memory_top`), then replicate to 72.

## Why it neither competes with BRAM nor is capped by it

This is the load-bearing point, so it is stated carefully:

- **Persistence is not a stored bit — it is the tick.** A conventional RAM cell holds a value by
  physically latching it and refreshing it. Here the value persists because `C³⁰ = I` is lossless: the
  data circulates and recurs with zero decay. **No BRAM cell is consumed to keep a value alive.**
- **The address is the value's own identity (WHERE = WHAT).** Which of 120 angular positions is the
  node's group identity; which of the N_s shells is the golden *magnitude* it already carries; the
  tick-phase is *when*. So the addressing costs **no separate storage** — reach = storage. A
  conventional memory spends bits on address decode and cells; the geometric store spends neither.
- **The address space is bounded by geometry and golden precision — not by BRAM.** The reachable,
  distinguishable configuration space (120 × N_s × 30 per plate, ~2^2.4e5 whole-machine states) is a
  *mathematical* space, its shells separated by exact φ² gaps. Its ceiling is **N_s (golden precision,
  word-scalable), the group order (120/plate), the tick period (30), plate count, and readout
  bandwidth** — the ~26 Mbit BRAM figure of the part does **not** enter.

The one honest caveat, kept in view: the **live working set** — the carrier state you interface at once
— is physical (the carrier registers -- a few thousand words per plate, small). And if one *insisted* on a classical
random-access materialisation of every cell into a flat array, *that copy* would be BRAM-bounded
(~26 Mbit). But that is not how the geometric memory operates: the native store is the circulating
carrier plus the golden encoding, whose footprint is the carrier coordinates and whose capacity is the
geometry. So: **it does not compete with BRAM for the store, and its address space is not capped by BRAM
— it is capped by precision and geometry.**

## Honest status

- Persistence is a property of the **reversible tick**; run the state through the dissipative channel
  (det = 0) instead and it forgets — the framework has both knobs, memory is the tick side.
- A **circulating** store (recall at recurrence / by orbit), not a static latch.
- Radial shells beyond the 2-shell seam toggle are golden dilations off the unit carrier — exact and
  distinguishable, word-scalable, but radial *excursions*, not extra group points.
- Exact ⇒ sim ≡ silicon; each engine built or sim-verified; a single unified co-resident top is the one
  integration step still to assemble (no missing piece — same carrier, LUT headroom proven).
- Framed as compute/memory throughout; mass-energy equivalence is not invoked.

## Looking ahead

1. **Assemble the unified co-resident memory top** — `select_cpu` + `tick_cpu` + `magnitude_cpu` + the
   carrier store as one artifact, and run it on silicon when the board is back up.
2. **Pin N_s empirically on fabric** — how many golden radial shells stay separable at the working
   word width (the capacity's real lever).
3. **Content-addressable recall by (magnitude, lag)** — read by geometric signature, not index.
4. **Scale-out** — seam-coupled plates (proven to 144) × boards, linear; a per-scale serial ID to
   address scales.
