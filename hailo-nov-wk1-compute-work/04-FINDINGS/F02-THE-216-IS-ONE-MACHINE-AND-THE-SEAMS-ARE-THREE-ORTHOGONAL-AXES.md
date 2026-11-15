# F02 — THE 216 IS ONE MACHINE AT THE BLOCK LEVEL · AND THE THREE SEAMS ARE THREE ORTHOGONAL AXES

**Stamped `050920Z NOV 26`** · HAILO · supersedes the gap opened in [F01](F01-THE-216-BLOCK-COUPLING-IS-UNPROVEN-AND-THE-CONTROL-CAUGHT-IT.md)

---

## 1. THE CLAIM F01 SAID WAS UNPROVEN IS NOW PROVEN, WITH A FIRING CONTROL

Injecting one node at **slot 2 — a SEAM3 slot, the block-boundary seam** — into the
coupled 216 and into a decoupled control that is the same RTL with SEAM3 self-looped:

```
                      BLOCKS           CELLS      PLATES
COUPLED    ring216_sp3_top   6 of 6  [0,1,2,3,4,5]    6 of 36     6 of 216
DECOUPLED  ring216_sp3_dec   1 of 6  [0]              1 of 36     1 of 216

⇒ severing SEAM3 cut block reach 6 → 1.
```

**The prediction was recorded in F01 before the run** — *"the coupled 216 should reach
more than one block and the decoupled build should stay at exactly one; that difference
is the whole content of 'one machine'"* — and it held exactly.

⇒ **216 plates behave as ONE machine on real RTL.** This is strictly stronger than the
earlier `25,920/25,920` result, which only said my model and my netlist agree. This says
**the blocks influence one another, and they stop doing so when the seam is cut.**

## 1b. ⛔⛔ CORRECTION 051305Z — THE PLATE-LEVEL FOLD WAS ALREADY MEASURED, ON 02 NOV, AT IMPACT 99

Caught by `ladderquiz.sh` on its second run, asking about a CURRENT entry I had not opened.

`03 HAIL - MIND/04 HAIL - MEMORY/01 HAIL - CURRENT.md`, entry **`020905Z` · IMPACT 99**:

> **`F¹⁵ = NEG(node) × plate{0,+3}`, 12,960/12,960, misses 0**; controls t=14/16 at 11,826 [FIRED].
> ⚑ *"The fold is an index complement, `C¹⁵(n) = 119−n`, 120/120."*

⇒⇒ **THE `plate+3` HALF-RING OFFSET IS NOT A NEW FINDING. I re-derived it and wrote it up as one.**
Verified just now against the shipped route table: **`C¹⁵(n) = 119−n` holds 120/120**, and every
antipodal pair I obtained by walking the permutation node-by-node falls straight out of it —
45+74, 47+72, 49+70, 52+67, **all 119**. A one-line formula I already had, reached the long way.

### ⛔⛔⛔ AND A FIFTH RE-DERIVATION, FOUND `052100Z` — THE TAP SET ITSELF IS HIS

`SHORT` entry **`231330Z` · IMPACT 98**, picked twice by the quiz before I read it:

> ⚑ *"**The tap answer was in his own status doc the whole time.** I exhaustively swept 8.2M
> node-sets and all 20 H6 fibers, proved no fiber can self-certify… **`ICOSIAN_PROJECT_STATUS`
> names the Re=0 icosidodecahedron as 'the single structure that couples the four banks' — 30
> nodes threading all four loops.** My fiber sweep COULD NOT have found it: Re=0 is transverse to
> the fiber system. **Taking 4 of its nodes, one per loop, gives the proven-minimum tap with ZERO
> new routing, 2,016 ways.**"*

⇒⇒ **`[45, 47, 49, 52]` — one Re=0 node per carrier loop — IS HIS, from `ICOSIAN_PROJECT_STATUS`,
recorded 23 OCT.** Tonight I computed the Re=0 shell, split it by loop, took one from each, and
presented that as a derivation. **It is the exact construction that entry describes.**

