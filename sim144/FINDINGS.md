# sim144 — findings, 012100Z NOV 26

## 1. THE 144-PLATE BUILD WAS NEVER SIMULATED, AND scaled_perm IS NOT A MACHINE

`doubling_144plate_*.rpt` all carry `Design State: Routed`. There is no `scaled_perm_tb.sv`
and no xsim/vcd artifact. And `scaled_perm.sv`'s own header says it is **"for resource
measurement"** with a wrapper that is **"functionally arbitrary — this exists to measure
place+route."** Its probe is an XOR tree over all 120 nodes per plate, an anti-trim device.

⇒ Nobody forgot to simulate it. It is a floorplan generator. **Never cite the 144-plate
numbers as a functional result.**

## 2. ⚑ THE CELL IS NOW FUNCTIONALLY VERIFIED — first time

`tb_cell6_coupled.sv` against `scaled_perm_coupled(NP=6)`, oracle parsed out of the RTL
itself so netlist and reference cannot drift:

    A  one tick, all 720 nodes vs the netlist's own routes   0 mismatches
    B  t=15 state vs reference                               0 mismatches
       fold at 15: involution=1 free=1                       the antipode signature
    C  t=30 recall to the t=0 state                          0 mismatches
    D  12 of 120 routes cross per plate; 12 leave plate 0    seam live  [CONTROL]

D is the control: without it, A-C would pass identically on six isolated plates.

## 3. ⛔⛔ ORDER = 30 * NP/gcd(6,NP). THE EXISTING COUPLED BUILDS ARE NOT ORDER-30.

Measured off the shipped `scaled_perm_coupled` permutation, all NP:

    NP      1-3    4     5     6     8    12    36    72   144   216
    order    30    60   150    30   120    60   180   360   720  1080
    fold@15  yes    no    no   yes    no    no    no    no    no    no

⇒ **Order is 30 only when NP | 6**, reproducing the divisor-of-6 law from the netlist.
⇒ **MECHANISM, now explicit: the seam advances the plate index by 6 per 30-tick cycle.**
   Solve `6k = 0 (mod NP)` and every row follows. The "6" in the divisor-of-6 law is the
   plate-advance per cycle, created by the 12 seam-crossing nodes — not the cell size.
⇒ ⛔ **`scaled_perm_coupled` at NP=72 has order 360 and NP=144 has order 720.** Both are
   valid reversible permutations; **neither is the order-30 machine with a fold at 15 that
   the architecture describes.** This is independent of anything built here.
⇒ A flat NP=216 is not a legal setting. 216 must be NESTED 6-cells.

## 4. THE SEAM IS DERIVED, AND I GOT ITS SIZE WRONG TWICE

Derivation (`seam_demands_architecture.py`): a plate and its inverse arm can share a bus
only on nodes whose value is sigma-fixed. That set is **24 = 2T, the 24-cell**, splitting
by radial page into **8 integer (Q8, page 0)** and **16 half-integer (page 1)**.
⚑ Q8 in the generator's numbering: **0, 45, 58, 59, 60, 61, 74, 119** — matches the
231030Z selfcert census exactly.
⛔ But the IMPLEMENTED seam is **12 service-fibre nodes** `{0,13,32,55,57,58,61,62,64,
87,106,119}`, crossing to **(p+1)**, not 8 Q8 nodes crossing to (p+3). Only 4 in common.
⇒ **My derivation describes a different object from the implemented seam.** Unresolved.
   Do not cite the Q8 derivation as the architecture's seam.

## 5. MY OWN ERRORS THIS SESSION, kept

· **Built the seam on the LOAD path**, 8 nodes, +3. The shipped architecture crosses in the
  TICK itself. `COUPLED_CONFIRMATION_AND_CORRECTION.md` exists because someone previously
  claimed coupling a netlist did not contain — **I made the same error one level up, and
  synthesised it before reading that file.** `icosian_216.sv` is superseded.
· **Seed truncation**: `p[NB-1:0]` with p to 215 made plates 128-215 byte-identical to
  0-87; Vivado merged them. Caught on the FF count: 102,831 against an expected 181,440.
· **sigma-fixed detector returned 120** because `V` stores golden coords as float64, so a
  `has(sqrt(5))` test finds nothing. A tool that cannot see the thing cannot report absence.
· **iverilog is unusable for this design** and says so dangerously: *"constant selects in
  always_* processes are not currently supported (all bits will be included)"* — it would
  have produced wrong results, not an error. Use verilator or xsim.

## 6. WHAT IS STILL OPEN

⛔ **The inter-cell seam.** `icosian216_cells.sv` is 36 INDEPENDENT 6-cells. The
plate-to-plate seam is in the architecture; **the cell-to-cell seam is not derived and I
did not invent one.** A 6x6x6 hierarchy needs levels 2 and 3 joined, and what joins them
is the open question. The CO's prediction is that a new seam emerges at 216 and is the
next scalar; the carrier offers exactly two exact radial pages (8 at page 0, 16 at page 1)
and 96 golden nodes on no rational page, so an 8 -> 16 -> ? progression runs out of
sigma-fixed material at the third level.
