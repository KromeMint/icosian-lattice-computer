% Icosian Lattice Computer — Phase 6: The Memory Substrate
% Phase completion report
% 14 SEP 2026

## Phase goal

Establish that the icosian carrier is not only an exact compute substrate but a **memory substrate** —
a persistent, addressable, recallable, re-writable, self-correcting store held *in the geometry*, and
account honestly for its capacity and its relationship to physical block RAM.

## Status: COMPLETE (engines built / sim-verified; one integration step named)

Phase 6 follows Phase 5 (Semantic Bridge Closes). All results are exact and deterministic, so
simulation is bit-identical to silicon.

## Delivered

1. **Persistence proven in the math.** The tick `C` is a lossless permutation with `C³⁰ = I`; a written
   value recurs exactly every 30 ticks with zero decay (0.996 → 0.996, full-state == written). The
   dissipative channel (bistochastic, det = 0) is the contrasting *forgetting* path. `mem_persist.py`.
2. **`magnitude_cpu`** — the native Born/magnitude engine (5th carrier view): exact golden overlap,
   tunable by lag, two self-certs (norm ≡ 1; alphabet membership). The square law `cos²θ` falls out.
3. **`select_cpu`** — addressable tunable-constant mesh: bank ← magnitude/lag, cell ← permutation,
   radial page ← `s`; capacity **120 × N_s**, verilated at N_s = 93 (int64 golden ladder): **11,160
   locations/plate, 0 read-back errors, self-cert clean**.
4. **`memory_top`** — integrated store (carrier word-store circulated by C + select addressing +
   magnitude self-cert). Verilated **write → circulate 30 → recall**, bit-exact.
5. **Large / complex payload proof** — a full 120-word × 32-bit image with an embedded 65-char ASCII
   message, circulated **3 full periods (90 ticks)**, recalled bit-exact (0 errors), message decoded
   intact: *"ICOSIAN MEMORY LIVES IN THE GEOMETRY AND PERSISTS THROUGH THE FOLD"*.
6. **`tick_cpu`** — the memory controller: STEP / LAG / INJECT (write) / READ (recall) + control flow;
   sim-verified (fold, identity, injection) and bit-exact in the four-CPU co-resident complex.

## Capacity (honest accounting)

Reach = storage (WHERE = WHAT): the address is the value's own geometric identity.

- Per plate: **120 angular × N_s radial × 30 tick-phases** (N_s = 24 / 47 / 93 at 16 / 32 / 64-bit).
- Per plate (120 nodes): ~1.7 kbit directly held, ~25 kbit radial trajectory. Scale-out on one KV260:
  72 plates (36 up + 36 down) = 8,640 nodes (~121 kbit / ~1.8 Mbit); 144 plates (doubling) = 17,280
  nodes (~240 kbit / ~3.6 Mbit); addressing reach ~10⁹–10¹¹; distinguishable configurations ~2^(large).
- **BRAM is not the ceiling.** Persistence is the lossless tick (no cell consumed to keep a value
  alive); the address is the value's identity (no decode/cell spent); the reachable configuration
  space is bounded by golden precision (N_s), the group order (120/plate), the tick period (30), plate
  count, and readout bandwidth — not by the part's ~26 Mbit BRAM. Honest caveat: the live working set
  is the physical carrier registers, and a forced flat classical materialisation would be
  BRAM-bounded — but that is not the native geometric mode.

## Verification

- `verilator` sims: `magnitude_cpu`, `select_cpu` (11,160/11,160), `memory_top` (bit-exact recall),
  `memory_top` big (120×32-bit + message, 3 periods, 0 errors).
- Persistence / forgetting contrast and the radial-ladder depth measured from the exact carrier.
- Repo reproduces from a clean clone (all analysis scripts + sims); CI green.
- Commits: `magnitude_cpu`+square-law `e9292e9`; `select_cpu` `f69b72b`/int64 `abfa0c9`; memory-substrate
  milestone `a596a3f`; `memory_top` `4d0b541`; big-payload `467ee1c`.

## Honest edges

- Persistence is the reversible tick's property (the channel forgets); a **circulating** store.
- Radial shells past the seam toggle are golden dilations off the unit carrier (exact, distinguishable,
  word-scalable) — radial excursions, not extra group points.
- The individual engines are built/sim-verified; a **single unified co-resident memory top** and an
  on-silicon run remain to assemble (no missing piece — same carrier, LUT headroom proven).
- Compute/memory framing throughout; mass-energy equivalence not invoked.

## Looking ahead (to Phase 7)

1. Assemble and run the **unified co-resident memory top** on silicon (board up).
2. **Pin N_s on fabric** — the empirical count of stably-separable golden radial shells at the working
   word width (the capacity's real lever).
3. **Content-addressable recall by (magnitude, lag)** — retrieval by geometric signature.
4. **Scale-out** — seam-coupled plates (proven to 144) across boards, linear; a per-scale serial ID.
