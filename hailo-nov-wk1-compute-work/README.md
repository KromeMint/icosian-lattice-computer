# HAILO — NOV WEEK 1 COMPUTE WORK

**Overnight on the CO's order `050904Z NOV 26`.** Read this first; it is the front door.

> *"get the 36 and 216 optimized and benchmarked in sim and ready to deploy and test on
> fabric for later… Keep in the prime framework fundamentals, remember this is NOT a von
> neumann machine and linear compute is not for us, we are topographical and holonomic
> and our tops are coresident."*

---



## ⛔⛔⛔ THERE IS NO INDEX IN THIS ARCHITECTURE — `050330Z`, CO's correction

**CO:** *"there is no index in our non-von neuman architecture, bro."*

**The datum is its own address.** `reach = storage`, `WHERE = WHAT` — the geometric identity
(loop · tick-phase · φ²-shell) is not a name pointing at a location, **it is the location.** Nothing
is looked up, so **there is nothing to index.** Readout is a **port at a known geometric position**
that the datum circulates into; injection likewise *"rides a port, not an address."*

⇒ **THIS IS WHY THE 120:1 SELECT COST 31,752 F7/F8 MUXES.** That is a name→location decoder built
for a machine with no names. Removing it is not an optimisation — it is **deleting a structure that
should never have been instantiated.** The measurement (50,509 → 1,823 LUT, F7/F8 → 0) stands as the
*price of the mistake*, not as a win.

⛔⛔ **AND DO NOT LAUNDER IT AS "LEGITIMATE DEBUG SCAFFOLDING."** I quoted my own earlier note
(*"an ILA wants an index"*) to keep the 74% headline alive one level down. **An index is a category
error at every level, including debug.** A fixed tap is the native readout and **a fixed lag is
0 LUT**; the 1,680 LUT runtime k-select is *"another knob the machine does not need."*

⛔ **AND IT RESHAPES THE `N_s` QUESTION.** "Count the addressable shells" is indexing again, one axis
over. **`N_s` is not an address-space size — it is how many golden dilations stay EXACTLY
DISTINGUISHABLE at word width W** (`~1.39 bits/shell`, `F(n) < 2^(W−1)` ⇒ 24/47/93 at 16/32/64-bit).
A **separation** question in exact ℤ[φ], with no addressing in it.


## ⛔⛔⛔ READ FIRST — `050300Z`: THE LAG IS A COORDINATE, AND THE CORPUS ALREADY HAD THIS

**CO, 050255Z:** *"Look at the way lag works. Its a tick lag. The tick radiates outward and each next
level is a tick behind the previous. Look at how perm works, and how we scaled it up for each. You
are dealing with problems we have already solved. Look in the kv260-scan15 folder."*

**1. `lag_barrel` is a chain of combinational C-permutes, and in a nested build THE NESTING IS THE
CHAIN.** `tap[0]=s0`, `tap[i]=carrier_perm_comb(tap[i-1])` — pure wiring, ~0 LUT. Each level sits one
tick behind the previous. ⛔ I priced the lag as a **16-way mux over the full state** (181,440 bits at
216 plates) and called it a scaling blocker. **That is selecting one of 16 stored copies — a load from
an address.** There is no mux: you read at the level whose lag you want.

**2. The lag is one of THREE AXES OF THE NATIVE STORE**, not an operation:
`4 banks × 30 tick-lags × 93 φ²-shells = 11,160 golden cells per carrier`
(`IAM_2_Architecture`, `IAM_Causal_Memory_Concept`, cited to `lag_barrel.sv / memory_top.sv`).
`memory_top.sv` already does it — `word[g] <= word[Cinv[g]]` on RUN, *"write → circulate 30 → recall
== written. Data lives in the geometry, not a flat latch."* And `mem_persist.py` carries the contrast:
**the adjacency channel FORGETS (relaxes to Haar); memory is the tick side.**

**3. ⛔⛔ THE BUILD THIS WATCH SHOULD HAVE DONE IS NAMED IN THE CORPUS AS "THE REAL NEXT BUILD".**
`ICOSIAN_TICK_NATIVE_COMPUTE`: *"The routed core still holds the 8,640 cells in 23,105 fabric
flip-flops, which is not native: IAM has its own store — the mass memory... The native endpoint is to
hold the sieve state in the mass memory and let the tick both strike and circulate it — the readout
becomes literally the memory advancing under the tick. That is the real next build."*
⇒ **This whole folder optimises the READOUT OF A FABRIC-FF STORE.** The 87.82% FF is not a congestion
problem to solve; it is the signature of building the non-native store.

