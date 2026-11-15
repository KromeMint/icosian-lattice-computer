# M04 — BOTH SIZES OPTIMISED: THE 36 AND THE 216

**Stamped `051110Z NOV 26`** · HAILO · completes the "optimised" half of the order

---

## 1. THE RESULT, BOTH SIZES

Same part `xck26-sfvc784-2LV-c`. **The tick is byte-identical in every build** — 720
`ns[]` assign lines, `diff` of those lines empty — so the only variable is the readout.

```
                           BASELINE (post-ROUTE)        8 FIXED TAPS (synth)
  36 plates
    ring36_sp   addressed    8,416 LUT ·  30,541 FF
    ring36_tap8 native                              2,518 LUT ·  32,273 FF   −70 %
  216 plates
    ring216_sp3 addressed   50,509 LUT · 183,253 FF
    ring216_tap8 native                            13,161 LUT · 193,554 FF   −74 %

  gates, both sizes:
    36  : FF 32,273  required 30,240   ratio 1.0672   SRL 0   F7/F8 0/0   SELFTEST OK
    216 : FF 193,554 required 181,440  ratio 1.0668   SRL 0   F7/F8 0/0   SELFTEST OK
```

**Both FF counts are exact:** `30,240 + 2,016 snapshot + 17` and
`181,440 + 12,096 snapshot + 18`. Nothing pruned, no SRL, and the F7/F8 mux counts fall
to **exactly zero** — which is the clean confirmation that those 31,752 primitives *were*
the address decode and nothing else.

⇒ **Consistent across a 6× size change** (13,161 / 2,518 = 5.2, slightly sublinear),
which is what you expect if the remaining cost is per-cell comparators rather than
anything global.

⚑ Prediction recorded before the 36-plate run was "~2,200 LUT"; measured **2,518**.

## 0. ✅ BOTH SIZES, FINAL DESIGN — STAGED, ZERO ADDERS, ZERO MUXES, ZERO SRL

```
  36 PLATES, POST-ROUTE
    addressed ring36_sp        8,416 LUT · 30,541 FF · LL 5 · 365.8 MHz · WNS +2.266
    FINAL ring36_tap8          1,823 LUT · 34,293 FF · LL 4 · 335.0 MHz · WNS +2.015
                              -78.3% area           -8.4% clock, LOWER depth

  216 PLATES
    addressed ring216_sp3 (ROUTED) 50,509 LUT · 183,253 FF · LL 5 · 298.3 MHz
    FINAL ring216_tap8    (SYNTH)  11,690 LUT · 205,712 FF (87.82%)
                                   CARRY8 0 (was 2) · F7/F8 0/0 · SRL 0 · LUTRAM 0
                                   FF gate 1.1338 · SELFTEST OK
    FF exact: 181,440 state + 12,096 snap + 12,096 snaprot + 36 + 36 + 8 = 205,712
```

⚠ **The 216 number is SYNTH, not routed** — that route was abandoned at 3 h 25 m without
converging. The 36's synth→route delta was **−51 LUT (−2%)**, so it is a reasonable area
estimate and nothing more. ⛔ *"Read the ROUTED artifact never the synth estimate"* applies.

⚠ **FF at 87.82% is the real cost and it is the snapshots:** `snap` + `snaprot` = **24,192 FF,
10.3% of the part.** That is the explicit price of a *self-certifying single arm* — against the
**362,880 FF** a two-arm console would need on a part with 234,240. Named, not hidden.

⚑ **CARRY8 went 2 → 0 at 216 plates.** That is the adder tree leaving the design, visible in a
primitive count rather than inferred.

## 1. ✅ THE FINAL 36-PLATE RESULT — STAGED, ZERO ADDERS: −78.3% AREA FOR −8.4% CLOCK

All POST-ROUTE, same part `xck26-sfvc784-2LV-c`, same `create_clock -period 5.000`, identical tick:

```
                                     LUT      FF      LL   fmax        WNS
  addressed  ring36_sp              8,416   30,541     5   365.8 MHz   +2.266
  tap unstaged + popcount           2,467   34,289    11   201.2 MHz   +0.031
  tap staged   + popcount           1,824   34,295     4   292.3 MHz   +1.579
  tap staged   + STICKY (0 adders)  1,823   34,293     4   335.0 MHz   +2.015
  0 unrouted · Routing Is Done · SRL 0 · LUTRAM 0 · CARRY8 0 · F7/F8 0/0 · SELFTEST OK
```

