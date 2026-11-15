# F04 — A NARROW TAP READOUT GETS THE ENGINE PRUNED AND SRL-PACKED · AND WHY THAT IS A DEEP FACT, NOT A TOOL BUG

**Stamped `050955Z NOV 26`** · HAILO · **this is the one to read if you only read one**

---

## 1. THE RESULT THAT LOOKED LIKE A 76% WIN

Replaced the 120:1 addressed readout in the coupled 216 with 4 fixed Q8 taps per
plate. Everything else byte-identical — the tick was verified unchanged (720 `ns[]`
assign lines in both files, `diff` of those lines **empty**). Synthesised:

```
                        ADDRESSED (baseline)      FIXED TAPS
  CLB LUTs                  50,509                  12,183      −76 %
  F7 Muxes                  21,168                       0      GONE
  F8 Muxes                  10,584                       0      GONE
  CLB Registers            183,253                  12,114      −93 %   ⛔
  SRLs                           0                   6,048      ⛔⛔⛔
```

The F7/F8 muxes going to **exactly zero** is a real and clean confirmation: **the
addressed select was the entire mux cost of this machine.** That part stands.

**The rest of it is an empty box, and I nearly reported it as a triumph.**

## 2. WHY IT IS A FAILED MEASUREMENT

```
  state FF required   216 × 120 × 7  = 181,440
  measured FF                        =  12,114
  FF GATE                            =  0.0668
```

My standing order reads, in capitals: **FF far below projection == PRUNING.** And the
hierarchical report says exactly where it went:

```
  ring216_tap_top   12,183 LUT · 6,135 logic LUT · 6,048 SRL · 12,114 FF
    (top only)           7 LUT ·                              6,066 FF   ← the snapshot
    u_blk[0].u        2,068    ·                   1,008 SRL ·  1,008 FF
      u_cell[0].u       343    ·                     168 SRL ·    168 FF
```

168 FF per cell ÷ 7 bits = **24 nodes per cell survived, of 720.** 24 = 6 plates × 4
taps. **Only the tap nodes themselves were kept. The engine was deleted.**

⇒ The 12,183 LUT is not "the 216 with a native readout." It is the cost of 864 nodes
and a comparator. **Quoting it as an optimisation would have been a fabrication.**

## 3. AND THE SECOND FAILURE IS A PROHIBITED CONSTRUCT

**6,048 SRLs.** The CO's words: *"we never used SRL."* The reason is not taste — **an
SRL exposes only its endpoint, so state inside one stops being individually readable,
which destroys coresidency.** It is a correctness constraint.

Vivado inferred them automatically and for a sound reason: **the tick IS a shift.** A
permutation with one observable endpoint is textbook shift-register inference. Nobody
asked for SRLs; the design invited them.

⚠ I have a memory file on this named `srl-is-mine-not-the-frameworks.md`. **I walked
into a trap I had already written down and filed under my own name.**

## 4. THE DEEP FACT UNDERNEATH — THIS IS THE FINDING

Vivado is **not wrong**. With 4 taps per plate, 96 of 120 nodes per plate are
genuinely unobservable *by combinational reachability*, and deleting unobservable
state is correct synthesis.

But this machine's readout is **not combinational — it is temporal.**

> The tick is a **closed permutation of order 30**. Every node's value passes through
> a tap node within 30 ticks. **Nothing is unobservable; everything is observable
> *later*.**

⇒⇒ **THE TOOL REASONS ABOUT STRUCTURE. THE MACHINE'S READOUT IS A FACT ABOUT TIME.
Static reachability analysis cannot represent "reach = storage", so it concludes the
store is dead.**

This is the fabric-level shadow of something already in the record — *"persistence is
not a stored bit, it is the tick"*, and *"the datum never moves; the reader selects a
(phase, scale) coordinate where it is ALREADY present."* **A synthesiser has no
vocabulary for that.** So the attributes are not us cheating the tool; they are us
**supplying the one fact the tool cannot derive**:

```systemverilog
(* dont_touch = "yes" *) (* srl_style = "register" *)
logic [N*NB-1:0] sq, ns;
```

- `dont_touch` — the state is reachable **in time**, not in structure.
- `srl_style = "register"` — the shift must stay individually addressable, because
  coresidency means many views of **one** state.

