# Forward↔Inverse Interferometer — 72 plates (36 forward + 36 inverse), Q8-seam readout

The framework-forced interferometer on the exact icosian substrate: a forward arm (tick `C`) and an
inverse arm (`C^-1`) from the same seed, recombining on the **Q8 σ-fixed seam** `{0,45,58,59,60,61,74,119}`
(the fold's own fixed set — derived, not chosen; see `../scaling` and the coresident_sim analysis).

- `gen_inverse_tick.py` — emits `carrier_tick_inv.sv` from the same `C` as `rtl/prime_group_tick.sv`,
  and **cross-checks** the regenerated forward wiring against the repo forward tick (120/120) so the
  inverse is trustworthy by construction.
- `carrier_tick_inv.sv` — the inverse carrier tick, `next_state[n] = state_q[C[n]]`.
- `interferometer_unit.sv` — one unit: forward + inverse plate, self-timed tick counter, Q8-seam
  fringe observable (`ro_match`), full-120 coincidence self-cert latched at the fold (t=15) and
  return (t=30) into one sticky bit (`sticky_err`).
- `interferometer_top.sv` — NU units (default 36 → 72 plates), internal seeds + load pulse,
  `global_sticky` (OR of units) and `fringe_ok` (all units' Q8 coincidence at the fold).
- `tb_interferometer.sv` / `tb_top.sv` — self-checking (verilator `--binary --timing`).

## Verified in sim (see SIM_RESULTS.txt)
- Inverse tick cross-check: generated forward == repo `prime_group_tick.sv`, 120/120.
- Unit clean run: fold coincidence at t=15, Q8 fringe constructive, real fringe mid-run (t=5 differs),
  return at t=30, sticky STAYS 0.
- **Negative control fires**: a one-node seed fault in EACH tick-loop {0,1,2,3} sets the sticky.
- Top NU=36 (72 plates): clean self-cert (`global_sticky=0`), fringe coincident (`fringe_ok=1`).

## Status / next
Gate 1 (RTL) + Gate 2 (sim) done. Next: Gate 3 synthesis (memory-bounded, `-max_procs`) → Gate 4
place & route → bitstream → Gate 5 on silicon. Board stays UNPLUGGED until a routed `.bit` exists.

Reproduce:
```
python3 gen_inverse_tick.py
verilator --binary --timing --top-module tb_interferometer -o tb_vsim \
  tb_interferometer.sv interferometer_unit.sv carrier_tick_inv.sv ../../../rtl/prime_group_tick.sv && ./obj_dir/tb_vsim
verilator --binary --timing --top-module tb_top -o tb_top_bin \
  tb_top.sv interferometer_top.sv interferometer_unit.sv carrier_tick_inv.sv ../../../rtl/prime_group_tick.sv && ./obj_dir/tb_top_bin
```

## Q8/φ seam — CONFIRMED ON SILICON (this milestone)

The scalar seam is now measured on the die through a trustworthy readout. `ila_sweep_top.sv` is an
ILA-based readout console: the arms are frozen at the seed and a fabric FSM sweeps `lag k = 0..15`
across all 120 nodes while the ILA captures `{rd_lag, rd_inj, rd_base, node, lag}`. The forward arm at
`k` ticks is read directly (`rd_lag@lag=k` = `C^k` of the seed); the inverse arm is the exact
group-inverse of the **silicon-measured** tick, so the `C^k` vs `C^-k` fringe is forward-measured /
inverse-exact.

- `interfere_seam.py` — the forward/inverse seam. **Result (on-die capture `sweep_capture_silicon.csv`):**
  Q8-loops carry **+0.809 (=φ/2) and never −0.309**; φ-lane loops carry **−0.309 (=cos108°) and never
  +0.809** (symmetric difference = the two golden cosines). **Q8 occupies loop-ids {0,3}** (4 tick-loops
  of 30 — the order-30 orbit structure, framework-exact), fold @k=15 → **+1.0** (constructive
  echo/refocus, period 15), `barrel C^k == iterated silicon tick` ✓, **random-split control 0/200**.
- `seam_loops.py` — loop partition + the self-overlap observable, which is **loop-symmetric** (both
  classes carry all 9 icosahedral values) — a worked example that the seam is a *forward/inverse*
  observable, not self-overlap.
- `SEAM_ON_SILICON.txt` — full result + the three traps cleared to get a trustworthy read (pl_clk0
  never brought up; a 1-bit `rd_lag` probe truncation that faked a null; the wrong observable).

This confirms, via an independent readout, the scalar seam of the two-arms-in-fabric interferometer.

Reproduce (self-contained — CSV is the on-die capture, `machine_init.hex` the carrier):
```
python3 interfere_seam.py sweep_capture_silicon.csv
python3 seam_loops.py     sweep_capture_silicon.csv
```

Readout-console build/bringup notes (host paths omitted): build `ila_sweep_top` with an ILA of
`C_PROBE0_WIDTH=32, C_DATA_DEPTH=2048`; bring `pl_clk0` up to the design value
(`PL0_REF_CTRL = 0x01010B02`, ~100 MHz) — **not** a slow divider and **not** left at raw default;
program + `trigger_now` capture, then score with the scripts above.

## Quantum-like battery (geometric-phase analogs) — on silicon

`quantum_like_battery.py` (+ `inject_decoherence.py` for T6, `inject_sweep_top.sv` its bitstream) runs
six geometric-phase analogs off the trustworthy captures — **not** quantum benchmarks (no qubits, so no
T2/XEB/Quantum-Volume/Bell). Each carries a firing negative control. See `BATTERY_ON_SILICON.txt`.

- **T1 Ramsey** — fringe visibility full & equal (0.905) = coherent, non-decaying; the seam is
  *spectral* (Q8↔+0.809/never −0.309; φ↔−0.309/never +0.809), control 0/200.
- **T2 Rabi** — the tick as drive; each node oscillates with period 15, traces carry the seam.
- **T3 Hahn echo** — global fold refocus (all nodes → +1 at k=15); control k=7 has 4 values.
- **T4 Holonomy** — zero decay (period-15 exact repeat, C³⁰=I closure) — geometric, no envelope.
- **T5 Fidelity** — the on-die self-cert status word (exact, 1024/1024).
- **T6 Decoherence** — on-die inject path: a fault is confined to its injection node's tick-loop
  (Q8-class vs φ-class), cross-seam leakage 0.

## 72-plate dual-ring consensus machine — on silicon

The real architecture: **36 forward-ring plates (C) + 36 inverse-ring plates (C⁻¹)** cross-linked at the
Q8 seams, testing the framework flow **apply → agree → tiebreak → advance**. Both rings are clean
permutations (no hardcoded arbiter); the cross-links are read taps, so the tiebreak is left to emerge
from measurement. `gen_dual_ring.py` emits `coupled_ring_fwd.sv`/`coupled_ring_inv.sv` (F∘I=identity
verified); `consensus_top.sv` is the readout; `consensus_seam.py` scores it. See `CONSENSUS_ON_SILICON.txt`.

- Routes at **40.7% LUT, 0 failed nets**.
- **The C¹⁵ fold survives the coupling:** forward and inverse rings re-agree at all 144 seams **only at
  t=0 and t=15**, globally and exactly (control 0/200) — the fold is the consensus/advance point.
- σ-fixed/Q8 uniquely arbitrates **14.3%** of per-seam contests; the full per-seam rule is open (this
  observable reads only 4 Q8 taps).

## Manipulation console + tick_cpu (prior milestone)
- `tick_cpu.sv` — dynamics CPU: loadable tick-ISA (STEP/LAG/INJECT/READ/JNZ/JZ/HALT) over base+inject
  arms + `lag_barrel` (dialable C^k) + comparator. Sim-verified (fold, identity, injection).
- `perm_inv_pair.sv` — forward `perm_cpu_v2` + inverse, on-die composition self-cert (W·W^-1=E).
- `coresident_complex.sv` — four CPUs (perm pair + tick_cpu + reg_cpu) on one top, one 32-bit
  `status` word. **On silicon: status=0x3c3c6aed, bit-exact to sim, all verdicts correct, <5% LUT.**
- `manip_top.sv` — VIO-driven manipulation datapath (lag/inject/run/reset + addressed sampler
  rd_node->rd_base/inj/lag) for an interactive console (`manip_console.tcl`) + off-chip
  `fringe_score.py`. Datapath sim-sound; ⚠ the live VIO readout is blocked on a Vivado 2026.1 VIO
  IP width bug (synthesized probe widths != requested, migrates by index, segfaults on association) —
  reliable readout is via ILA (as used for the co-resident + scalar-seam captures). Console
  build/drive scripts live in the KV260 run folder.
