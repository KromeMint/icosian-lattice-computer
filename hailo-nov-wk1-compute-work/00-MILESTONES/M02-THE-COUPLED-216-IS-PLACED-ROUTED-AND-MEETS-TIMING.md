# M02 — THE COUPLED 216 IS PLACED, ROUTED, MEETS TIMING · AND IS CHEAPER THAN 36 COPIES

**Stamped `050945Z NOV 26`** · HAILO · follows [M01](M01-216-SYNTHESISED-AND-36-BENCHMARKED.md)
> ⚑ **SUPERSEDED — dated `051000Z`.** The addressed-216 routed figures (50,509 LUT, 298.3 MHz,
> timing met) **stand and are the baseline everything else is measured against.** The tap-readout
> status below is stale. **Final state: [M04](M04-BOTH-SIZES-OPTIMISED-36-AND-216.md).**


---

## 1. THE RESULT

`ring216_sp3_top` · `xck26-sfvc784-2LV-c` · **POST-ROUTE** · `create_clock -period 5.000`

```
  CLB LUTs           50,509  of 117,120    43.13 %
  CLB Registers     183,253  of 234,240    78.23 %
  F7 / F8 Muxes      21,168 / 10,584       36.15 % each
  CARRY8                  0
  Block RAM               0
  DSPs                    0
  LUT as Memory           0        ← NO SRL. The CO's constraint ("we never used SRL") holds.

  WNS            +1.648 ns at a 5.000 ns period   ⇒  fmax 298.3 MHz
  LOGIC LEVELS   5
  Unrouted nets  0        Partially routed nets  0        "Routing Is Done."
  Timing         "All user specified timing constraints are met."
```

**LUT moved 50,520 → 50,509 from synth to route (−11); FF and both mux counts are
identical.** Post-route == synth, again, for a permutation design — the fourth time
that has held.

## 2. THE SAME-STAGE COMPARISON, NOW EARNED

M01 recorded a −2,121 LUT reading against the shipped 216 and **refused to bank it**
because it compared post-synth-OOC to post-route-with-bitstream. That objection is
now discharged — both sides are post-route on the same part:

| | LUT | FF | CARRY8 | BRAM | LUT-as-Mem | what it is |
|---|---|---|---|---|---|---|
| `icosian216_top` (his, shipped) | 52,641 | 186,499 | 24 | 4 | 120 | **36 INDEPENDENT copies** |
| `ring216_sp3_top` (mine) | **50,509** | **183,253** | 0 | 0 | 0 | **ONE COUPLED machine** |
| delta | **−2,132** | **−3,246** | −24 | −4 | −120 | |

⇒ **216 plates coupled into one machine fit in LESS fabric than 36 independent copies
of a 6-plate machine.** The coupling is not merely affordable; the totals favour it.

⚠ **The qualifier, stated rather than buried:** the two observe fabrics are not
identical. His build carries ILA + VIO debug IP (hence the 4 BRAM) and an off-chip
oracle gate; mine is out-of-context with a staged addressed readout and no debug IP.
**So I attribute the delta to "coupling is free and the totals are comparable" — NOT
to "coupling is cheaper because it is coupled."** To make that stronger claim the two
readouts would have to be matched. The part of it that *is* independently measured is
that **a seam costs exactly 0 LUT and 0 FF at every level**, including the third.

## 3. fmax ACROSS THE LADDER

```
  cell36      (flat, 36 plates)            322.7 MHz   LL 0
  ring36_sp   (6 seam-ported cells)        365.8 MHz   LL 5    ← fastest
  con36staged (36 + CPU console)           295.7 MHz   LL 4
  ring216_sp3 (6×6×6, 216 plates)          298.3 MHz   LL 5    ← this run
```

⇒ **Going from 36 to 216 plates costs 18.5% fmax (365.8 → 298.3) and zero fabric.**
Logic Levels stay at **5** — identical to the 36 — which is the measurable statement
that the third level added **no logic depth**, only wire distance. The cost of scale
in this machine is **route, not compute.**