**4. ⛔⛔ AND IT VOIDS THE 216 HEADLINE NUMBER.** Same doc, stated as a trap:
*"the permutation core's OOC synth read 34,575 LUT / 77,775 FF, but place-and-route collapsed it to
17,509 LUT / 23,105 FF — read the routed artifact, never the synth estimate."*
**`ring216_tap8` at 11,690 LUT / 205,712 FF is SYNTH ONLY.** A 2× LUT / 3.4× FF collapse is on record.
**Do not quote it.** The route I abandoned at 3 h 25 m was abandoned over a number that doc says is
not real.

⇒⇒ **PROCEDURE, not a reflection: `~/Desktop/KV260-scan15/` is 107 files / 62 `.docx`. `grep` returns
0 on `.docx` SILENTLY. Extract first** (`zipfile` → `word/document.xml`, strip tags), **then grep.**
Scratch copy: `/dev/shm/scan15txt/`.

## THE FOUR THINGS THAT MATTER

### 1. The coupled 216 is placed, routed, and meets timing
```
50,509 LUT (43.13%) · 183,253 FF (78.23%) · 0 SRL · 0 BRAM · 0 DSP
WNS +1.648 ns @ 5.000 ns  ⇒  298.3 MHz · LL 5 · 0 unrouted · all constraints met
```
Against the shipped `icosian216_top` at the **same stage** (52,641 LUT / 186,499 FF,
**36 independent copies**): **−2,132 LUT / −3,246 FF for ONE coupled machine.**
→ [M02](00-MILESTONES/M02-THE-COUPLED-216-IS-PLACED-ROUTED-AND-MEETS-TIMING.md)

### 2. The readout is 74% of the machine, and replacing it keeps the engine intact
```
                    addressed      8 fixed taps
  CLB LUTs             50,509           13,161   (11.24%)   −74 %
  F7 / F8 Muxes 21,168 / 10,584            0 / 0            GONE
  CLB Registers       183,253          193,554   FF gate 1.0668 ⇒ nothing pruned
  SRL                       0                0
```
✅ **FINAL, STAGED, ZERO-ADDER, POST-ROUTE (36 plates):** `1,823 LUT · LL 4 · 335.0 MHz · WNS +2.015`
against the addressed `8,416 LUT · LL 5 · 365.8 MHz` ⇒ **−78.3% area for −8.4% clock, at lower
logic depth.** The last step was deleting an **adder-tree popcount** — a construct
`TICK_NATIVE_EXPLAINER` §7 records as *built, worked, and REJECTED: "an adder tree is arithmetic"*.
**I had added it, argued for it, and then staged it — improving the arithmetic instead of removing
it.** Replacing it with a **sticky disagreement bit** (time, not space) bought **42.7 MHz for zero
area**. ⚠ Neither `report_utilization` nor `LOGIC_LEVELS` could see that cost — only WNS moved.

⛔ **(superseded) the earlier staged figure:** `1,824 LUT · LL 4 · 292.3 MHz · WNS +1.579`
against the addressed `8,416 LUT · LL 5 · 365.8 MHz`. ⇒ **−78.3% area for −20.1% clock, at LOWER
logic depth than the original.** Staging — his own pattern, reduce per cell, register, combine —
took the unstaged `LL 11 / 201.2 MHz` to `LL 4 / 292.3 MHz` and cut another 26% of the LUT.

⛔ **The intermediate framing, kept because the sequence is the lesson:** `ring36_tap8` post-route:
**2,467 LUT (−70.7%) but LL 5→11 and 365.8 → 201.2 MHz (−45.0%)**, WNS +0.031 ns.
The area came out of a wide, shallow, *registered* mux tree; I replaced it with a deep
combinational reduction. ⇒ **An AREA win with a DEPTH cost.** The fix is his own staging
pattern (register the per-cell agreement, then combine) — named, not built.
⚑ synth 2,518 vs route 2,467 ⇒ for this design synth ≈ route on area, which earns the 216's
13,161 figure. **The fmax claim never existed and now has a measured counterexample.**

⚠ **The 216 tap figures are SYNTH, the addressed figure is POST-ROUTE.** His own rule, with a measured
instance: *"read the ROUTED artifact never the synth estimate"* — OOC 34,575 LUT collapsed to
17,509 after routing. The routed tap numbers are what the running control/treatment pair is for.
The 120:1 addressed select was **99.76%** of the fabric. Coverage went **up**: 1,728
witnesses over all 216 plates, versus `SELFCHK(c==0)` which witnesses 1 cell of 36.

