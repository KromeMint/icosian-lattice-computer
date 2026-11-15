# B01 — RTL SIMULATION BENCHMARKS, 36 AND 216 PLATES

**Stamped `051000Z NOV 26`** · HAILO · all numbers from iverilog 12.0 on the shipped RTL

---

## WHAT IS MEASURED, AND WHY NOT THROUGHPUT

The CO's order carries the constraint: *"this is NOT a von neumann machine and linear
compute is not for us, we are topographical and holonomic and our tops are coresident."*

⛔ **Ticks/sec is not measured and will not be.** It would be a property of iverilog on
this desktop. ⛔ **"Give me node number N" is not benchmarked** — the machine never poses
that question, and pricing it is the error the CO has corrected twice.

What a topological machine can be asked:

| benchmark | the question |
|---|---|
| **ORBIT FOOTPRINT UNDER THE CLOCK** | which (block, cell, plate) one datum's TICK ORBIT visits. ⛔ **Originally written as "REACH" — WRONG WORD, see [F07](../04-FINDINGS/F07-MY-REACH-BENCHMARK-IS-ON-THE-CLOCK-GRAPH-NOT-THE-TRANSPORT-GRAPH.md).** The wave propagates on the 12-regular ADJACENCY graph (720 edges, causal depth 5), which shares **0 of 120** edges with the tick and is **absent from this RTL entirely.** |
| **RECALL / PERIOD** | does the state return bit-exact, and when |
| **COINCIDENCE** | does the fold `C¹⁵ = −I` land where the geometry says |
| **LAG AS OPERAND** | is every one of the 30 lags a distinct, recoverable view |
| **BIJECTION** | is the value multiset conserved (a permutation cannot lose a value) |

---

## 1. GATE 0 — IS THE BENCH TRUSTWORTHY AT ALL

Run **first**, because iverilog warns `constant selects in always_* processes are not
currently supported` on these cells and that class of warning can simulate wrong while
returning rc=0.

```
                     new bench vs the PREVIOUSLY VERIFIED dump
  36 plates          17,280 / 17,280      PASS
  216 plates        103,680 / 103,680     PASS
  gate's own control (verified t=1 vs new t=2)
  36 plates               0 / 4,320       FIRED
  216 plates              4 / 25,920      FIRED
```

The gate carries its own negative control — comparing a *shifted* tick — because a gate
that cannot fail is not a gate.

⛔ Also learned the hard way: **`sorry:` is not uniformly a warning.** One of them
(`Overriding the default variable lifetime is not yet supported`, from `automatic`) is
**fatal, rc=1**, and my filter had classified all `sorry:` lines as benign. **Check the
rc, not the text.**

---

## 2. PERIOD, BIJECTION, LAG — both engines

```
                                           36 plates     216 plates
  B5 bijection: multiset == t=0, all 31 ticks    TRUE          TRUE
  B1 period: full state == t=0 at tick             30            30     (and only 30)
  B4 lag: lags 0..29 -> distinct full states    30/30         30/30
```

⇒ **C³⁰ = I bit-exact on the real netlist, at both sizes.** Persistence is not a stored
bit — the datum is recovered by **waiting**, and no cell is consumed keeping it alive.
⇒ **All 30 lags are distinct**, so no two lags are two names for one operand. The
operand *is* the lag.

---

## 3. ORBIT FOOTPRINT UNDER THE CLOCK — and the negative control that invalidated my first attempt

> ⛔⛔ **READ [F07](../04-FINDINGS/F07-MY-REACH-BENCHMARK-IS-ON-THE-CLOCK-GRAPH-NOT-THE-TRANSPORT-GRAPH.md) BEFORE THIS SECTION.** I called this "reach" and ran it on the **tick** graph. Transport happens on the **adjacency** graph — 12-regular, 720 edges, causal depth 5, verified `1·12·32·42·32·1` from CENTER — and the two graphs share **zero** edges. I had already retracted exactly this error on 02 NOV at IMPACT 99. **The numbers below are true of the CLOCK. They are not transport.**

### 3a. The first measurement was empty, and the control said so

```
216, inject slot 0:   COUPLED  1 of 6 blocks     DECOUPLED  1 of 6 blocks
                      ⛔ CONTROL DID NOT FIRE
```

Slot 0 is in **SEAM1**; block crossing happens on **SEAM3**. The injection could not
exercise the thing under test. **Not a defect in the 216 — an empty test, caught by the
control.** See F01.