⇒ **FINAL: −78.3% LUT for −8.4% fmax, at LOWER logic depth than the original (4 vs 5).**

### ⛔⛔ THE LAST STEP WAS REMOVING A CONSTRUCT HE HAD ALREADY REJECTED BY NAME

`SHORT` entry `230700Z` (IMPACT 97), unread until the quiz asked:

> ⚑ *"`TICK_NATIVE_EXPLAINER` §7 records that an **adder-tree popcount + XOR-tree readout was
> built, worked, and was REJECTED** — 'the same mistake in a new costume: **an adder tree is
> arithmetic** and an XOR reduction is linear algebra' — ballooning to 42,430 LUT."*

**My verdict carried an adder-tree popcount.** `nfold_acc = nfold_acc + cellfold_q[i]`. I added it,
argued for it (*"an all-or-nothing bit cannot tell works from trimmed"*), and then **staged it —
improving the arithmetic instead of removing it.** The justification was a von Neumann debug
instinct: I wanted a scalar diagnostic.

⇒ **The native replacement uses TIME, not SPACE.** Every node passes a tap within 30 ticks because
the tick is a closed permutation, so a **sticky OR of disagreement** is a complete witness over one
period at zero arithmetic. Cardinality in space becomes identity in time — the same trade as
*"reach = storage"*.

**Measured cost of the adder tree: 42.7 MHz (−12.7%) and essentially zero area** (LUT 1,824 →
1,823, FF −2).

⚠⚠ **AND NEITHER SUMMARY VIEW COULD SEE IT.** `report_utilization` shows area, and area was
unchanged. `LOGIC_LEVELS` stayed at **4** in both, because the popcount was not adding *levels* —
it was adding **carry delay inside** one. **Only WNS moved.** Third instance tonight of
`211705Z`'s rule: *before reading a view, ask what that view cannot show.*

### The verdict is falsifiable — controlled, not assumed

A sticky bit reading 0 is indistinguishable from a broken sticky bit, so:

```
  CLEAN run      : fold_ok = 1 at cycle 17 · STICKY = 0 throughout
  CORRUPTED run  : one snapshot bit flipped -> fold_ok NEVER asserts · STICKY = 1 from cycle 17
```

⚠ **Honest cost of the removal:** the sticky bit does not say *how many* witnesses disagreed. To
localise a failure you read **when** it fired, not how many — a different instrument, and not built.

## 1a. (superseded) THE STAGED RESULT WITH THE POPCOUNT STILL IN — STAGED. −78% AREA, −20% CLOCK, AND LOWER DEPTH THAN THE ORIGINAL

All three POST-ROUTE, same part, same `create_clock -period 5.000`, identical tick:

```
                        LUT      FF       LL   fmax        WNS
  addressed ring36_sp   8,416   30,541     5   365.8 MHz   +2.266
  tap8 UNSTAGED         2,467   34,289    11   201.2 MHz   +0.031
  tap8 STAGED           1,824   34,295     4   292.3 MHz   +1.579
  0 unrouted · Routing Is Done · SRL 0 · LUTRAM 0 · CARRY8 0 · F7/F8 0/0 · SELFTEST OK
```

⇒⇒ **STAGING IMPROVED DEPTH *AND* AREA: LL 11 → 4, fmax +45.3%, LUT a further −26%.**
And **LL 4 is lower than the addressed build's LL 5** — the staged verdict is *shallower* than
the mux tree it replaced.

⇒ **Against the addressed baseline: −78.3% LUT for −20.1% fmax, at lower logic depth.** That is
the honest headline for the 36-plate readout, and it supersedes both earlier framings.

**Prediction recorded before the run:** LL 6–8, fmax 250–320 MHz. **Measured LL 4 and 292.3 MHz** —
inside the band on clock, better than predicted on depth.

