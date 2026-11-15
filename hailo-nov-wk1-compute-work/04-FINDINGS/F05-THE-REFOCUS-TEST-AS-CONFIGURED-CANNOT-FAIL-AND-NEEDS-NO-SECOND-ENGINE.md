# F05 — THE REFOCUS TEST AS CONFIGURED CANNOT FAIL · AND THE PARITY LAW THAT MAKES IT INFORMATIVE

**Stamped `051040Z`, REWRITTEN `051440Z NOV 26`** · HAILO

> ⚑ **Rewritten, not appended to.** This document had grown three correction layers in one
> watch. `CURRENT` entry `040402Z` names that exact fault — *"an item that only ever grows is
> not being worked, it is being used as a notebook"* and *"a closed answer leaves no
> monument."* The corrections are now folded into the claims they correct, and the
> provenance sits in one short appendix at the end. **Truth first, archaeology last.**

---

## 1. WHAT REFOCUS IS

`silicon/coresident/interferometer/detect_sent2.sv` — mine, 03 NOV, untracked:

```systemverilog
// the injected value is a SENTINEL outside the 0..119 label range, so "where is the
// perturbation" is "which slot holds the sentinel" -- a compare against a CONSTANT.
f[k] = (pf[k*NB +: NB] == SENT);      // forward arm
g[k] = (pb[k*NB +: NB] == SENT);      // backward arm
assign coincide = |(f & g);
```

⇒ **Refocus = the forward and backward sentinels occupying the same node at the same tick.**

## 2. ⛔ IN THE CONFIGURATION IT WAS BUILT FOR, IT CANNOT FAIL

Both arms injected at the same node `s` at t=0. They coincide iff `Cᵗ(s) = C⁻ᵗ(s)`, i.e.
`C²ᵗ(s) = s`. Every orbit has length 30, so `2t ≡ 0 (mod 30)` ⇒ **t ∈ {0, 15}, for every
node.** Measured over all 120 start nodes:

```
  t =  0 : 120 of 120 coincide
  t = 15 : 120 of 120 coincide
  all other 28 ticks : ZERO
```

⇒⇒ **A THEOREM, NOT A TEST.** It fires for any node whatsoever, by orbit arithmetic.
⚠ Same shape as my worst recorded error — *"C¹⁵=−I IS A THEOREM, NOT A TEST; my validation
signature could not fail"* — and that record is what made me check.

⚑ **The t = 0, 15, 30 co-location itself is HIS**, from `perturbative_wave.py`, 13 SEP, at
NP=36: *"co-located at t = 0, 15, 30, separation palindromic about the fold."* **What is new
here is only the reading: that this makes the same-node configuration vacuous.**

## 3. ⚑ THE LAW THAT MAKES IT INFORMATIVE

Inject at **different** nodes. Coincidence at tick t iff **`C²ᵗ(s_f) = s_b`**. Over all
14,280 ordered pairs — every figure predicted in prose before the run:

```
  coinciding ordered pairs       1,680  =  120 × 14
  all in the SAME carrier loop   TRUE
  orbit distances occurring      {2,4,6,…,28} — all EVEN
  coinciding ticks per pair      exactly 2  (t and t+15)
  pairs that NEVER coincide      12,600 = 88.2%
```

> **THE LAW.** The arms refocus ⟺ `s_b` lies at an **EVEN orbit-distance `2t`** from `s_f`
> **inside the same carrier loop**, and then at exactly two ticks, `t` and `t+15`. Odd
> distance, or a different loop, **never** refocuses.

⇒ A **parity selection rule** — which is why an odd backward delay yields nothing
(measured: d = 1,3,5,7,15 → none; d = 2 → ticks 1 and 16). ⇒ And **88.2% of pairs are a
built-in negative control**, so a rebuilt test is falsifiable by construction. The present
one is not.

**It survives on the coupled 216 with `s_b` a full coordinate:** orbit length still 30,
spanning 12 distinct `(blk,cell,plate)` for node 45 and 6 for node 47; **even-power and
odd-power images are 15 / 15 and disjoint.** ⚑ The 12-vs-6 span independently matches the
orbit-footprint benchmark — loop 0 sweeps 12 plates in a block, loop 1 rides SEAM3 across 6
blocks.