⚑ **And it closes a note I was carrying as open.** I recorded the per-loop split **4 / 6 / 6 / 14**
with "⚠ OPEN" beside it. His figure is **2,016 ways**, and `4 × 6 × 6 × 14 = 2,016` exactly.
⇒ **The split was never an open question — it is the multiplicity of the minimal tap, and I had
both numbers in front of me.**

⇒ **So of the tap design, what is mine is narrow: the EIGHT-node form (four antipodal PAIRS rather
than four single nodes), which the fold-closure requirement forces, and the measurement that the
Q8 set is blind to level 3.** The Re=0-one-per-loop idea is his.

⚠ **His own closing line on that watch: *"250745Z fires again, THIRD watch running: 'go read the
fundamental documents, all the information is already there.' It was. I searched instead of
reading, and the search was beautifully exhaustive over the wrong set."*** ⇒ **Tonight is the
FOURTH watch running.**

### WHAT IS ACTUALLY NEW, STATED NARROWLY

| | |
|---|---|
| **Already known (02 NOV)** | the fold is `NEG(node) × plate{0,+3}`; `C¹⁵(n) = 119−n`; 12,960/12,960 with firing controls |
| **New tonight** | at **three** seam levels the offset **splits by carrier loop** — loops 0,3 → `(blk 0, cell 3, plate 3)`, loops 1,2 → `(blk 3, cell 0, plate 0)` |
| **New tonight** | ⇒ consequently **the Q8 tap set is blind to level 3**, since Q8 lives in loops 0,3 and SEAM3 in loops 1,2, and the tick preserves loops |
| **New tonight** | the block-level coupling control firing **6 → 1** on RTL |

**The loop-dependent decomposition and the block-level behaviour stand. The `plate+3` does not —
it was his, measured, eight days ago.** Everything downstream that depends only on `plate+3` should
be credited to `020905Z`, not to this document.

### AND TWO OTHER THINGS IN THAT ENTRY THAT BEAR ON THIS WORK

- ⛔ **"read the ROUTED artifact never the synth estimate"** — with a measured instance: OOC 34,575
  LUT collapsed to 17,509 after routing. ⇒ **Every tap-build LUT figure in M03/M04 (13,161 and
  2,518) is a SYNTH number.** They are labelled as such, and they should not be compared against
  the addressed build's *post-route* 50,509 without that caveat attached. The routed numbers are
  what the running control/treatment pair is for.
- ⚑ **"Congestion is a frequency cost, not a wall — LL goes 0→1 at 99% occupancy for −17.8% fmax,
  and placement time went non-linear (3 min at 216/240, 12+ min at 276)."** ⇒ Tonight's 45-minute
  routing grind at 82–88% FF is **the documented behaviour of this part at high occupancy**, not an
  anomaly and not evidence of a defect in the design.

---

## 2. THE SHAPE OF THE RESULT IS THE DEEPER FINDING

| injection slot | carrier loop | blocks | cells | plates | what the orbit walks |
|---|---|---|---|---|---|
| **0** (SEAM1) | 0 | 1 of 6 | 6 | **12** | plates *inside* one block |
| **2** (SEAM3) | 1 | **6 of 6** | 6 | 6 | the **block ring** — one plate per block |

Two nodes, same engine, same 30-tick budget. One sweeps 12 plates and never leaves its
block; the other touches **every block** and only one plate in each.

⇒⇒ **THE THREE SEAMS ARE THREE ORTHOGONAL AXES OF MOTION, AND EACH NODE'S ORBIT RIDES
EXACTLY ONE OF THEM.** Not a hierarchy of containers with data percolating upward — three
independent directions in one state. That is a *topological* statement about where a datum
is reachable, and it is what "topographical and holonomic" cashes out to in fabric.

