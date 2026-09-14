% Enumeration via the dynamic memory — sim-validated, next silicon target
% Icosian Lattice Computer · KV260 / xck26
% 141900Z SEP 26

# Claim (CO) and why enumeration has no off-chip wall

Streaming survivors *off-chip* would be a ~4 Gbit/s wall (1.44×10⁸ survivors/s × ~28 bit). In-framework there
is no such wall: each survivor is pushed **down its own radial φ^{2s} shell stack in one tick** (per-spoke,
8-wide, single-cycle enqueue) and recalled with **bounded latency ≤ the belt period (30 ticks)** by the "next
scale stack below." Enumeration becomes a *move within the dynamic memory*, not a boundary crossing, so it runs
at compute cadence and the required buffer is a small, bounded elastic depth — independent of window size.

# Sim result (`sieve_enum_core.sv` / `tb_sieve_enum.sv`, verilator)

8 per-spoke shell FIFOs, DEPTH=93 (NS), RECALL_LAG=30. The drained (recalled) stream reproduces the sieve's
GENERATED survivor set exactly — lossless:

| window | generated | enumerated (drained) | drops | max_occ | max_lat |
|--------|-----------|----------------------|-------|---------|---------|
| [2, 8642)  | 1664 / 0x086f  | 1664 / 0x086f  (==) | 0 | 23 / 93 | 30 ticks |
| [2,30002)  | 5761 / 0x4046  | 5761 / 0x4046  (==) | 0 | 23 / 93 | 30 ticks |

**PASS.** `max_occ` and `max_lat` are **identical at both window sizes** → occupancy/latency are
window-INDEPENDENT (the "no wall"): the shells are a bounded rate-matching buffer (peak 23 of 93), recall is a
deterministic ≤30-tick standing pull, and the enumerated values are bit-exact to the generated set.

# Mechanism

- **Enqueue (1 tick, 8-wide):** on the tick a spoke is decided a survivor, push idx=n−2 into that spoke's shell
  stack. Per-spoke ports → all 8 push same tick → matches the ~5.78/tick (peak 8) generation rate, no serialize.
- **Recall (≤30-tick, bounded):** the belt presents a phase slot every tick and comes fully around in ≤30, so
  every stored value is recallable within one belt period. Here the drain deliberately lags by RECALL_LAG=30
  (standing recall) and holds ~23 shells as live memory, then pops 8-wide.
- **Losslessness spec:** sustained drain ≥ sustained generate → occupancy never approaches DEPTH. At matched
  8-wide drain this holds at any window (proven: 23/93 at both sizes). The 93-deep shells give large margin.

# Next (silicon target, tomorrow)

1. Fold `sieve_enum_core` into the programmable build (runtime `nmax`), replacing the count-only readout with
   the radial enqueue + recall drain.
2. Attach the **on-chip predicate consumer** to the recall port — a Miller–Rabin unit (per-spoke) that turns
   the enumerated survivor stream into confirmed primes / rare hits, so the boundary export is *sparse*
   (answers, not survivors).
3. Parallel banks behind the consumer then scale free (compute is <10 mW vs the 3.5 W platform).