### 3b. Injecting on SEAM3 — the blocks are coupled UNDER THE CLOCK

```
216, inject slot 2 (SEAM3):
                      BLOCKS        CELLS      PLATES
  COUPLED             6 of 6        6 of 36    6 of 216
  DECOUPLED           1 of 6        1 of 36    1 of 216
  ⇒ CONTROL FIRED, 6 -> 1
```

The decoupled build is the identical RTL with SEAM3 self-looped. ⇒ **216 plates behave
as ONE machine**, which is strictly stronger than the earlier 25,920/25,920 RTL-vs-model
agreement (that only said my model and my netlist agree).

### 3c. The three seams are three orthogonal axes

```
  inject slot 0 (SEAM1, loop 0):  1 block  ·  6 cells  ·  12 plates
  inject slot 2 (SEAM3, loop 1):  6 blocks ·  6 cells  ·   6 plates
```

Same engine, same 30-tick budget. One sweeps 12 plates and never leaves its block; the
other touches **every block**, one plate in each. ⇒ **Each node's orbit rides exactly
one seam axis.** And there is **no outer-level latency** — the SEAM3 node crosses all
six blocks in the same 30 ticks the SEAM1 node spends inside one.

### 3d. Reach is bimodal and predicted by CARRIER LOOP, not seam class

36-plate sweep, 16 slots across four structural classes:

```
  loop 0 -> 12 plates      loop 1 -> 1 plate (PINNED)
  loop 3 -> 12 plates      loop 2 -> 1 plate (PINNED)
  UNIFORM across all 16 samples, no exceptions
```

Seam class was a red herring: SEAM3 slots read "pinned" at 36 plates only because they
sit in the idle loops *and the 36 build does not wire SEAM3*; `PLAIN` split 2/2 because
it straddles both loop families.

216-plate sweep, 12 slots:
```
  plates reached 6..12 of 216      nodes PINNED to one plate: 0 of 12
```
⇒ **At 216 nothing is pinned.** The loops that are idle at 36 plates are exactly what
level 3 mobilises. "Mobilising the idle loops" is not a tuning option — **it is what the
third level is.**

⚠ **There is no single number for "the engine's reach."** Reach is a property of *which
node carries the datum*. My first report of "12 of 36 plates, 33.3% of the engine" was
one favourable orbit — and the slot was the default, index 0, which happens to be a
SEAM1 node.

---

## 4. COINCIDENCE — the fold, through fixed taps

Measured on `ring36_tap`, comparison done **in the bench** (not by the DUT, so a DUT bug
cannot certify itself), every tick printed so a pass is distinguishable from a stuck readout:

```
  tick 15:  144/144 tap-checks FOLDED   ·  strict 36/36   <= C^15 = -I
  tick 30:    0 folded, 144/144 HOME                      <= C^30 = I
  all other 29 ticks:  0 and 0                            <= 29 built-in controls
```

`strict` counts only the **plate-sensitive** tap: the FF-INIT gives slots k≥2 a value
depending only on k, so taps 58/61/119 are identical on every plate and their agreement
is **blind to the plate offset**. Only node 0 carries the plate id. **36/36 strict is
the number to trust.**

### The fold is a half-turn that decomposes along the loop split

```
  nodes in loops 0,3  ->  (blk 0, cell 3, plate 3)
  nodes in loops 1,2  ->  (blk 3, cell 0, plate 0)
  uniform over all (block, cell, plate);  3 is self-inverse mod 6
```

⇒⇒ **C¹⁵ = −I ⊗ a half-rotation, and the rotation splits between the levels by carrier
loop.** The locally-circulating loops half-turn in (cell, plate) and are *fixed* in
block; the loops SEAM3 rides half-turn in **block** and are fixed in (cell, plate). Two
complementary halves of one map — the measured form of the record's *"plain antipode on
the local half, antipode + half-ring on the circulating half."*

⛔ **My first comparator assumed the fold lands in place and read 36 of 72.** A
plate-only offset reads 108/144. Only the full 3-tuple offset reads 144/144.

### Consequence: the Q8 tap set is blind to level 3

```
  Q8 {0,58,61,119}      loops [0,3,3,0]   offsets {(0,3,3)}   block observed: FALSE
  Re=0 {45,74,47,72,
        49,70,52,67}    loops [0,1,2,3]   offsets {(0,3,3),(3,0,0)}  all 3 levels: TRUE
```

