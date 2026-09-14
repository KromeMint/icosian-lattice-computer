% Recurrence sieve on the dynamic-memory substrate — the scalable Benchmark #1
% Icosian Lattice Computer · KV260 / xck26
% 142233Z SEP 26

# Why (the wall the spatial sieve hits)

`sieve72` is **all-spatial**: one hardware cell per candidate (8,640 cells). That works and is bit-exact on
silicon, but it does not scale — more candidates = more cells = straight into the **host-synth-RAM ceiling**
(the 8,640 build bottomed the box at 164 MiB and wiped comms twice; larger windows would not build). Adding
the 7/11/13 lanes to every one of 8,640 cells makes it worse.

# The architecture (fixed cells, tick through the window)

Use the framework's native move — the **tick recurrence** on the **H30 dynamic memory**:

- **Resident set = the 8 wheel-30 spokes** (residues coprime to 30). 2,3,5 are handled *structurally* by the
  wheel; only the spokes can be prime (>5). This is a **fixed** set of 8 cells.
- Each spoke carries **c7, c11, c13** = n mod {7,11,13} (engineered lanes — 7,11,13 have no order in 2I).
- **TICK = the H30 equatorial transport** (the carrier tick C, period 30): advance every residue by one
  wheel-turn = "advance to the next integer", no divisibility recompute. **The window is just the number of
  ticks.** Larger window → more ticks → **no logic or memory growth.**
- **MARK = the persistent dynamic-memory lane** (reversible OR; recall at t ≡ 0 mod 30). The composite flag
  lives in the store, not a wide combinational reduction.
- **Cross-cell survivor aggregation = the perpendicular icosidodecahedron fiber** (the Re=0 great-sphere, 30
  nodes, the *only* structure threading all 4 tick-cells). This replaces the 8,640-wide combinational
  popcount/XOR that stalled the spatial synth — a compact, geometry-native readout across the 4 banks.
- The **4 tick-cells** (the 4 disjoint H30 loops) give 4× bank parallelism on the same resident structure.

# Software validation (`sieve_recurrence.py`)

Fixed **8 resident cells**, ticking through the window, carrying 7/11/13:

| window        | resident cells | ticks   | survivors | primes  | false-neg | reduction |
|---------------|----------------|---------|-----------|---------|-----------|-----------|
| [2, 8642)     | 8              | 289     | 1,664     | 1,076   | **0**     | 5.19×     |
| [2, 300002)   | 8              | 10,001  | 57,547    | 25,997  | **0**     | 5.21×     |
| [2, 3000002)  | 8              | 100,001 | 575,431   | 216,816 | **0**     | 5.21×     |

Cell count is constant; window scales with ticks alone. **Zero false negatives** at every size — a
guaranteed-correct prime pre-filter (any prime >5 is coprime to 30 → survives; 2,3,5 exempt). The 1,664 at
the silicon window matches the 7/11/13-extended target exactly.

# RTL plan (next build)

- 8 spoke-cells, each: `n` (candidate), `c7[2:0] c11[3:0] c13[3:0]` counters, `mark`. A tick FSM advances
  all (+30 mod p) and emits a survivor when no carried counter is 0 (with n≠p exempt).
- Survivor stream → the fiber aggregator (count + XOR-index checksum via the icosidodecahedron cross-cell
  path) → ILA. **No 8,640-wide anything** — the resident set is 8 cells, so synth/impl are small and the
  OOM wall is gone; window length is a run-time tick count, not a synthesized dimension.
- Expected footprint: a small fraction of the spatial 10% LUT; fmax high (short paths); window-unbounded.

# Honest status

- **Software-proven** end-to-end (recurrence + 7/11/13 + scaling + 0 false-neg), and it maps 1:1 onto the
  H30 dynamic memory discovered this session.
- **RTL BUILT + BIT-EXACT ON SILICON (142247Z SEP 26):** `sieve_recur_core.sv` / `sieve_recur_top.sv`,
  count=1664/chk=0x086f on KV260/xck26 — **1.2% LUT (~8× smaller than spatial), no OOM, ~3.0×10⁸
  candidates/J sustained (~30× the spatial)**. See `silicon/rtl/RECURRENCE_SIEVE_ON_SILICON.md`.
