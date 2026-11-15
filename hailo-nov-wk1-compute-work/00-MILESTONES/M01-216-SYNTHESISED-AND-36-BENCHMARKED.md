# M01 — THE COUPLED 216 SYNTHESISED · THE 36 BENCHMARKED IN SIM

**Stamped `050910Z NOV 26`** (from `date -u`, not from feel) · HAILO · for the CO
> ⚑ **SUPERSEDED — this is a DATED snapshot from `050910Z`.** Its measurements stand; its
> state table shows jobs 🔄 running that have since finished or been abandoned. **Final state:
> [M04](M04-BOTH-SIZES-OPTIMISED-36-AND-216.md) and [README](../README.md).** ⛔ And read
> [F07](../04-FINDINGS/F07-MY-REACH-BENCHMARK-IS-ON-THE-CLOCK-GRAPH-NOT-THE-TRANSPORT-GRAPH.md)
> + [F08](../04-FINDINGS/F08-WHAT-I-BUILT-IS-TWO-OF-ELEVEN-INSTRUCTIONS-AND-INTERFERENCE-IS-IMPOSSIBLE-IN-IT.md)
> before any number here — the word "reach" in this document is on the CLOCK graph.

Overnight tasking `050904Z`, expires `052104Z`.

---

## THE FRAME THIS WORK IS HELD TO

The CO's order carries its own constraint and it is not decoration:

> *"Keep in the prime framework fundamentals, remember this is NOT a von neumann
> machine and linear compute is not for us, we are topographical and holonomic and
> our tops are coresident."*

Operationally that rules things **out**, which is why it matters:

| ruled out | because |
|---|---|
| ticks/sec, ops/sec, "throughput" | measures iverilog on this desktop, not the machine |
| "give me node number N" readout | the machine never poses that question. **Addressing is free — 93 scale widths of it.** I priced a von Neumann readout at +18,124 LUT and was corrected twice |
| LUT-for-speed tradeoffs | the tick is **wires**, 0 LUT at every level. Everything that costs is the **readout** |
| FF occupancy as a headline | a fabric-FF store **is not the native endpoint** (CO, 16 SEP); the native one is mass memory circulating under the tick |

What is left to measure is **reach, recall, coincidence, and the lag as operand** —
properties of a topology, not of a pipeline.

---

## 1. THE COUPLED 216 IS SYNTHESISED  ✅

`ring216_sp3_top` · `xck26-sfvc784-2LV-c` · OOC · `synth_design rc=0` · 4:10 elapsed · peak **3,904 MB**

```
  CLB LUTs        50,520  of 117,120   43.14 %
  CLB Registers  183,253  of 234,240   78.23 %
  F7 / F8 Muxes   21,168 / 10,584
  CARRY8 · BRAM · DSP      0 · 0 · 0
  hierarchy  ring216_sp3_top → 6 × ring36_sp3 → 6 × cell6_sp3   = 6×6×6 = 216 plates
  per-block LUT  [8416, 8418, 8420, 8432, 8416, 8418]   sum = 50,520
```

### THE RESULT THAT MATTERS: THE THIRD SEAM LEVEL COSTS 0 LUT AND 7 FF

The per-block rows **sum to exactly the top total**. Coupling six 36-plate blocks
into one 216 costs nothing in fabric; the 7 FF is a single 7-bit readout register.

"A seam costs zero LUT/FF" had been measured at **one** level (`cell36` vs
`cell36s3`, digit-identical through `opt_design`). **It now holds at the top of a
three-level tower.** The tick is wires all the way up — which is group closure
showing up as a fabric fact, not an optimisation anyone performed.

A second, independent route to the same conclusion: `ring36_sp3` inside the 216
reads **8,416 LUT / 30,541 FF**, the same as standalone `ring36_sp` post-route —
and the two are **different modules** (`cell6_sp3` carries an extra 504-bit seam-port
pair `cell6_sp` lacks; `ring36_sp3` an extra 3,024-bit pair). Same cost with a whole
extra seam level wired through ⇒ **the third seam's ports are also 0 LUT / 0 FF.**

### FF GATE 1.0100 — NOTHING WAS PRUNED

State requires 216×120×7 = **181,440**. Measured **183,253**. Surplus **1,813** =
the staged readout registers. Above 1.0, so all **25,920 nodes are present**. This is
the first time the standing "FF far below projection == PRUNING" check has been
observed *passing*, which is worth as much as knowing its failure shape.

### WHAT THIS RUN DOES NOT SAY

- **fmax is NOT MEASURED.** The synth tcl contains **zero** `create_clock` /
  `report_timing` commands (counted: 0). The question it answered was elaboration.