SEAM3 lives in loops 1,2 and **the tick preserves loops**, so a Q8 tap can never meet a
SEAM3 node. ⇒ The correct minimal tap set is **four antipodal pairs, one per carrier
loop**, all inside the contiguous Re=0 shell (nodes 45–74). Verified closed under C¹⁵,
C³⁰-identity on every tap, and the Q8-alone negative control fails the level-3 test.

---

## 4b. THE NARROW VERDICT, END TO END — BOTH SIZES

### 36 plates — both verdicts fire, each exactly once

`ring36_tap8_top`, status word sampled **every cycle** for 32 cycles:

```
  state tick 15 -> status cycle 16 :  nfold = 288 of 288   fold_ok = 1   0x00012060
  state tick 30 -> status cycle 31 :  home_ok = 1                        0x000000C2
  every other cycle                :  nfold = 0
```

⚠ **The status word lags the state by one cycle** — every field is registered. Measured,
not assumed; the acceptance test in D01 carries it.

⛔ **Sampling every cycle, rather than only 15 and 30, caught two defects that would
each have produced a false pass on a board:**
- `home_ok` read **1 from cycle 1**, because the check was `if (t==0)` and at startup
  the state *is* the snapshot. **A check that passes before the machine has done
  anything is not a check.** Fixed with a completed-cycle gate.
- then `home_ok` **never fired at all**, because `snap` was being reloaded at `t==29`,
  so the home comparison ran against the t=29 state. ⇒ **A reference that moves is not a
  reference.** The snapshot is now latched once, under reset, and never again.

### 216 plates — the 8-tap bus verified against the model

```
  t=0   agree 1728/1728
  t=15  agree 1728/1728
  t=30  agree 1728/1728
  TOTAL 5184/5184
  CONTROL: RTL t=15 vs MODEL t=0 disagree 1728/1728   ⇒ control FIRED
```

⚠ **This is the weaker form of verification and is labelled as such.** My rule is to
diff against *his* output file, never a second method of my own — and there is no
shipped artifact for an 8-tap bus. What earns it a place is that the model and the RTL
**disagreed twice tonight and the model was wrong both times**: it said 144/144 folds
when the RTL said 108/144 (my model had only SEAM1 while the RTL also couples cells on
SEAM2), and it said 8/8 at 36 plates when the RTL said 4/8 (I had tied `s3_in` to zero,
and the tick *reads* `s3_in`, so zeros were injected into exactly the loop-1/2 half).
⇒ **"Unwired" is not a neutral choice; an input tied low is a value, not an absence.**

### And a simulator fact worth keeping

The verdict bench on the 216 ran **>20 minutes without completing**; the identical
engine with **the verdict logic removed** dumped all three ticks in seconds. Cause:
1,728 comparators against a 12,096-bit vector that fully changes every tick, under
iverilog's `all bits will be included` sensitivity ≈ **21M evaluations per tick**.
⇒ **Verify the taps and the verdict separately.** The engine is not slow; the readout
comparators are, in simulation only — in fabric they are 13,161 LUT total.

## 5. WHAT IS NOT MEASURED

- ✅ ~~fmax of the tap-readout build~~ — **36 plates POST-ROUTE: 1,823 LUT · LL 4 · 335.0 MHz · WNS +2.015.** ⛔ **216 has NO timing figure** — that route was abandoned at 3 h 25 m without converging.
- ~~**The 4-tap 216 verdict sim is SET ASIDE**~~ — superseded. It remains set aside
  (its binary predated the comparator fix, and its decode read `status[6:2]` while the
  RTL packed `t` at `[7:3]`, so `nfold` read **433** of 432 — **a layout declared twice,
  drifted**). **The owed bench now exists and passed: see §4b.**
- **The 216's VERDICT LOGIC is verified by construction, not by a direct 216 sim.** Its
  fold table is computed from the shipped route table with a uniformity assertion, the
  same generator produced the 36-plate verdict which passes end-to-end (288/288 + home),
  and the 216's tap bus is confirmed 5,184/5,184 against the model. **That is three
  overlapping checks and still not the same as running the 216 verdict in sim.** Stated
  as the weaker chain it is.

---

*Instruments: `plate1/gen_bench.py` (benches + decoupled controls) · `bench_analyze.py`
(gate-first analysis) · `sweep_reach.py` (reach profile) · `sim/bench_tapphys.sv`.
Ledgers: `sim/BENCH36_RESULTS.txt`, `BENCH216_RESULTS.txt`, `REACH36_SWEEP.txt`,
`REACH216_SWEEP.txt`, `BLOCK_CROSS_216.txt`.*