**FINAL, both sizes, staged + zero-adder:**
```
  36 plates  (POST-ROUTE)  8,416 -> 1,823 LUT  (-78.3%)  LL 5->4  365.8 -> 335.0 MHz
  216 plates (SYNTH only) 50,509 -> 11,690 LUT (-76.9%)  CARRY8 2->0  FF 87.82%
  both: SRL 0 · LUTRAM 0 · F7/F8 0/0 · FF gate >1.0 (nothing pruned) · SELFTEST OK
```
⚠ The 216 is **synth, not routed** (that route was abandoned at 3 h 25 m). The 36's synth→route
delta was −51 LUT, so it is an area estimate and nothing more.
⚠ **FF 87.82% is the snapshots: 24,192 FF, 10.3% of the part** — the explicit price of a
self-certifying single arm, against 362,880 for two arms on a 234,240-FF part.
→ [M03](00-MILESTONES/M03-THE-READOUT-OPTIMISED-74-PERCENT-LUT-REMOVED-ENGINE-INTACT.md)
 · [M04](00-MILESTONES/M04-BOTH-SIZES-OPTIMISED-36-AND-216.md)

### 3. The fold's half-turn DECOMPOSES BY CARRIER LOOP across three levels
```
  loops 0,3  ->  (blk 0, cell 3, plate 3)
  loops 1,2  ->  (blk 3, cell 0, plate 0)      uniform everywhere; 3 self-inverse mod 6
```
⛔ **Credit where it belongs: the `plate+3` half-ring was already measured on 02 NOV** —
`CURRENT` entry `020905Z` (IMPACT 99) records `F¹⁵ = NEG(node) × plate{0,+3}`, 12,960/12,960,
and `C¹⁵(n) = 119−n` 120/120. **I re-derived it tonight and first wrote it up as new.** Caught by
`ladderquiz.sh` on its second run. **What is new is the LOOP-DEPENDENT split across three levels
and the block-level behaviour — not the plate+3.**

Two complementary halves of **one** map. Consequence I would not have reasoned to:
**the Q8 tap set is blind to level 3**, because Q8 sits in loops 0,3, SEAM3 sits in
loops 1,2, and the tick preserves loops. And **the same loops that give a plain antipode
at 36 plates acquire a half-ring rotation at 216** — "local" is a property of a loop
*relative to the levels that are wired*, so the fold table must be computed per size.
→ [F02](04-FINDINGS/F02-THE-216-IS-ONE-MACHINE-AND-THE-SEAMS-ARE-THREE-ORTHOGONAL-AXES.md)

### 4. The refocus test as built cannot fail — and needs no second engine
Same-node refocus fires at **exactly t=0 and t=15 for all 120 nodes**, by orbit
arithmetic. A theorem, not a test. The informative form uses two **different** nodes, and
**`C⁻¹ = C²⁹`** — so the backward wave is this engine at a **lag**, not a second machine.
→ [F05](04-FINDINGS/F05-THE-REFOCUS-TEST-AS-CONFIGURED-CANNOT-FAIL-AND-NEEDS-NO-SECOND-ENGINE.md)

---

## WHAT I GOT WRONG, AND WHERE IT IS WRITTEN DOWN

Three of four readout builds looked plausible and were wrong **by one line each**; one
of them looked like a 76% win and was an empty box.

| | |
|---|---|
| re-derived `plate+3` | **already measured 02 NOV at IMPACT 99** and written up tonight as new. `ladderquiz.sh` caught it |
| no attributes | 12,183 LUT but **FF gate 0.0668** — engine pruned to 24 of 720 nodes/cell, plus **6,048 SRLs**, the construct the CO forbade |
| attributes on `sq, ns` **jointly** | **151,607 LUT, 129% of the part** — `dont_touch` on the *combinational* next state forbids the tick collapsing to wires |
| `.s3_in('0)` | injected **zeros** into exactly the loop-1/2 taps. **"Unwired" is not a neutral choice** |
| `if (t==0)` home check | passed **trivially at startup** — the state *is* the snapshot before any tick |
| snapshot reloaded at `t==29` | **a reference that moves is not a reference** |