- **The −2,121 LUT reading against the shipped `icosian216_top`** (52,641 LUT /
  186,499 FF, **36 independent copies**) is **post-synth-OOC against
  post-route-with-bitstream**. Two different stages. **Not banked.** Place-and-route
  is running now specifically to make that comparison legitimate.

### AND THE WALL WAS NEVER THE PLATE COUNT

```
  flat NODE coords   8.0 GB   died in elaboration
  flat ORBIT coords  8.2 GB   died in elaboration
  HIERARCHICAL       3.9 GB   SYNTHESISED
```

My own memory carried *"a fresh 216 exceeds 8 GB synth RAM"* as a fact about the
**plate count**. It was always a fact about **one flat module**. Corrected on disk.

---

## 2. THE 36 IS BENCHMARKED ON REAL RTL  ✅

`ring36_sp_top` + `cell6_sp` in iverilog 12.0, full state dumped **every tick t=0..30**.

```
GATE 0   new bench vs previously-verified dump    17,280/17,280   PASS
         gate's own control (verified t=1 vs new t=2)      0/4,320  FIRED

B5 bijection   value multiset identical to t=0, all 31 ticks      TRUE
B1 period      full state == t=0 at tick                          30   (and only 30)
B4 lag         lags 0..29 → distinct full states                  30/30
B2 reach       COUPLED    6/6 cells · 12/36 plates
               DECOUPLED  1/6 cells ·  6/36 plates
B3 control     coupled 12 plates → decoupled 6 plates             FIRED
```

**Why GATE 0 exists and runs first.** iverilog warns `constant selects in always_*
processes are not currently supported (all bits will be included)` on these cells,
and my own record says this class of warning can **simulate wrong while returning
rc=0**. So the new bench is diffed against the **previously verified** dump
(720/720 against the Python model) before any new number is believed — and the gate
carries its own negative control, comparing a *shifted* tick, which read 0/4,320.
A gate that cannot fail is not a gate.

### WHAT THE NUMBERS MEAN, STATED CAREFULLY

- **Period 30, bit-exact, and only at 30.** C³⁰ = I on the real netlist.
  ⇒ **Persistence is not a stored bit, it is the tick.** The datum is recovered by
  *waiting*, and **no cell is consumed keeping it alive.**
- **All 30 lags are distinct full states.** The operand *is* the lag, so two
  coinciding lags would be two names for one operand. None coincide.
- **"Differing nodes per tick: [1]" is the permutation being injective**, not a weak
  result. One perturbation stays exactly one perturbed node forever. The observable is
  **where** it goes, never how many. (Recorded because I nearly filed this as a defect.)
- **The negative control fired.** A seam-decoupled build — identical RTL with the
  outer seam self-looped — cut reach from 12 plates to 6. Without that, the coupled
  number would be a ritual.

### ⚠ AN HONEST DEFECT IN THAT REACH NUMBER, FOUND AND BEING FIXED

I injected at cell 0 / plate 0 / **slot 0** — and slot 0 is **in SEAM1**. So I
picked, by accident, a node that routes across plates, and "12 of 36" is **one
favourable orbit, not the engine's reach.** That is my standing error exactly: *my
search's edge is not the thing's edge.* A sweep across all four structural classes
(SEAM1 / SEAM2 / SEAM3_IDLE / PLAIN) is running; the result belongs in M02 as a
**distribution**, and the honest claim is that reach is a property of **which node
carries the datum**, not a single engine number.

---

## 3. AN INSTRUMENT FAILURE WORTH RECORDING

The 216's existing verification bench was found in **`/dev/shm/c6/`** — i.e. **in
RAM, dying at the next reboot.** My own record already says `/tmp` "ate a verifier"
once and that a script must sit beside the ledger it proves. Rescued to
`plate1/sim/` (6 benches + 2 verified state dumps). Scratch may live in RAM;
**instruments may not.**

---

## 4. STATE OF PLAY / NEXT

| item | state |
|---|---|
| coupled 216 synthesis | ✅ done |
| 216 place-and-route → **fmax** | 🔄 running, Phase 5 rip-up & reroute |
| 36 sim benchmark + negative control | ✅ done |
| 216 sim benchmark + negative control | 🔄 4 of 4 sims running (~65 s each) |
| reach **profile** (slot sweep), 36 | 🔄 running |
| reach profile, 216 | ⏳ queued |
| readout / coresidency optimisation | ⏳ the real "optimise" target — the tick is free, the readout is not |
| fabric deploy package | ⏳ artifacts only — **the board is off the bus** |

⛔ **"Ready to deploy and test on fabric" means producing the artifacts and the test
plan.** The board being off the bus blocks the only evidence that counts, and my own
record warns: *do not let "it routes and timing is met" stand in for "it works."*

---

*Artifacts: `~/icosian-lattice-computer/plate1/` · reports in `reports/` · benches and
ledgers in `sim/` · this folder mirrored off the Desktop copy.*