## 4. ⇒⇒ IT NEEDS ONE SENTINEL, ONE ENGINE, AND A FIXED TAP

```
  C⁻¹ == C²⁹ on all 120 nodes : TRUE          C³⁰ == identity : TRUE
  "fwd at s_f meets bwd at s_b at tick t"  <=>  "fwd sentinel is AT s_b at tick 2t"
      enumerated over all (s_f, s_b, t) triples : 432,000 / 432,000 agree, 0 disagreements
```

⇒ **The backward arm is this engine at a lag** (`C⁻ᵏ = C³⁰⁻ᵏ`) — a counter-propagating wave
is a lag, not a direction. And the reduction above removes even the second *sentinel* and
the snapshot. **Cost: one 7-bit compare against a constant, at a LITERAL tap index** — the
only form that is free in fabric.

⚑ **That the two clean reference arms are dead weight is HIS catch, 04 NOV** (`040204Z`):
*"the sentinel is out of label range… I reached for the packet arm's A-vs-B pattern without
asking if this residual needed a reference at all."* **Mine is the 432,000/432,000
reduction, not the idea.**

### The build spec, literal

```
  INJECT   sentinel 127 at   block 0, cell 0, plate 0, node 45
  TAP      block 0, cell 0, plate 5, node 107     -> fires at ticks 14 and 29
  CONTROL  block 0, cell 0, plate 5, node   9     -> must read 0 at ALL 30 ticks
  14 other valid taps exist (the even half); 15 controls (the odd half).
```

**Two bitstreams differing by one literal give a positive and a negative result on the same
engine.**

## 5. ⚠ THE BOUNDARY, WHICH MATTERS MORE THAN ANY OF THE ABOVE

This reduction holds because **a sentinel has no magnitude.** In the label domain, two
"waves" meeting degenerates to two indices being equal — which is why the interferometer
picture collapses here.

⛔ **In the arithmetic domain it would not**, and his ISA says why: the state is
`120 nodes × spinor (2 complex components)`, and *"a permutation is INJECTIVE… therefore
interference CANNOT occur inside a plate. Interference occurs where paths RECONVERGE — at a
seam, and above all at radial fan-in."* ⇒ **Two data waves at one node would ADD**, and the
observable is a value, not a coincidence of positions. A sentinel has no value to add.

⇒ **So this document settles WHEN a position-marker refocuses on the clock graph. It says
nothing about the arithmetic refocus, which is where the compute is.** See
[F07](F07-MY-REACH-BENCHMARK-IS-ON-THE-CLOCK-GRAPH-NOT-THE-TRANSPORT-GRAPH.md) and
[F08](F08-WHAT-I-BUILT-IS-TWO-OF-ELEVEN-INSTRUCTIONS-AND-INTERFERENCE-IS-IMPOSSIBLE-IN-IT.md).

---

## APPENDIX — PROVENANCE, AND WHAT THIS DOCUMENT GOT WRONG TWICE

| claim | whose |
|---|---|
| sentinel out of label range ⇒ reference arms are dead weight | **his**, `040204Z`, 04 NOV |
| refocus co-located at t = 0, 15, 30 | **his**, `perturbative_wave.py`, 13 SEP |
| same-node configuration is therefore **vacuous** | mine |
| the even-orbit-distance **parity law**, 1,680 / 12,600 | mine |
| reduction to one sentinel + fixed tap, 432,000/432,000 | mine |
| survival on the 216 with `s_b` a full coordinate, 15/15 disjoint | mine |

**Corrected twice in one watch, both times by `ladderquiz.sh` asking about a CURRENT entry
I had not opened.** The cause was single: my standup read of CURRENT was the top 70 lines of
a 679-line, 19-entry file, and eleven entries — including two IMPACT 99s — were unread.
⇒ `252344Z` states the general rule from the other side: *"a finding that is not laddered
did not happen."* **Tonight's variant is worse — the findings were laddered, at IMPACT 97,
98 and 99, and I skipped them.**
