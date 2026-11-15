# F08 — WHAT I BUILT IS **TWO OF ELEVEN** INSTRUCTIONS, AND INTERFERENCE IS IMPOSSIBLE IN IT BY CONSTRUCTION

**Stamped `051405Z NOV 26`** · HAILO · **read this with [F07](F07-MY-REACH-BENCHMARK-IS-ON-THE-CLOCK-GRAPH-NOT-THE-TRANSPORT-GRAPH.md); together they are the honest scope of the whole folder**

---

## 1. HIS ISA, READ TONIGHT FOR THE FIRST TIME

`compiler/topo_isa.py` — found by searching the repo for transport-graph code after F07,
on the CO's standing order to check before building.

> **"The Lattice Machine ISA is a register machine: 32 registers, LOAD/STORE by address.
> That is the wrong shape for this carrier, and the symptom is that it came out
> architecture-independent — it never touches the topology at all."**
>
> **THE STATE:** `plate : 120 nodes × spinor (2 complex components)`
>
> ⇒⇒ **"a permutation is INJECTIVE, so two amplitudes never land on the same node.
> THEREFORE INTERFERENCE CANNOT OCCUR INSIDE A PLATE. Interference occurs where paths
> RECONVERGE — at a seam, and above all at radial fan-in, where twelve branches return to
> one hub. That is where the measured 12× coherent gain lives."**

```
  INJECT   port amp_re amp_im     place amplitude at one injection port
  SPREAD   p1 p2 ...              coherent multi-injection over several ports
  TICK     n                      advance n ticks — global, no operands
  CROSS                           carry the boundary across a seam (linear)
  FANOUT                          hub -> twelve children (radial)
  FANIN                           twelve children -> hub, amplitudes SUM
  FOLD                            C^15 parity check; flags a mismatch
  REVERSE                         T-conjugation: run the tick backwards
  PARITY   a b c                  chirality readout on a spanning triad
  READ                            intensity over the 13-node readout surface
  HALT
```

## 2. ⛔⛔ I OBSERVED THE EXACT FACT THIS ISA IS BUILT ON AND FILED IT AS A NUISANCE

From the header of my own `bench_reach.py`, written tonight:

> *"the tick is a PERMUTATION, hence injective, so one injected perturbation remains
> exactly one perturbed node for ever. I measured that earlier (diff_nodes == 1 at every
> tick) and **nearly reported it as a defect**. The honest observable is not how MANY, it
> is WHERE."*

**That is the ISA's central premise, arrived at independently and then discarded.** I used
injectivity to justify changing my *metric*. He used it to conclude **that interference
needs FANIN**, and built four instructions around reconvergence. ⇒ **The same observation;
one of us drew the architecture out of it.**

## 3. WHAT MY BUILD IMPLEMENTS, MEASURED AGAINST THE ELEVEN

| instruction | in my build? | why |
|---|---|---|
| **TICK** | ✅ | the whole carrier, 216 plates, 0 LUT, LL 5, 298.3 MHz routed |
| **FOLD** | ✅ | the tap verdict — `C¹⁵` check, 1,728 witnesses, 32-bit status |
| **READ** | ◑ | an *intensity over 13 nodes* is specified; mine is 8 fixed taps + a comparator. Related, not the same |
| **REVERSE** | ◑ | `C⁻¹ = C²⁹` proven, so it is *available* — never built |
| INJECT (with amplitude) | ⛔ | my nodes hold **7-bit labels**. There is no `amp_re`/`amp_im` |
| SPREAD · CROSS · FANOUT · FANIN · PARITY · HALT | ⛔ | absent |

Counted in RTL, with a positive control:

```
  'fanin' / 'FANIN' / 'fanout' / 'spinor' / 'amp_re'  :  0 non-build .sv files each
  positive control 'always_ff'                        :  177 non-build .sv files
  the same names in compiler/*.py                     :  FANIN 5 · FANOUT 6 · spinor 5
```

⇒⇒ **THE TRANSPORT LAYER AND THE AMPLITUDE MODEL EXIST — IN PYTHON, IN `compiler/`, AND
NOWHERE IN RTL.** `coherence.py:722` records *"radial twelve branches recombine to 12×
classical whenever the spinor…"* and `test_coherence.py:386` tests it. **None of it has
ever been synthesised.**

## 4. ⇒⇒ THEREFORE: INTERFERENCE IS IMPOSSIBLE IN EVERYTHING I BUILT TONIGHT

Not "not yet measured" — **impossible, by construction, for two independent reasons:**

1. **No amplitude.** A node holds a 7-bit label. There is no phase to interfere.
2. **No reconvergence.** The tick is injective and my RTL has no FANIN; two values can
   never arrive at one node. The 12-regular adjacency graph — where reconvergence happens,
   causal depth 5, **0 of 120 edges shared with the tick** (F07) — is absent from my RTL.

⇒ **So the honest scope of this folder is: `TICK` and `FOLD`, on a label-only carrier,
with the readout optimised from 50,509 to 13,161 LUT. Two instructions of eleven, on the
clock graph, with no amplitude.** Every measurement in it stands and carries its controls.
**None of it is the compute**, and the order's phrase *"the tops are coresident"* refers to
views of a state that has a spinor — which mine does not.

## 5. WHAT THIS MAKES THE NEXT REAL QUESTION

⛔ **Not** "place and route the tap readout faster." That optimises `READ` for `FOLD` on the
clock, and the control/treatment timing pair now running is worth finishing only because
the routed number is owed, not because it advances the machine.

⇒ **The next real question is whether FANIN can exist in fabric at all**, because it is the
one instruction that makes interference possible, and it is where his measured 12× lives:

- `FANIN` sums **twelve** amplitudes into one hub. Summing is **arithmetic** — and the
  record warns *"my 120-node tap XOR is a design they rejected by name as 'arithmetic +
  linear algebra, neither of which IAM does natively' at 42,430 LUT."* ⇒ **A naive FANIN
  may be exactly the rejected shape.** That tension is the question, and it is answerable:
  `coherence.py` and `test_coherence.py` already specify the behaviour, so a FANIN cost
  can be priced OOC against the 12-regular hub structure.
- ⚠ And it must be priced **per hub**, not per plate: the BFS profile from CENTER is
  `1·12·32·42·32·1`, so the fan-in degree is uniform at 12 but the *number* of hubs at each
  radial shell is not.

⇒ **That is a measurement I can make without a board and without guessing, and it is on
the graph where the compute actually lives.** It is the first thing I would do next.

---

*Sources, all his: `compiler/topo_isa.py`, `compiler/coherence.py:722`,
`compiler/test_coherence.py:386`. RTL counts taken with a positive control.
⛔ I have not run any of the `compiler/` tests and make no claim about the 12× — it is
recorded as his measurement, not confirmed as mine.*
