# TELEMETRY & GUIDANCE ON THE NATIVE REPRESENTATION — `080432Z NOV 26`

`silicon/guidance/tg_bench.py` · `=== ALL TELEMETRY/GUIDANCE CHECKS PASS ===` rc=0
Ground truth: HIS `machine_init.hex` + `regenerate_codebook.py` (absent ⇒ NOT MEASURED, exit 2).
Wall 0.01 s — **host harness, NOT machine execution.**

## THE REPRESENTATION — this is why it works at all

**state = (DIRECTION = a label on the 600-cell, RADIUS = a φ-EXPONENT)**

| need | native form | cost |
|---|---|---|
| rotation / propagation | **the tick itself**, `C(q)=g₅·q·g₆` | group closure, 0 LUT |
| `|r|` | `2·φᵐ` | a Fibonacci limb pair |
| `sqrt` | **halve an even exponent** | an exponent shift |
| `1/|r|²`, `1/|r|³` | **negate / negate-and-triple the exponent** | adds, 0 DSP |
| plane change | **relabel** | a permutation |
| radial Δv | **exponent step** | an add |

## RESULTS

**T1 — ORBIT CLOSURE.** All **120/120** directions return **EXACTLY** after 30 ticks.
CONTROL: no shorter period closes it, so 30 is the real period, not an artifact.
⇒ a float propagator has **no exact return, ever**.

**T2 — THE CONSERVED INVARIANT, and ⛔ MY FIRST VERSION OF THIS TEST WAS WRONG.**
I tested the 3-vector `r × v` and it **drifted at 12 of 18 nodes.** That was my **premise**:
`(Rr)×(Rv) = R(r×v)` holds for SO(3), and **the tick is not SO(3).** `g₅·q·g₆` is two-sided
⇒ **SO(4), two independent angles** — measured this watch as **α = 204°, β = 84°** (the sum and
difference of g₅/g₆'s half-angles 144 and 60; α+β = 288 = g₅, α−β = 120 = g₆).
⇒⇒ **THE MACHINE DOES NOT CONSERVE ONE ANGULAR MOMENTUM. IT CONSERVES TWO — one per invariant
2-plane.** That is "the holonomies are independent", showing up in the dynamics.

The exact conserved scalar is `Re⟨q, C q⟩`, **one value per closed loop, zero drift**:

| loop | `Re⟨q,Cq⟩` | |
|---|---|---|
| 0 | `(0,−2)` | `−2φ` |
| 1 | `(−2,0)` | `−2` |
| 2 | `(2,−2)` | `−2/φ` |
| 3 | `(0,0)` | **ORTHOGONAL** |

And the two-angle law is exact: `Σ Re⟨q,Cᵏq⟩/120 == 2cos(kα) + 2cos(kβ)`, **16/16**.
⛔ CONTROL: a **single** angle misses **8 of 15** k-values. **The pair is load-bearing.**

**T3 — RADIAL LAW.** `|r|` exact, `sqrt` = halving an even exponent, `1/r²` and `1/r³` exact
over m ∈ [−12,12]. CONTROL: the norm's exponent is `2m`, **even for every m — that is WHY
there is no root.**

**T4 — RANGE-RATE (Doppler).** `ṙ = (r·v)/|r|` exact on **33/33** samples. Division by `|r|`
is an **exponent negate**.

**T5 — GUIDANCE BURN.** **150/150** commanded burns (radial Δv × plane change) land back **on
the lattice**. CONTROL: a non-integer exponent is off-lattice and rejected — half a shell is
not a state.

## ⇒ AND THE ESTIMATION HALF WAS ALREADY MEASURED

Orbit determination is Gauss-Newton. `compiler/exact_vs_float_gn_solve.py`: exact CG
terminates in **≤ n steps with EXACTLY 0 residual** at cond(G) up to **4.09×10⁹**, where
float64 took 27 iterations and reached only 3.28×10⁻¹³.

## ⛔ WHAT IS *NOT* MEASURED — and I will not let these pass as results

* **No orbit has been integrated on the ladder.** I measured that the **primitives close**.
  A propagator written in this representation and stepped has **not been run**.
* **Nothing here ran on silicon.** Host Python only; no synth, no route, no device.
* `fractions.Fraction` is the stand-in wherever exact rationals appear in companion scripts —
  it has **no renormalization**, so any bit-width figure from it is a property of `Fraction`,
  not of this machine (`golden_cg_width_growth` measured renormalized growth as **exactly
  zero**).
* `chiral_finder` produced **0 bytes in 30 minutes** — **NOT MEASURED**, not a failure.
