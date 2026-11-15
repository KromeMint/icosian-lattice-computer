# M03 — THE READOUT OPTIMISED: 74% OF THE FABRIC REMOVED, ENGINE INTACT, NO SRL

**Stamped `051005Z NOV 26`** · HAILO · follows [M02](M02-THE-COUPLED-216-IS-PLACED-ROUTED-AND-MEETS-TIMING.md)
> ⚑ **SUPERSEDED — dated `051005Z`.** Its ladder of four attempts is the knowledge and it stands.
> ⛔ But its headline ("74% LUT removed") has since acquired a **depth cost, a fix, and a further
> adder removal**: final is **1,823 LUT · LL 4 · 335.0 MHz** at 36 plates. The "fmax on D — in
> flight" line resolved: **that route was abandoned at 3 h 25 m.**
> **Final state: [M04](M04-BOTH-SIZES-OPTIMISED-36-AND-216.md).**


---

## 1. THE RESULT

`ring216_tap8_top` vs `ring216_sp3_top`, same part `xck26-sfvc784-2LV-c`, OOC synthesis,
**identical tick** (720 `ns[]` assign lines in both cells, `diff` of those lines empty —
so the only variable is the readout):

```
                          ADDRESSED          8 FIXED TAPS
  CLB LUTs                   50,509              13,161    (11.24%)   −74 %
  CLB Registers             183,253             193,554    (82.63%)   +10,301
  F7 Muxes                   21,168                   0               GONE
  F8 Muxes                   10,584                   0               GONE
  SRLs                            0                   0               prohibition held
  LUTRAM                          0                   0
  CARRY8                          0                   2

  GATE_FF_COUNT             —                   193,554
  GATE_FF_REQUIRED          —                   181,440   (216 × 120 × 7)
  GATE_FF_RATIO             —                    1.0668   ⇒ nothing pruned
  GATE_SELFTEST             —                    OK       ⇒ instrument returned nonzero
```

FF arithmetic is exact: **181,440 state + 12,096 snapshot = 193,536**, measured
**193,554**, the +18 being the tick counter, flags and the population count.

⇒ **The addressed readout was 74% of this machine's fabric, and removing it costs
nothing the machine needs.** The F7/F8 muxes going to **exactly zero** is the clean
confirmation: those 31,752 primitives *were* the address decode.

⇒ **The FF increase is the honest price of the optimisation**: 12,096 flip-flops for a
t=0 snapshot, which is what lets **one arm self-certify**. A two-arm console would need
2 × 181,440 = **362,880 FF against the part's 234,240** — impossible. 12,096 buys the
same verdict for 6.7% of the state.

## 2. THE LADDER OF FOUR ATTEMPTS — KEEP THIS, IT IS THE ACTUAL KNOWLEDGE

Three of these four look plausible and three are wrong. The differences are one line each.

| | design | LUT | FF | FF gate | SRL | verdict |
|---|---|---|---|---|---|---|
| **A** | addressed readout (baseline, post-ROUTE) | 50,509 | 183,253 | 1.0100 | 0 | works; 298.3 MHz, timing met |
| **B** | 4 Q8 taps, **no attributes** | 12,183 | 12,114 | **0.0668** | **6,048** | ⛔ engine PRUNED to 24 of 720 nodes/cell, and SRL-packed |
| **C** | 4 Q8 taps, attributes on `sq, ns` **jointly** | **151,607** (129% of part) | 187,513 | 1.0335 | 0 | ⛔ does not fit — the tick stopped being free |
| **D** | 8 taps, attribute on **`sq` alone** | **13,161** | 193,554 | **1.0668** | 0 | ✅ |

### Why B fails — and it is not a tool bug

With 4 taps per plate, 96 of 120 nodes per plate are **combinationally** unobservable,
so Vivado deletes them. That is **correct synthesis.** But this machine's readout is
**temporal**: the tick is a closed permutation of order 30, so every node passes a tap
within 30 ticks. **The tool reasons about structure; the readout is a fact about time.**
Static reachability cannot represent "reach = storage", so it concludes the store is dead.

And the SRLs follow for the same reason: **the tick IS a shift**, and a shift with one
observable endpoint is textbook SRL inference. ⛔ `(* srl_style = "register" *)` is a
**correctness** constraint, not a preference — an SRL exposes only its endpoint, so state
inside one stops being individually readable, which destroys coresidency.

### Why C fails — one comma

`(* dont_touch *) logic [N*NB-1:0] sq, ns;` marks **both** signals, and `ns` is the
**combinational next state**. `dont_touch` on `ns` forbids Vivado collapsing the
permutation into routing, so every one of 5,040 `ns` bits per cell became a real
LUT1 pass-through: 36 × ~5,040 ≈ 181,000 LUT.

⇒⇒ **THE TICK IS ONLY FREE IF THE TOOL IS ALLOWED TO ERASE IT.** The attribute must
pin the *state*, never the *transition*.

### Why D also needed a different tap set

The Q8 cross-links `{0, 58, 61, 119}` sit in carrier loops **[0,3,3,0]**; SEAM3 — the
block seam — lives in loops **[1,2]**; and **the tick preserves loops.** So a Q8 tap can
never meet a SEAM3 node:

```
  Q8   {0,58,61,119}                fold offsets {(blk 0, cell 3, plate 3)}   block observed FALSE
  Re=0 {45,74,47,72,49,70,52,67}    fold offsets {(0,3,3),(3,0,0)}            all 3 levels TRUE
```

⇒ **The Q8 set is blind to level 3** — correct for his 108+108 dual ring, wrong for a
6×6×6 nest. The correct set is **four antipodal pairs, one per carrier loop**, all inside
the contiguous Re=0 shell (nodes 45–74). Verified: covers all 4 loops, **closed under
C¹⁵**, C³⁰-identity on every tap, observes all three seam levels — with the Q8-alone
negative control failing the level-3 test.

## 3. COVERAGE WENT UP, NOT DOWN

```
  shipped icosian216_rd : SELFCHK(c==0)  ⇒  1 cell of 36 witnessed
  ring216_tap8_top      : 1,728 witnesses ⇒  all 216 plates, 8 taps each
```

So the 74% fabric saving is **not** bought with less observability. It is bought by
dropping a question the machine never asks — *"give me node number N"* — and asking
instead the one it answers natively: *did the fold land where the geometry says.*

## 4. WHAT REMAINS OPEN

- **fmax on D.** Place-and-route in flight. A's figure is 298.3 MHz at LL 5.
- **A matching bench for D's status layout.** The earlier 4-tap sim is **set aside, not
  quoted**: its binary predated the comparator fix and the bench decoded `status[6:2]`
  while the RTL packed `t` at `[7:3]` — hence `nfold` reading 433 when only 432
  witnesses existed. **The layout was declared in two places and they drifted.**
- ⚠ **And the framing limit, which this whole exercise must not obscure:** 82.63% FF is
  a measured fact about a **fabric-FF store, which is not the native endpoint** (CO,
  16 SEP — the native one is the mass memory circulating under the tick). **This
  optimises the readout of a non-native store.** That is the right thing to do and it is
  not the same as optimising the machine.

---

*Reports: `reports/ring216tap8_util.rpt`, `ring216tap8_hier.rpt`. Negative examples kept,
not deleted: `ring216tap_util.PRUNED.rpt` (B), `ring216tap_4tapDONTTOUCHNS.rpt` (C).
Generators: `gen_tap8.py` (fold table computed from the route table, never typed),
`synth_ring216tap8.tcl` (gate with a self-test).*