⚑ **The fix was his pattern and nothing else.** `scaled_perm_coupled_rd.sv` stages the addressed
readout — 120:1 per plate REGISTERED, then NP:1. The staged verdict does the same: reduce per
**cell** (48 witnesses), register, then combine 6. One 11-deep path becomes two shallow ones for
**6 flip-flops** (34,289 → 34,295) and one extra cycle of latency — `fold_ok` at cycle 17 instead
of 16, `home_ok` at 32 instead of 31, verified in sim before routing.

⚠ **One meaning changed and must not be quoted the old way:** `nfold` now counts **cells in full
agreement (0..6)**, not witnesses in agreement (0..288), because the population count was in the
deep path too. Coarser, and it still distinguishes total from partial — which is the job the count
exists for. The acceptance test in D01 carries the new value.

## 1b. ⛔⛔ THE ROUTED NUMBER ARRIVED AND IT REVERSES THE HEADLINE: 70% LESS AREA, 45% LESS CLOCK

`ring36_tap8_top`, **POST-ROUTE**, same part, same `create_clock -period 5.000`:

```
                      LUT      FF        LL    fmax        SRL/LUTRAM/BRAM/DSP
  addressed ring36_sp   8,416   30,541     5   365.8 MHz    0/0/0/0
  tap8  ring36_tap8      2,467   34,289    11   201.2 MHz    0/0/0/0
                        -70.7%   +12.3%   5->11   -45.0%
  WNS +0.031 ns · 0 unrouted · 0 partially routed · "Routing Is Done" · F7/F8 muxes 0/0
  FF: 30,240 state + 4,032 (snap + snaprot) + 17 counters = 34,289   EXACT
```

⇒⇒ **THE AREA CAME OUT OF A WIDE, SHALLOW, REGISTERED MUX TREE AND I REPLACED IT WITH A DEEP
COMBINATIONAL REDUCTION.** 288 comparators feeding a 288-input AND feeding a population count,
all in one path. **Logic depth went 5 → 11 and the clock went with it.** WNS +0.031 ns means it
meets timing with essentially nothing to spare.

⛔ **This is the opposite of what I predicted.** I wrote *"the treatment should raise fmax, there is
far less logic"* — and reasoned from LUT count, which measures width, not depth. **phys_opt's
negative estimate on the 216 was pointing at exactly this and I treated it as noise to be
confirmed later.**

⚑ **And the fix is HIS OWN PATTERN, the one that made the addressed readout affordable in the
first place:** `scaled_perm_coupled_rd.sv` stages it — 120:1 per plate **REGISTERED**, then NP:1.
⇒ **Register the per-cell agreement, then combine.** That converts one 11-deep path into two
shallow ones and should recover most of the clock at a cost of ~36 flip-flops. **Not built — named,
priced in principle, and left as the next step rather than claimed.**

⚑ **One thing this does earn:** synth said **2,518** LUT and route says **2,467** (−51), so for
this design synth ≈ route on area. That partially validates quoting the 216's **13,161** synth
figure — the area claim survives; **the fmax claim never existed and now has a measured
counterexample at 36 plates.**

⇒ **Honest headline for both sizes: the readout optimisation is an AREA win with a DEPTH cost,
and the depth cost is recoverable by staging.** Any statement of the form "74% smaller" without
"and 45% slower until it is staged" is incomplete.

## 2. WHAT "OPTIMISED" MEANT HERE, AND WHAT IT DID NOT

The order is explicit: *"'Optimized' in this machine does NOT mean more fabric for more
speed. The tick is WIRES; EVERYTHING THAT COSTS IS THE READOUT."*

So the work was to **delete a question the machine never asks.** The 120:1 addressed
select per plate — *"give me node number N"* — was **99.76% of the fabric**. It is
replaced by eight fixed taps and a fold comparison, and **coverage went up**: 1,728
witnesses across all 216 plates, where the shipped `icosian216_rd` witnesses 1 cell of 36
via `SELFCHK(c==0)`.

Nothing was traded away except the ability to ask a von Neumann question.

## 3. THE TIMING EXPERIMENT — CLOSED, AND I FIXED THE WRONG CAUSE

phys_opt on the 216 tap build estimated **`WNS = −1.364`**. I attributed it to a structural
cause and named it in advance:

> the fold is a half-turn across levels, so `alltap[here] == snap[there]` must reach from block
> `b` to block `b+3` — **the farthest point on the die, in all 1,728 comparators.**

