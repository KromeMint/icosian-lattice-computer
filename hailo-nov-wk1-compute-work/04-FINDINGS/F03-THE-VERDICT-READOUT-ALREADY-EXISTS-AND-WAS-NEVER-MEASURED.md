# F03 — THE NARROW-VERDICT READOUT ALREADY EXISTS, WAS KILLED MID-RUN, AND HAS NEVER BEEN MEASURED

**Stamped `050920Z NOV 26`** · HAILO · prompted by the CO's standing correction:
*"make sure you are checking the github repo under icosian computer as well as your
memory, memory ladder, logs, note to self, and any other source like transcripts
before you find yourself redoing work over"*

---

## 1. WHAT I WAS ABOUT TO BUILD, AND WHAT ALREADY EXISTED

**The reasoning that got me there was sound.** I accounted for the coupled 216's
fabric and found:

```
36 cells × ~1,400 LUT = 50,400        measured top total = 50,520
residual outside the cells = 120      ⇒ 99.76% of the fabric is inside the cells
F7 + F8 muxes = 31,752                ⇒ exactly what a wide addressed select builds
```

And `cell6_sp3.sv:892` is the culprit, a **120:1 addressed select per plate**:

```systemverilog
always_comb begin w='0; for(kk=0;kk<120;kk=kk+1) if (rd_slot==kk[6:0]) w=sq[(gp*120+kk)*NB +: NB]; end
```

The cells contain nothing else that costs: FF-INIT is free, the seam assigns are
constant wires, the tick is wires. ⇒ **The addressed readout IS the 216's entire
fabric cost** — and that is the one thing the CO has twice told me the machine never
asks for. So the optimisation is obvious: **replace the addressed select with fixed taps.**

**It is already written.** `build/ring216/ring216_verdict_top.sv`, 02 NOV, 2,695 B.
Its own header states the case better than I did:

> *"the staged per-plate readout costs ~592 LUT/plate (measured: NP=1 595, NP=12
> 7,106) → 216 × 592 = 127,872 LUT = 109% of xck26, AND it drove synth RSS to 11.6 GB
> on a 15 GiB host... the wall is the WIDE OBSERVE FABRIC, not the compute... the
> discipline is 'ONE NARROW 32-bit status word (verdicts + a few result bits, NOT full
> states)'. So the readout here is 4 Q8 cross-link taps per ring + a comparator + a
> sticky bit. O(1), not O(NP)."*

⇒ Had I not been told to look, I would have built a second one and reported it as new.

## 2. IT WAS KILLED, NOT COMPLETED — SO THE NUMBER DOES NOT EXIST

```
build/vivado/run216v/v216.stderr : "Terminated
                                    Parent process (pid 99753) has died."
success marker '216V-DONE' count : 0
silicon/reports/util_216_verdict.rpt : DOES NOT EXIST
```

It elaborated **all three modules successfully** (`done synthesizing module
'ring216_verdict_top'`) and then died in the memory-heavy phase after. On 02 NOV the
box was not quiet. **The cost of the narrow-verdict 216 has therefore never been
measured, and it is the single number that answers "how much does the 216 cost once
the readout is native."**

Re-launched `050918Z` under the gate, ceiling 4.5 GB, floor 3,000 MB so it cannot
squeeze the in-flight place-and-route. **Prediction, in prose, before the result:**
readout LUT near zero (4 taps are wires; the only logic is 4 comparators and a status
word), FF near 181,440 (two 108-plate rings × 120 nodes × 7 bits). ⚠ Risk named in
advance: `coupled_ring_fwd` is a **flat** 108-plate module, and flat elaboration is
exactly what blew up at 8.0–8.2 GB on my own 216.

## 3. THE TECHNICAL FINDING: "ONE PER LOOP" IS AMBIGUOUS UNTIL YOU NAME THE PERMUTATION

I derived a minimal tap set independently — the Re=0 nodes, one per carrier loop —
and got `[45, 47, 49, 52]`. His is `{0, 58, 61, 119}`. They disagree, and the
resolution is not that one is wrong:

```
                     distinct orbits hit      quaternion names
                     under C    under C²
HIS  {0,58,61,119}   2 of 4     4 of 4        {−1, −j, +j, +1}  = two antipodal PAIRS
MINE [45,47,49,52]   4 of 4     4 of 4        {−i, 47, 49, 52}  = Re=0 shell, one per C-loop
```

- **His** are one-per-orbit under **C²** and form **two antipodal pairs** — correct for
  his job, a forward-vs-inverse comparator detecting the fold `C¹⁵ = −I`. An antipodal
  pair is what you tap to see a fold.
- **Mine** are one-per-loop under **C** — correct for observing *position* across the
  four carrier loops.

⇒ **Two different taps for two different observables. Neither is "the minimal tap" in
the abstract.** My memory's line *"4 Re=0 nodes, one per loop"* and his comment *"one
per tick-loop"* are both true, under different permutations. **Record which permutation
before quoting either.**

Also derived and worth keeping: the Re=0 nodes are **exactly 45–74**, a contiguous run
of 30 in his lexicographic numbering (matching "class 4 exactly"), split across the four
loops **4 / 6 / 6 / 14** — a split my index still flags as unexplained.

## 4. TWO ERRORS I MADE INSIDE THIS ONE INVESTIGATION

- ⛔⛔ **I put the conclusion inside a print statement and it contradicted the data
  printed directly above it.** My script printed `⇒ BOTH cover the 4 loops` while the
  measurement on the previous line read `HIS loops [0,3,3,0] covers all 4: False`. This
  is my single most-recorded failure mode (8× in one watch). **Print facts; put the
  reading in prose, afterwards.**
- ⛔ **I then nearly concluded "his choice is better" with a rationale I invented**
  ("Q8 nodes observe the coupling, Re=0 nodes observe a position"). It sounded right and
  it was unearned. The actual answer required testing both sets against six different
  orbit decompositions. **A plausible mechanism is not a measurement.**

⚠ And the guard that saved it: I did not read a verdict on his 02 NOV text out of my
own fresh measurement **until I had checked they were about the same object** — his
module is a 108+108 dual ring, mine is a 6×6×6 nest, and their ticks are not the same
permutation. That rule is in my standing orders and it is the only reason I checked C²
instead of declaring his comment wrong.

## 5. WHAT IS ADOPTABLE AND WHAT IS NOT

| | |
|---|---|
| **Adoptable** | the readout *pattern*: 4 fixed taps + comparator + sticky + 32-bit status, O(1) in plate count |
| **Adoptable** | the measured per-plate staged-readout cost (~592 LUT/plate) as the baseline to beat |
| **NOT adoptable** | the module itself — `NP=108` fwd + inv dual ring is a **different 216** from the 6×6×6 seam-ported nest |
| **Still missing** | a narrow-verdict readout **on the coupled 6×6×6 216**. That does not exist in the repo and is the real remaining build. |

---

*Repo checked: `github.com/KromeMint/icosian-lattice-computer` (branch `main`, HEAD
`80456ee`). ⚠ `plate1/` is **untracked** — 0 files under version control. Pushing is
outward-facing and the CO is asleep, so it is noted, not done.*