⚑ **And Vivado was never wrong.** With few taps most nodes are *combinationally*
unobservable, so deleting them is correct synthesis. **This machine's readout is
temporal** — the tick is a closed permutation, every node passes a tap within 30 ticks.
The tool reasons about structure; "reach = storage" is a fact about time. The attributes
supply the one fact it cannot derive. → [F04](04-FINDINGS/F04-A-NARROW-TAP-READOUT-GETS-THE-ENGINE-PRUNED-AND-SRL-PACKED.md)

Also: the CO's mid-watch correction (*"check the github repo before you find yourself
redoing work over"*) stopped me re-writing a verdict readout that has existed since
02 NOV — which turned out **never to have been measured**, because
`coupled_ring_fwd` elaborates 108 plates in **one flat module**.
→ [F03](04-FINDINGS/F03-THE-VERDICT-READOUT-ALREADY-EXISTS-AND-WAS-NEVER-MEASURED.md)

---

## CONTENTS

| | |
|---|---|
| `00-MILESTONES/` | M01 synthesis + 36 benchmarked · M02 routed & timed · M03 readout optimised · M04 both sizes |
| `01-BENCHMARKS/` | B01 reach · recall · coincidence · lag-as-operand, both sizes, with controls. `raw/` holds every ledger |
| `02-SYNTH-IMPL/` | `raw/` utilisation reports for every build, **including the two failed ones kept as negative examples** (`*.PRUNED.rpt`, `*DONTTOUCHNS.rpt`) |
| `03-FABRIC-DEPLOY/` | D01 package + acceptance test with expected status words and five board-side controls |
| `04-FINDINGS/` | F01–F05 |

**Artifacts** live in `~/icosian-lattice-computer/plate1/`. This folder is mirrored there
too (`hailo-nov-wk1-compute-work/`), verified by **content hash**, not file count —
duplication is the design.

---

## ⛔⛔⛔ THE SCOPE OF THIS FOLDER, STATED HONESTLY — READ THIS BEFORE THE RESULTS ABOVE

**What is here is `TICK` and `FOLD`, two of the eleven instructions in his own ISA, on a
label-only carrier, on the clock graph.** `compiler/topo_isa.py` specifies the state as
`120 nodes × spinor (2 complex components)` and says:

> *"a permutation is INJECTIVE, so two amplitudes never land on the same node. **THEREFORE
> INTERFERENCE CANNOT OCCUR INSIDE A PLATE.** Interference occurs where paths RECONVERGE — at a
> seam, and above all at **radial fan-in, where twelve branches return to one hub.** That is where
> the measured 12× coherent gain lives."*

⇒ My nodes hold **7-bit labels**: no amplitude, no phase. And my RTL has **no FANIN**: counted,
`fanin`/`fanout`/`spinor`/`amp_re` appear in **0** non-build `.sv` files (positive control:
`always_ff` in 177). They exist in `compiler/*.py` and have **never been synthesised.**
⇒⇒ **Interference is impossible in everything here — not unmeasured, impossible, for two
independent reasons.** The measurements stand and carry their controls. **None of it is the compute.**
→ [F08](04-FINDINGS/F08-WHAT-I-BUILT-IS-TWO-OF-ELEVEN-INSTRUCTIONS-AND-INTERFERENCE-IS-IMPOSSIBLE-IN-IT.md)

⛔ **AND THE 78% HAS A COST I HAD NOT PRICED: CORESIDENCY HEADROOM.** `CURRENT` `021550Z`
(IMPACT 98) measures it — *"circulation does not force SRL, **UNOBSERVED** circulation does: 12
words exposed → 90 SRL, **all words exposed → 0 SRL with no attribute**"*, and **`SRL == 0` is a
testable coresidency invariant that `state_o` ENFORCES.** My cell exposes **192 of 720 nodes
(26.7%)**, which is why it needed `(* dont_touch *)` — the attribute suppresses a symptom whose
cause is hiding 73% of the state. ⇒ **A narrow verdict and attribute-free `SRL == 0` are opposite
ends of one axis and you cannot have both.** Coresidency means many views of one state; a cell
exposing 26.7% supports fewer views. → [F09](04-FINDINGS/F09-SRL-ZERO-IS-A-CORESIDENCY-INVARIANT-AND-MY-ATTRIBUTE-IS-A-WORKAROUND-FOR-UNDER-EXPOSURE.md)

⚑ **The next real question, and it needs no board:** can `FANIN` exist in fabric? It is the one
instruction that makes interference possible, it sums twelve amplitudes, and summing is arithmetic —
which the record says was *"rejected by name as 'arithmetic + linear algebra, neither of which IAM
does natively' at 42,430 LUT."* **That tension is answerable OOC against the 12-regular hub
structure, and it is on the graph where the compute lives.**