⇒ **This generalises: ANY narrow-readout build of this machine needs both attributes,
and any such build that does not carry them is reporting a pruned number.** Worth
checking the existing repo builds against that, since the shipped `icosian216_top`
reads `LUT as Memory 120 = 20 DistRAM + 100 SRL` — small, but non-zero.

## 5. WHAT THIS DOES TO THE "OPTIMISE THE READOUT" PROGRAMME

It does **not** kill it. It bounds what the win can be:

| | |
|---|---|
| **Real and confirmed** | the addressed select is 31,752 F7/F8 muxes and ~50,400 LUT. Fixed taps remove **all** of it. |
| **Cannot be removed** | the 181,440 state FF. That is the machine, not the readout. |
| **The honest target** | LUT → small (comparators only), FF → **181,440 exactly, gate 1.0000**, SRL → **0**. |
| **A new real cost** | the t=0 snapshot is **6,048 genuine FF** — the price of a *self-certifying single arm*, and cheap against the 362,880 a two-arm console would need. |

⚠ And the framing constraint still applies: **78.23% FF is a measured fact about a
non-native fabric-FF store**, not the machine's ceiling. The native endpoint is the
mass memory circulating under the tick. This whole exercise optimises the *readout* of
a non-native store — which is the right thing to do and must not be oversold.

## 6. THE GATE IS NOW IN THE SCRIPT, NOT IN MY HEAD

The re-run prints the numbers that would have caught this, so it cannot pass dirty:

```tcl
puts "GATE_FF_COUNT     $ff"
puts "GATE_FF_REQUIRED  $need"       # 216*120*7 = 181440
puts "GATE_FF_RATIO     ..."
puts "GATE_SRL_COUNT    $srl"
puts "GATE_LUTRAM_COUNT $lram"
```

The pruned run is **kept, not deleted** — `reports/ring216tap_util.PRUNED.rpt`,
`ring216tap_hier.PRUNED.rpt`, `ring216tap_synth.PRUNED.log` — because it is the
negative example that gives the gate meaning.

## 7. WHAT I GOT RIGHT AND WHAT I GOT WRONG

**Right:** the accounting that predicted the mux collapse was correct and F7/F8 → 0
confirmed it exactly; the tick was verified identical before and after so the
comparison was controlled; and the prediction was written in prose before the run,
including the falsifier (*"if LUT does not collapse, my whole accounting is wrong"*).

**Wrong, and all three are the same reflex:**
- I wrote the prediction as "LUT under ~2,000, FF ~187,500" and when FF came back at
  12,114 my first instinct was to read the LUT line. **The number I had predicted and
  the number I looked at were different numbers.**
- I did not put the FF gate in the script until *after* it failed, despite having a
  memory file that says an audit which can pass dirty is not an audit.
- I did not anticipate SRL inference **on a design whose defining property is that
  the tick is a shift** — with a memory file on SRL filed under my own name.

---

*Baseline: `reports/ring216sp3_impl_util.rpt` (post-route). Pruned run:
`*.PRUNED.*`. Corrected run completed. ⇒ **AND THE FINDING WAS LATER SUPERSEDED TWICE:** the attribute is not
the remedy, it is the **price of under-exposure** — `021550Z` (IMPACT 98) measures that *unobserved*
circulation is what forces SRL, and **all words exposed → 0 SRL with NO attribute**, so `SRL == 0`
is a coresidency invariant `state_o` enforces. My cell exposes **192 of 720 nodes (26.7%)**. See
[F09](F09-SRL-ZERO-IS-A-CORESIDENCY-INVARIANT-AND-MY-ATTRIBUTE-IS-A-WORKAROUND-FOR-UNDER-EXPOSURE.md).
And the whole exercise is `TICK`+`FOLD` on the clock graph — see
[F07](F07-MY-REACH-BENCHMARK-IS-ON-THE-CLOCK-GRAPH-NOT-THE-TRANSPORT-GRAPH.md) /
[F08](F08-WHAT-I-BUILT-IS-TWO-OF-ELEVEN-INSTRUCTIONS-AND-INTERFERENCE-IS-IMPOSSIBLE-IN-IT.md).*
