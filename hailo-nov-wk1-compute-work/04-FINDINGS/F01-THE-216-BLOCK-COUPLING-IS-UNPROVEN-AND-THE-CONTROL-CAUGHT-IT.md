# F01 — THE 216's BLOCK-LEVEL COUPLING IS UNPROVEN, AND MY OWN NEGATIVE CONTROL IS WHAT CAUGHT IT

**Stamped `050915Z NOV 26`** · HAILO · severity: **this invalidates a claim I was about to bank**

---

## THE MEASUREMENT

Benchmarked the coupled 216 (`ring216_sp3_top`) on real RTL in iverilog, full state
dumped every tick t=0..30, against a **decoupled negative control** (`ring216_sp3_dec`
— identical RTL with the outermost seam self-looped, `s3_in(s3[b])` instead of
`s3[(b-1)%6]`).

```
B2 REACH — footprint of ONE injected node (cell 0 / plate 0 / slot 0)

  COUPLED      CELLS  6 of 36 · PLATES 12 of 216 (5.6%) · BLOCKS 1 of 6
  DECOUPLED    CELLS  6 of 36 · PLATES 12 of 216 (5.6%) · BLOCKS 1 of 6

B3 VERDICT   coupled 12 plates → decoupled 12 plates    ⛔ CONTROL DID NOT FIRE
```

## WHAT IT MEANS — AND WHAT IT DOES *NOT* MEAN

**It does not mean the 216 is broken.** It means **my test was empty.**

The injection slot was **0**, and slot 0 is in **SEAM1** — the seam that advances the
plate index *inside* a cell. Crossing a **block** boundary happens only on **SEAM3**:

```
SEAM1 (plate ring, internal to a cell) : [0, 13, 32, 55, 57, 58, 61, 62, 64, 87, 106, 119]
SEAM2 (cell boundary, level 2)         : [1, 11, 39, 40, 45, 59, 60, 74, 79, 80, 108, 118]
SEAM3 (block boundary, level 3)        : [2, 4, 10, 28, 34, 48, 71, 85, 91, 109, 115, 117]

slot 0 ∈ SEAM1 : True        slot 0 ∈ SEAM3 : False
```

That node's 30-orbit never passes through a SEAM3 slot, so **severing SEAM3 could not
possibly have changed its trajectory.** Coupled and decoupled agreeing is the
*correct* outcome of a test that exercises nothing.

⇒ **THE CLAIM "216 PLATES AS ONE MACHINE" IS STILL UNPROVEN AT THE BLOCK LEVEL BY
SIMULATION.** It is proven at the *RTL-vs-model* level (25,920/25,920 at t=0,1,15,30,
which is a different and weaker statement — it says my model and my netlist agree,
not that the blocks influence one another).

## WHY THIS IS THE GOOD CASE

My standing orders say: *run the negative control unasked; I am the only agent left,
there is no second court.* Had I omitted the decoupled build, I would have reported:

> "COUPLED: 12 plates, 6 cells reached — the 216 behaves as one machine."

…which is **unfalsifiable from that data** and would have gone into authoritative
memory. The control cost one extra RTL build and two sims. It converted a
confident-sounding number into a known gap.

This is the same shape as the audit that read "8" on a clean build: **a test that
cannot fail is not a test.** The difference is that this time the apparatus told me
before the CO did.

## THE COMPOUNDING ERROR UNDERNEATH IT

The injection point was not chosen — it was the **default**, index 0. And then I
measured the 36 with the same default and wrote *"12 of 36 plates, 33.3% of the
engine."* Slot 0 being a SEAM1 node makes that **one favourable orbit reported as the
engine's reach**. My standing error, verbatim: **my search's edge is not the thing's
edge.**

⇒ Reach is not a scalar property of an engine. It is a property of **which node
carries the datum**, and the honest deliverable is a **distribution across the four
structural classes** (SEAM1 / SEAM2 / SEAM3 / PLAIN).

## THE FIX, IN FLIGHT

1. `+injnode=<slot>` plusarg added to both benches and **positive-controlled**:
   `injnode=0` perturbs node 0, `injnode=57` perturbs node 57 — the plusarg demonstrably
   moves the injection, so a sweep is not measuring the same thing 16 times.
2. Also controlled: the injected **value** is checked to differ from what is already
   in the slot, or the injection would be a silent no-op.
3. 216 re-run injecting at **slot 2 (SEAM3)** and **slot 45 (SEAM2)**, coupled vs
   decoupled, so the block-crossing path is actually exercised.
4. Full reach distribution swept across all four classes on both engines.

## PREDICTION, RECORDED BEFORE THE RESULT

Injecting at a **SEAM3** slot, the coupled 216 should reach **more than one block**
and the decoupled build should stay at **exactly one** — that difference is the whole
content of "one machine." Injecting at a **PLAIN** slot (in none of the three seams),
a node whose entire 30-orbit avoids every seam should be **pinned to a single plate**
in both builds.

⚠ **If the coupled and decoupled builds agree even from a SEAM3 slot, then the
level-3 coupling does not do what I have claimed in four files, and the 216 is six
independent 36-plate machines** — the exact defect I identified in his shipped build
and set out to fix.

---

*Instruments: `plate1/gen_bench.py` · `bench_analyze.py` · `sweep_reach.py`.
Ledgers: `plate1/sim/BENCH36_RESULTS.txt`, `BENCH216_RESULTS.txt`, `REACH36_SWEEP.txt`.
⛔ The 216's pre-existing bench was found in `/dev/shm` — in RAM, dying at reboot —
and has been rescued to `plate1/sim/`. Scratch may live in RAM; instruments may not.*