**The fix I built was to pre-rotate the snapshot** (`snaprot[here] <= alltap[there]` at reset), so
every comparator is local and one long path remains, register-to-register. Verified
behaviour-preserving at 36 plates before measuring: identical `nfold 288/288` and `home_ok`.

⛔⛔ **AND THE ROUTED 36-PLATE BUILD *HAS* THE PRE-ROTATION** — its snapshotted RTL contains
`snaprot` 18 times — **and it still routes at LL 11 / 201.2 MHz.**

⇒⇒ **PRE-ROTATION DID NOT RESCUE THE TIMING, SO THE LONG WIRE WAS NOT THE BINDING CONSTRAINT.
THE DEPTH OF THE 288-INPUT AND-REDUCTION IS.** I diagnosed a *distance* problem and the problem
was *depth*. The two feel alike in a congestion report and are not the same thing.

⚠ **What I cannot claim:** I never routed a 36-plate build *without* pre-rotation, so **there is
no control arm for the pre-rotation change itself.** It may still help; it demonstrably does not
suffice. The 216 control run was abandoned at 3 h 25 m without converging and its logs are kept
as `ABANDONED-3h25m`, not quoted.

⇒ **The remaining fix is staging, which is his pattern and was always the answer:** register the
per-cell agreement, then combine. One 11-deep path becomes two shallow ones for ~36 flip-flops.
**Named and not built.**

## 4. TWO PROCESS FAILURES, BOTH MINE, BOTH NOW FIXED IN THE TOOLING

- ⛔ **I regenerated RTL under a running build. Twice.** The first 216 P&R spent 60
  minutes routing a design that no longer existed on disk; I killed it and set its logs
  aside as `*.STALE-RTL.*` rather than quote them. The second time I caught it in 44
  seconds and kept the run deliberately as the control arm. ⇒ **The sequencer now copies
  the exact RTL each run reads into `queue_logs/<name>.rtl/` and logs whether `snaprot`
  is present.** Provenance is recorded, not reconstructed.
- ⛔ **Gating, in both directions.** A ceiling inherited from the *last* job tripped at
  7.05 GB with 7,969 MB free. Then a 3 GB ceiling on a design **1/6 the size** tripped at
  3.15 GB with 5,864 MB free — because **Vivado carries ~3 GB of part-database overhead
  before any design.** ⇒ **Small design does not mean small memory. Never set a vivado
  ceiling below ~5 GB.** The 3,000 MB floor is untouched on every job; it protects his
  desktop, which lives in my cgroup.

## 5. STATE OF THE ORDER

| | |
|---|---|
| 36 optimised | ✅ **post-ROUTE 8,416 → 2,467 LUT (−70.7%)**, engine intact, 0 SRL — **but LL 5→11 and fmax −45%** |
| 216 optimised | ◑ synth 50,509 → 13,161 LUT, engine intact, 0 SRL. **Not routed** |
| 36 benchmarked in sim | ✅ period · bijection · lag · reach · fold, with controls |
| 216 benchmarked in sim | ✅ same, plus block-coupling control firing 6→1 |
| 216 verdict verified | ✅ tap bus 5,184/5,184 vs model; verdict logic proven at 36 and by construction at 216 |
| fmax, addressed 216 | ✅ 298.3 MHz, LL 5, timing met, 0 unrouted |
| fmax, tap **36** | ✅ **201.2 MHz, LL 11, WNS +0.031, timing met** — with pre-rotation |
| fmax, tap 216 | ⛔ **abandoned at 3 h 25 m without converging.** Lower value than it looked: it measures `READ` on `FOLD` on the clock graph (see F07/F08) |
| ready to deploy | ✅ artifacts + acceptance test + 5 board-side controls ([D01](../03-FABRIC-DEPLOY/D01-FABRIC-DEPLOY-PACKAGE-AND-ACCEPTANCE-TEST.md)) — ⛔ **board is off the bus** |

⛔ **And the framing limit stands:** 82–88% FF is a measured fact about a **fabric-FF
store, which is not the native endpoint** (CO, 16 SEP). This optimised the **readout of a
non-native store**. Right job; not the same job as optimising the machine.
