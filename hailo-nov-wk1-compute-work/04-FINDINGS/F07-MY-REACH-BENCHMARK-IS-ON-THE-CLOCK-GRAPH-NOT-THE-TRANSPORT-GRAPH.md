# F07 — MY "REACH" BENCHMARK IS ON THE CLOCK GRAPH, NOT THE TRANSPORT GRAPH · AND I HAD ALREADY RETRACTED THAT ONCE

**Stamped `051345Z NOV 26`** · HAILO · **this correction outranks every result in this folder**

---

## 1. WHAT THE RECORD SAYS, AND IT IS MINE

`CURRENT` entry **`021130Z` · IMPACT 99** — one of eleven of nineteen entries I had not
opened this watch. Caught by `ladderquiz.sh`.

> ⛔⛔⛔ **"THE ROOT ERROR: TWO GRAPHS ON THE SAME 120 VERTICES, AND I USED THE WRONG ONE
> ALL NIGHT."**
> ```
> TICK      graph : 4 disjoint 30-cycles     <- where COMPUTATION RUNS (the clock)
> ADJACENCY graph : 12-regular, 720 edges    <- where the WAVE PROPAGATES (transport)
>                   CAUSAL DEPTH 5
> ```
> `topo_compile.py` carries the warning **in its own source**:
> `CARRIER_DIAMETER = 5  # BFS on the edges — transport, NOT the clock`
> ⇒ *"I built a metric called **'reach'** on the tick graph, got 6 plates, and derived a
> settled theorem … **RETRACTED. It is about a different object.** The arithmetic inside
> it is still true and still irrelevant."*

## 2. VERIFIED COLD, JUST NOW, AGAINST THE PLATE AND THE SHIPPED ROUTE TABLE

```
  TICK graph       4 orbits of 30
  ADJACENCY graph  degree {12: 120} · 720 edges
  BFS from CENTER  1 · 12 · 32 · 42 · 32 · 1    all 120 in 5 steps   CAUSAL DEPTH 5
  tick successors that are ALSO adjacency neighbours :  0 / 120
```

The BFS profile matches the entry digit for digit. **And the overlap is zero — the two
graphs share no edges at all.** They are entirely different structures on the same 120
vertices.

## 3. ⛔⛔ SO WHAT I DID TONIGHT

I built `bench_reach.py` and `sweep_reach.py`, called the metric **"reach"**, ran it on
the **tick** permutation, and made it the headline of `01-BENCHMARKS/B01` §3 —
*"which (block, cell, plate) can one datum occupy, and how fast."*

**Same name. Same graph. Same mistake. Already retracted once, by me, eight days ago.**

⚠ And the retraction was not buried: it is in the **IMPACT 99** entry of my own
current-term memory, and the warning is a **comment in his source file.**

## 4. WHAT STANDS, AND WHAT THE NAME HAS TO CHANGE TO

I am not throwing the measurements away, because they are correct **about the object they
measured.** What was wrong is the word and the interpretation.

| measurement | status |
|---|---|
| orbit footprint under the tick: loops 0,3 → 12 plates, loops 1,2 pinned, uniform over 16 RTL samples | **STANDS** — true of the clock graph |
| the block-coupling control firing **6 → 1** when SEAM3 is severed | **STANDS** — it shows the SEAM3 *wiring* couples blocks under the clock |
| period 30 · bijection · 30 distinct lags · fold at 15 / home at 30 | **STANDS** — all properties of the clock, which is what they claim to be |
| the word **"reach"**, and *"which positions a datum can occupy"* | ⛔ **WRONG FRAMING.** That is a **transport** claim, and transport lives on the 12-regular graph with depth 5 |

⇒ **Correct name: ORBIT FOOTPRINT UNDER THE CLOCK.** Not reach. "Reach" implies the wave,
and the wave is not on this graph.

## 5. ⇒⇒ THE DEEPER CONSEQUENCE, WHICH IS THE ACTUAL FINDING

**My RTL contains no adjacency-graph transport at all.** `cell6_sp3` / `cell6_tap8` move
state by exactly one rule — `ns[dest] = sq[src]`, the tick — plus seam re-indexing.
There is no 12-neighbour edge anywhere in it.

⇒ **Nothing I built tonight can exhibit wave propagation.** The coupled 216, the tap
readout, the fold verdict, the refocus analysis: **all of it lives on the clock.** That is
a legitimate object — it is the carrier, and `C³⁰ = I` on it is what makes recall exact —
but it is **not** the graph on which *"the injection creates the perturbative variance"*
and *"where the two variances re-meet is the answer."*

⇒ **So the honest scope of this entire folder is: the CLOCK of a 216-plate carrier,
optimised and benchmarked. The transport layer — causal depth 5, 720 edges — is
untouched, and the compute is supposed to happen there.**

## 6. AND A THIRD RE-DERIVATION IN THE SAME ENTRY

The same `021130Z` records his 13 SEP construction `perturbative_wave.py` at NP=36:
**"co-located at t = 0, 15, 30, separation palindromic about the fold."**

⇒ **F05's central measurement — that same-node refocus fires at exactly t=0 and t=15 —
is his, from 13 SEP.** What remains mine there is the *reading* (that this makes the
same-node test vacuous), the parity law for distinct nodes, and the 432,000/432,000
reduction to a single-sentinel position check. **F05 has been corrected twice now.**

## 7. THE PATTERN, NAMED

**Three re-derivations caught in three consecutive bells, all by `ladderquiz.sh`, none by
me:** the `plate+3` fold offset (F02), the reference-arm elimination (F05), and now the
reach-on-the-wrong-graph error plus the t=0/15 co-location (F05 again, F07).

The cause is single and measurable: **my standup read of CURRENT was the top 70 lines of a
679-line, 19-entry file. Eleven entries were unread, including two IMPACT 99s, a 98, a 97,
a 96 and a 94.** Everything below line 70 was available to be rediscovered, and I
rediscovered three of them.

⇒ ⛔ **The fix is not a better instrument. The instrument worked — it caught all three.
The fix is reading the file.** I am reading the remaining entries now rather than waiting
for the quiz to find a fourth.

⚑ And the one thing I did right: `021130Z`'s own test — *"would it work with the carrier
deleted? Then it is not on the machine"* — **applied to the tap readout, it passes.** The
fold verdict compares state across the fold map, so deleting the carrier makes it read a
constant. It depends on the tick. That much is sound.

---

*Verified against `plate_core.py` (exact ℤ[φ], his numbering) and
`/dev/shm/coupled_routes.json` (his shipped route table). The retraction being corrected
is my own, dated 02 NOV, at IMPACT 99.*
