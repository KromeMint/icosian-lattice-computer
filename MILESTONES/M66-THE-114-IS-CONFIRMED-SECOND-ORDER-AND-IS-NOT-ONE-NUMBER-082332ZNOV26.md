# M66 — THE `rev²` COEFFICIENT IS **CONFIRMED SECOND-ORDER**, AND IT IS **NOT ONE NUMBER**.

M65 reported 114 m/rev² and asserted it was *"the signature a first-order theory must have."*
**That was an interpretation. It now has an independent test it could have failed, and a scope it
did not have.**

## 1. ⚑⚑⚑ CONFIRMED SECOND-ORDER — THE TEST THAT COULD HAVE KILLED IT
If the error is the **neglected second-order secular term**, the `rev²` coefficient must scale as
**J2²** — halve J2, quarter the coefficient. If it were a **first-order term I had dropped**, it
would merely halve.
```
 J2 factor   coef (m/rev^2)    ratio   expect
     1.000          113.829              0.25
     0.500           28.481   0.2502     0.25
     0.250            7.149   0.2510     0.25
```
**0.2502 and 0.2510 against 0.25.** ⇒ **The 114 is the theory's own second-order limit, not a
missing term.** The derivation is complete to first order, and the residual is what first order
cannot reach.
⚑ This is the same discriminator shape as M44's `0.4998 / 0.4999 / 0.5000` — **a scaling exponent
is the cheapest honest test of an interpretation**, because the wrong interpretation predicts a
different exponent and nothing else has to be modelled.

## 2. ⛔⛔ AND QUOTING 114 AS "THE" NUMBER WOULD HAVE BEEN WRONG
```
   a (km)      e  i (deg)   coef (m/rev^2)
     7000  0.010     51.6          113.829
     7000  0.050     51.6          122.467     +8%   (weak in e)
     7000  0.010     28.5          551.857     4.8x WORSE
     8000  0.010     51.6           76.256     -33%
```
⇒ **Strongly INCLINATION-dependent (4.8× from 51.6° to 28.5°), moderately altitude-dependent,
weakly eccentricity-dependent.**
⇒⇒ **THE HONEST FIGURE IS A RANGE: 76–552 m/rev² over the configurations tested — not a
constant.** M65's scope caveat said *"one eccentricity, one altitude"*; **this is what that caveat
was actually hiding, and the worst case is nearly 5× the number I led with.**
⚑ Plausible mechanism (**not measured**): second-order terms go as the squares of the first-order
secular rates, which carry `cos i` and `(5cos²i − 1)`. Between 28.5° and 51.6° those factors
change by 2.0× and 3.1× respectively; squared, they bracket the observed 4.8×. **Consistent, not
demonstrated.**

## 3. WHERE THE MODEL STANDS
| | |
|---|---|
| quarter revolution, i=51.6°, 7000 km | **7.705 m** |
| one revolution | **~114 m** |
| three revolutions | **~1.2 km** |
| growth law | **`coef · rev²`, coef CONFIRMED ∝ J2²** |
| coefficient range measured | **76–552 m/rev²** (i, a dependent) |

## 4. SCOPE — tightened, not repeated
Host floating point. **J2 only; no higher zonals, no drag, no third body.** Four configurations,
`a ∈ {7000, 8000}`, `e ∈ {0.01, 0.05}`, `i ∈ {28.5°, 51.6°}` — **a 2×2×2 corner sample, not a
sweep.** Quarter-offset epochs only (every multiple of half a revolution is clock-blind, M64).
**This is the DERIVED MODEL vs a TRUE PROPAGATION — not the lattice propagating anything.
M22's gap stands.**
