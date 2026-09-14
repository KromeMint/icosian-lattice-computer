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

## Manipulation console + tick_cpu (this milestone)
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