⛔ **Do not read this as a bus hierarchy getting slower at the outer level.** The
reach benchmark settles that independently: a SEAM3 node reaches **all six blocks in
the same 30 ticks** a SEAM1 node spends inside one. There is no outer-level latency
because there is no outer level — the 18.5% is one clock period getting longer, not
one level getting further away.

## 4. AN INSTRUMENT THAT LIED, CAUGHT BY THE TOOL'S OWN VERDICT

My implementation script printed `UNROUTED_NETS 65427`, which would have read as a
catastrophic routing failure. `route_design`'s own report says:

```
  Number of Unrouted Nets          = 0
  Number of Partially Routed Nets  = 0
  Routing Is Done.
```

The 65,427 came from my hand-rolled filter `ROUTE_STATUS != ROUTED`, which counts nets
whose status is `INTRASITE`, `NOLOADS` etc. — legitimately not the string "ROUTED" and
not failures. (A separate `193,876` figure in the log is a **mid-rip-up** snapshot, not
a result.) ⇒ **I built a check that disagreed with the tool and the check was wrong.
When a hand-rolled instrument contradicts the tool's own verdict, suspect the
instrument.** Same family as `grep -c '^ERROR:'` reading 0 on a failed run.

## 5. AND THE SAME WALL, REPRODUCED INDEPENDENTLY ON HIS DESIGN

`synth_216v.tcl` → `ring216_verdict_top` (his narrow-verdict 216, 02 NOV) was
re-launched twice tonight and **killed twice**:

```
  attempt 1 (ceiling 4.5 GB, chosen tight to protect the in-flight P&R)
      TRIP rss=5,679,340 KB   avail 3,953 MB   ⇒ ceiling, not floor
  attempt 2 (ceiling 9 GB, box clear, 13 GB free)
      TRIP rss=9,293,608 KB   avail 5,015 MB   ⇒ ceiling, not floor
```

Both died at the **same point** as the original 02 NOV run: after
`done synthesizing module 'ring216_verdict_top'`, in the phase past elaboration. The
cause is not the readout — it is that **`coupled_ring_fwd` elaborates 108 plates in
ONE FLAT MODULE**, and `-flatten_hierarchy none` cannot help when the module is
internally flat.

⇒⇒ **This independently reproduces, on his design, the finding I paid for on mine:
THE WALL IS ONE FLAT MODULE.** My flat 216 died at 8.0–8.2 GB; his flat 108+108 dies
above 9.3 GB; my **hierarchical** 6×6×6 synthesises at 3.9 GB and routes.
**Hierarchy is the fix for his verdict top too**, and that is what the new
`ring216_tap_top` is.

## 6. STATE OF PLAY

| item | state |
|---|---|
| coupled 216 synthesis | ✅ 50,520 LUT / 183,253 FF, peak 3.9 GB |
| coupled 216 **place & route → fmax** | ✅ **298.3 MHz, LL 5, timing met, 0 unrouted** |
| 36 sim benchmark + negative control | ✅ period 30, bijection, 30/30 lags, control fired |
| 216 sim benchmark + negative control | ✅ gate 103,680/103,680; block-crossing control **fired 6→1** |
| reach profile, 36 and 216 | ✅ bimodal, predicted by **carrier loop**; 0 of 12 pinned at 216 |
| `verdict216` (his dual-ring) | ⛔ **blocked by flat elaboration**, >9.3 GB — not a box problem |
| **native tap readout on the 6×6×6** | 🔄 built, tick verified identical, **synthesis running** |
| fabric deploy package | ⏳ next |

---

*Reports: `plate1/reports/ring216sp3_impl_util.rpt`, `ring216sp3_timing.rpt`.
Logs: `ring216sp3_IMPL.log`, `queue_logs/verdict216.log`.
⚠ `plate1/` is untracked in git; pushing is outward-facing and the CO is asleep.*