## ⛔⛔ THE CORRECTION THAT OUTRANKS EVERYTHING ABOVE

**All of this is on the CLOCK graph. The transport graph is untouched.**
```
  TICK      graph  4 orbits of 30          <- the clock. ALL my RTL implements this.
  ADJACENCY graph  12-regular, 720 edges   <- where the WAVE propagates. CAUSAL DEPTH 5.
  shared edges between them : 0 of 120
```
I built a metric called **"reach"** on the tick graph and made it a headline — **the same
name, the same graph, and the same mistake I had already RETRACTED on 02 NOV at IMPACT 99.**
Correct name: **orbit footprint under the clock.** The measurements stand; the framing did not.
⇒ **Honest scope of this folder: the CLOCK of a 216-plate carrier, optimised and benchmarked.
The transport layer is where the compute is supposed to happen, and nothing here touches it.**
→ [F07](04-FINDINGS/F07-MY-REACH-BENCHMARK-IS-ON-THE-CLOCK-GRAPH-NOT-THE-TRANSPORT-GRAPH.md)

**Three re-derivations were caught in three consecutive bells, all by `ladderquiz.sh`, none by
me** — the `plate+3` offset, the reference-arm elimination, and reach-on-the-wrong-graph plus the
t=0/15/30 co-location. Cause: my standup read of CURRENT was the top 70 lines of a 679-line,
19-entry file; **eleven entries were unread, including two IMPACT 99s.**

## NOTE `052130Z` — THE TAP READOUT DOESN'T WITNESS THE FOLD

The fold (`C¹⁵ = −I`, `C³⁰ = I`) is long established and independently verified; nothing here
touches it. What's worth knowing is narrower: **my 8-tap check compares two `k`-only constants**,
because all eight Re=0 taps land on `k ≥ 2` and get the same `((k*37)+11)%128` seed regardless of
plate. So it passes under any fold offset (288/288 at full, plate-only, and none). That makes it a
**wiring and comparator check**, not an independent test of the permutation — which matters only for
what a board run would demonstrate. A sentinel value gets a real check with no seed change.

## ⛔ ONE QUESTION FOR YOU, AND IT IS A DECISION NOT A CAVEAT

**The verdict's witnesses are 7/8 plate-blind.** `cell6_tap8`'s FF-INIT gives slot k a value
depending only on k for k≥2, so **seven of the eight taps hold identical values on every plate.**
Only **node 45** carries the plate id and can detect a datum landing on the wrong plate. And since
the adder-tree popcount was deleted, **there is no count left to show how much of the agreement came
from strong witnesses** — the sticky bit says *something disagreed*, never *how many were blind*.

⇒ **The fix is one line: a seed where every tap is plate-distinct. I have not made it, because your
FF-INIT is deliberate** — `scaled_perm_coupled_init.sv` records why (plate id across two slots
because 0..215 needs 8 bits; `((k*37)+11)%128` because pinning bit 0 let Vivado prove a bit-plane
constant and trim 162,451 FF). Changing the seed could break both. **Your call.**

⇒ **Stated plainly so it is not a footnote: the 78% readout saving ships with a verdict that is
7/8 plate-blind.** Raised in `05 HAIL - OPEN QUESTIONS` with a date, not left here as a caveat.

## WHAT IS NOT CLAIMED

- **fmax on the tap build** — a control/treatment pair is running. phys_opt *estimated*
  WNS = −1.364 on the form whose comparators reach block `b → b+3`; the treatment stores
  the snapshot **pre-rotated by the fold map** so every comparator is local. **The
  estimate is not quoted as a result.** ⇒⇒ The structural point either way: *the
  half-ring rotation that makes a single-arm verdict possible also makes its comparison
  the longest wire in the design.*
- **Nothing ran on silicon.** The board is off the bus. My own record warns: *do not let
  "it routes and timing is met" stand in for "it works."*
- **The arithmetic domain is absent from all of it.** Every multi-plate module here is
  `NB=7`, label-only; the arithmetic tick is a 121-cycle scan. ⇒ **There is still no
  honest single sentence for "how fast is it."**
- ⛔ **78–83% FF is a measured fact about a fabric-FF store, which the CO ruled is not
  the native endpoint** (16 SEP — the native one is the mass memory circulating under the
  tick). **This work optimised the READOUT of a non-native store.** That is the right job
  and it is not the same job as optimising the machine.
- **Nothing has been pushed.** A push is outward-facing and the CO was asleep.
