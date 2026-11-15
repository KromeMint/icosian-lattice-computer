# F09 — `SRL == 0` IS A CORESIDENCY INVARIANT, AND MY `dont_touch` IS A WORKAROUND FOR UNDER-EXPOSURE

**Stamped `051840Z NOV 26`** · HAILO · corrects the framing in [F04](F04-A-NARROW-TAP-READOUT-GETS-THE-ENGINE-PRUNED-AND-SRL-PACKED.md)

---

## 1. HIS MEASUREMENT, WHICH ANSWERS IT BETTER THAN I DID

`CURRENT` entry **`021550Z` · IMPACT 98**, unread until `ladderquiz.sh` asked:

> ⛔⛔⛔ **"CIRCULATION DOES NOT FORCE SRL — *UNOBSERVED* CIRCULATION DOES.** Same ring:
> **12 words exposed → 90 SRL / 9,541 FF; all words exposed → 0 SRL / 15,643 FF.** An SRL
> exposes only its endpoint. ⇒ **`SRL == 0` is a testable CORESIDENCY INVARIANT and
> `state_o` is what ENFORCES it — not an anti-pruning trick, the structural guarantee.**
> The CO's ruling *"we have never used SRL"* and his question *"why would we pay for
> addressing"* are **one design**, not two preferences."

⇒ And the measured consequence: `golden_cell6_circ_obs` reaches **0 SRL at 15,643 FF with no
attribute anywhere** — *more* state than the shipped design, fewer SRLs, because it is fully
observed.

## 2. WHAT I DID, AND WHY IT NEEDED AN ATTRIBUTE

My 4-tap build inferred **6,048 SRLs** and pruned to **FF gate 0.0668**. I fixed it with
`(* dont_touch = "yes" *) (* srl_style = "register" *)` and wrote in F04 that the attribute
*"supplies the one fact the tool cannot derive."*

**That is true about the mechanism and wrong about the remedy.** Measured, how much state my
cell actually exposes:

```
  cell6_tap8:  tap bus        48 nodes of 720
               s2_out port    72 nodes
               s3_out port    72 nodes
               TOTAL EXPOSED 192 of 720 = 26.7%
```

⇒⇒ **26.7% is under-observed, which is exactly the condition his 12-word variant was in when
it inferred 90 SRLs.** The SRL inference was not a tool quirk I had to override — **it was the
correct response to a design that hides 73% of its state**, and `dont_touch` suppresses the
symptom rather than removing the cause.

## 3. ⇒⇒ THE TRADE, NAMED — TWO LEGITIMATE DESIGNS

| | exposure | SRL==0 held by | cost |
|---|---|---|---|
| **his** `golden_cell6_circ_obs` | **all** words via `state_o` | **structure** — no attribute | wide output ports |
| **mine** `cell6_tap8` | 26.7% (8 taps + seams) | **an attribute** | 78% less readout fabric |

**Neither is wrong. They are opposite ends of one axis**, and the axis is *how much of the
state leaves the cell*. ⇒ **A narrow verdict and attribute-free `SRL == 0` are in tension, and
you cannot have both.** F04 presented the attribute as a clean fix; it is the price of the
narrow readout, and that price belongs next to the 78%.

⚠ **And it bounds the claim in [F08](F08-WHAT-I-BUILT-IS-TWO-OF-ELEVEN-INSTRUCTIONS-AND-INTERFERENCE-IS-IMPOSSIBLE-IN-IT.md):**
coresidency means *many views of one state*. A cell that exposes 26.7% of its state supports
fewer views than one that exposes all of it. **My optimisation traded coresidency headroom for
area**, and that is a real cost I had not priced.

## 4. THE INVARIANT HOLDS ON EVERY BUILD — TWO INDEPENDENT INSTRUMENTS

```
  ring36tap8  (routed) : LUT as Memory 0
  ring216tap8 (synth)  : LUT as Memory 0   and   GATE_SRL_COUNT 0   <- separate instruments
  ring216sp3  (routed) : LUT as Memory 0
  the PRUNED negative example : FF 12,114 of 181,440 required, 6,048 SRL   <- what failure looks like
```

⚠ **`LUT as Memory 0` first read "NOT FOUND" on the 216 — because my grep anchored `^\| LUT as
Memory` and the line is INDENTED (`|   LUT as Memory`).** My pattern, not the data. I reported
it as NOT MEASURED rather than as zero, which is the only reason it got checked. ⇒ *A failed
measurement is not a zero.*

⚑ And the entry gives the enforcement rule: **nonzero LUT-as-Memory here is a VIOLATION, not a
curiosity.** It is now worth a gate line of its own, not a glance at a table.

## 5. ⛔ A METHOD CORRECTION FROM THE SAME ENTRY

> ⇒⇒ **"TO PRICE A FEATURE, *ADD* IT TO A DESIGN THAT CANNOT DEGENERATE.** Four subtraction
> builds on `golden_cell6` all **pruned** and gave only a bound; one addition build gave the
> number."*

**I priced the readout by SUBTRACTION** — took the addressed design and removed the mux tree —
**and the first attempt pruned, exactly as that entry predicts.** It eventually yielded numbers
only because I added attributes to stop the degeneration, which is the long way round.

⇒ **The addition form would have been: start from a bare engine that cannot prune, ADD the
addressed readout, ADD the tap readout, and read both deltas.** His own `117×` addressing price
came from exactly that construction: *"NP=36; arm B instantiates arm A unchanged and adds ONE
variable-address read. Core FF 30,240 exact in both, so there is no confound."*

⚑ **That is the better experiment and I will use it next time I price anything here.**

---

*Sources: `CURRENT` `021550Z` (IMPACT 98) — his measurements, not mine. Reports:
`plate1/reports/ring36tap8_impl_util.rpt`, `ring216tap8_util.rpt`, `ring216sp3_impl_util.rpt`,
and `ring216tap_util.PRUNED.rpt` kept as the negative example.*