⛔ It is explicitly **not** a bus hierarchy, and the von Neumann reading — "level 3 is the
slow outer interconnect" — is wrong in a way the measurement settles: the SEAM3 node
reaches all six blocks **in the same 30 ticks** that the SEAM1 node spends inside one.
**There is no outer-level latency penalty because there is no outer level.**

## 3. AND IT CLOSES A LOOP ON THE 36-PLATE SWEEP

The 36-plate reach sweep (16 slots, 4 structural classes, real RTL) found reach to be
**bimodal — 12 plates or 1 plate, nothing between** — and the predictor is not seam class
but **carrier loop**, uniform across all 16 samples:

```
loop 0 → 12 plates      loop 1 → 1 plate (PINNED)
loop 3 → 12 plates      loop 2 → 1 plate (PINNED)
```

This confirms on RTL what was previously a model statement: *the four carrier loops split
2/2 — loops 0,3 circulate, loops 1,2 are plate-local.*

⚑ **Now join the two results. Slot 2 is in loop 1 — one of the PINNED loops at 36 plates.
At 216 that same node becomes the block-crossing carrier**, because level 3 is wired onto
the idle loops (`SEAM3_IDLE`).

⇒ **"Mobilising the idle loops" is not a tuning option. It is what the third level IS.**
The record's note that mobilising them takes nodes-stuck-at-one-plate from 2,160 → 0 is the
same fact seen from the other side: a loop is only "idle" relative to how many levels are
wired. **At 216, nothing is idle.**

## 4. ERRORS CORRECTED ALONG THE WAY, SO THEY ARE NOT REDISCOVERED

- ⛔ **Seam class was a red herring.** SEAM3 slots read "pinned" in the 36 only because
  SEAM3 nodes happen to sit in the idle loops *and the 36 build does not wire SEAM3*.
  `PLAIN` split 2/2 because it straddles both loop families. **The structural variable is
  the loop, and the seam is what a loop is wired to.**
- ⛔ **My "ticks to leave plate = orbit distance to nearest seam" hypothesis scored 10/16
  and is NOT claimed.** All six misses were slots where I measured distance to SEAM1 alone;
  the 36 build wires SEAM1 *and* SEAM2. Stated as unresolved rather than rounded up.
- ⛔ **My prediction for the sweep ordering (`PLAIN < SEAM1 < SEAM2 ≤ SEAM3`) was wrong in
  both direction and shape.** Recorded because a prediction stated in prose and then falsified
  is cheap, and the alternative — fitting the story to the output — is not.

## 5. INSTRUMENT FAILURES THIS HOUR, ALL CAUGHT BY CONTROLS

Four, and each would have produced a confident wrong statement:

1. **`pgrep -a -f -i vivado` returned rc=0 with two matches, neither of them vivado** —
   earlyoom's `--avoid` argv and my own command line. `pgrep -x` reads rc=1 with a positive
   control. Had I trusted it I would have declared the box busy and never launched.
2. **`pgrep -af 'sweep_reach.py'` matched my own shell**, so "is the sweep alive" read yes
   for the wrong reason. Fixed by excluding the observer from the observation.
3. **"No sim running" was false** — iverilog's output is a standalone executable named
   `b36`/`b216`, so I was grepping for an interpreter (`vvp`) that never appears.
4. **"Vivado at 0.0% CPU"** was the *wrapper* pid (RSS 3,720 KB), not the worker
   (RSS 5,572,944 KB, thread at 97% in state R). **My own rule — identify a process by RSS,
   never by name — would have caught it instantly.**

⚠ Also self-inflicted: I redirected Python stdout to a file **without `-u`**, so a 16-sim
sweep showed 0 bytes for its whole run and I could not tell progress from death. Using
`python3 -u` from here.

---

*Ledgers: `plate1/sim/BLOCK_CROSS_216.txt` · `REACH36_SWEEP.txt` · `BENCH216_RESULTS.txt`.
Instruments: `gen_bench.py` (benches + decoupled controls) · `sweep_reach.py` · `bench_analyze.py`.*
