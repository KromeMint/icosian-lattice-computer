# M50 — ITEM 4. ONE CONSTANT, NOT TWO. AND A STRAW MAN I CAUGHT MYSELF BUILDING.

Work-order item 4: *"A/B amplitudes: elaboration literal or runtime? cost unmeasured either
way."*

## 1. ⛔⛔⛔ FIRST, A CLAIM OF MY OWN THAT IS WITHDRAWN

I measured the s-form beating the (A,B) form **"8 of 8 cases"** with ratios up to
**19,601,234×**, and gated it as a pass. **That comparison was against a straw man.**
```
max |(1-Aq) - (1-s')/2|  with s' = 2Aq-1  :  0.000e+00
```
**The constrained (A,B) form — quantise A, set `B = 1 − Aq` — is ALGEBRAICALLY IDENTICAL to the
s-form with `s' = 2Aq − 1`.** There is no two-way choice once `A+B=1` is enforced. My "(A,B)
form" quantised A and B **independently**, breaking a constraint no competent implementation
would break, and then I reported the gap as a property of the forms.
⚑ **THE TELL THAT CAUGHT IT WAS A REPEATED NUMBER**, not a suspicion: the error read
`8.491930e+01` at **both** e=0.01 and e=0.1, and `1.827986e-01` likewise. Different inputs, the
same answer to seven figures. *Exact or repeated numbers are mine, not the world's.*
⚑ And the honest re-run shows the s-form **losing** in one cell (`0.8992` at e=0.3, W=16) — which
a real 19-million-fold advantage cannot do. **A one-sided sweep is a warning, not a result.**

## 2. ⚑⚑⚑ WHAT ACTUALLY STANDS, AND IT IS THE BETTER ANSWER: THE CHOICE DOES NOT EXIST

```
A + B = 1        (max error 0.000e+00)
A - B = s        (1.110e-16)
A * B = e^2/4    (2.776e-17)
```
**A and B are the two roots of `x^2 - x + e^2/4 = 0` — not independent data, two readings of one
number.** And the decomposition is exact:
```
A C^k + B C^-k = (1/2)[ (C^k + C^-k) + s (C^k - C^-k) ]    max |diff| 1.570e-16, 1448 points
```
⇒⇒ **THE SUM ARM'S COEFFICIENT IS EXACTLY 1 — free. ALL of the eccentricity sits on ONE constant
`s` multiplying ONE arm.** The down arm already exists at zero cost (same module, conjugated
literals), so the sum and difference are an add and a subtract.
⚑ ZERO control: `e=0 → s=1` collapses the form to `C^k` with error **0.000e+00**, and `B = 0.0`
exactly.

## 3. ⛔ QUANTISING A AND B INDEPENDENTLY IS A **CORRECTNESS** BUG, NOT A TRADEOFF
Because `A+B=1` exactly, `δA + δB = (Aq + Bq) − 1`. So the position error **is** the constraint
violation — and it is a lattice-resolution floor that depends only on W, **not on e**. That is
precisely why e=0.01 and e=0.1 returned the identical `1.213132818e-05`: both land on the same
second-nearest lattice point to 1.
⇒ **Carrying one constant does not merely save bits; it makes the constraint unbreakable.**

## 4. THE COSTS, MEASURED
| | storage | shift-adds (NAF, W=12, 4 eccentricities) |
|---|---|---|
| two constants (A,B) | **48 bits** | **71** |
| one constant (s) | **24 bits** | **33** (**2.15×** fewer) |

⚑ Direct `s` is preferable to deriving `s' = 2Aq − 1` by about **2× systematically**, because the
latter **doubles** A's quantisation error. That is the real, modest mechanism — consistent with
the noisy 1.0–5.3 spread actually observed, and nothing like the headline I first wrote.

## 5. THE ANSWER TO ITEM 4 AS POSED
- **ELABORATION LITERAL:** `s` becomes a shift-add network of **NAF weight ~8 at W=12**, 0 DSP,
  0 FF — but **the eccentricity is baked in: one netlist per orbit.**
  ⚑ *"A constant is free only as a literal"* is true but not free-as-in-zero — **the price of a
  literal is its NAF weight**, and that is now measured rather than assumed.
- **RUNTIME:** `s = √(1−e²)` is **one value in one register**, and the pair form needs **one
  general multiply**. The `sqrt` is evaluated **once per orbit, not per tick**, so it is *not* the
  runtime transcendental the work order forbids — that prohibition is about a per-state solve.
- ⇒ **RECOMMENDATION: RUNTIME `s` IN A REGISTER.** One register, one multiply, and the engine
  stays general across eccentricity. The literal buys only the NAF network and costs generality,
  which is the entire point of a propagator.

## 6. ⛔ NOT MEASURED
**No LUT/FF for either option.** There is no RTL for the pair form, so both costs are HOST
arithmetic counts, not hardware numbers. No synthesis, no timing, **no silicon per standing
order.** Item 5 (`manip_stack` verdict arms read `r0..r3`, so at `LANES=8` they see only 4 lanes)
remains open.
