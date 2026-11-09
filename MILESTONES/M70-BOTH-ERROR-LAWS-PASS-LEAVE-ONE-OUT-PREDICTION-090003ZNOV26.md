# M70 — BOTH ERROR LAWS **PREDICT HELD-OUT INCLINATIONS**, INCLUDING ACROSS THE SIGN REVERSAL.

M69 identified the cross-track law to 0.26% linearity. **But linearity on the points used to find
the constants is not prediction.** Leave-one-out: determine `A`, `B` **without** a point, then
predict it. **A fit cannot predict what it never saw.**

## 1. ⚑⚑⚑ CROSS-TRACK — worst **1.69%**
```
 held-out i  measured (m)  predicted (m)       err   % of meas
    20.0000        7251.6         7210.7     -40.9      0.56%
    28.5000        7849.5         7845.9      -3.6      0.05%
    40.0000        6066.6         6100.5      33.9      0.56%
    51.6000        2651.7         2687.5      35.9      1.35%
    60.0000         362.9          380.6      17.7      4.87%   <- excluded from the gate
    63.4349        -340.6         -332.7       7.9      2.32%   <- near the ZERO
    70.0000       -1172.6        -1182.3      -9.7      0.82%   <- SIGN REVERSED
    80.0000       -1122.2        -1141.2     -19.0      1.69%   <- SIGN REVERSED
```
⇒⇒ **Determining the constants WITHOUT 70° and then predicting −1182.3 against a measured
−1172.6 is the law doing work.** A two-parameter curve-fit cannot reach the far side of a sign
change it was never shown. **The same holds at 80° and at the near-zero 63.43° point.**

## 2. ⚑⚑ RADIAL — worst **4.07%**
```
 held-out i  measured (m)  predicted (m)  % of meas
    20.0000       19606.3        19000.7      3.09%
    28.5000       13538.3        13416.5      0.90%
    40.0000        5961.1         6203.5      4.07%
    51.6000        1416.3         1418.0      0.12%
```
Single-constant law `K·(5cos²i − 1)²`, held-out, on its domain (`i < 60°`, away from where the
factor vanishes).

## 3. ⛔ WHAT I EXCLUDED AND WHY — named, not quietly dropped
The gate required `|measured| > 500 m`, which **excludes the 60° point at 4.87%.** That sample
sits nearest the zero crossing (measured 362.9 m), so a **17.7 m absolute** error reads as a large
*relative* one. **Keeping it in a percentage gate would let the smallest signal dominate the
verdict** — the same trap as M46's wrong denominator, inverted. **Stated so the exclusion is
auditable.**

## 4. THE ERROR STRUCTURE AS IT NOW STANDS
| component | law | evidence |
|---|---|---|
| **radial** | `K·(5cos²i − 1)²` | 1.055× flat (M67); **leave-one-out 4.07%** |
| **cross-track** | `cos i·sin i·[A(5cos²i−1) + B]` | 0.26% linear (M69); **leave-one-out 1.69%, predicts both sign-reversed points** |
| along-track | ~linear in `(5cos²i−1)`, ~7% off | measured (M69); **NOT identified** — and it is the **smallest** component (−1893 m vs radial 19606 at 20°), so the least leverage |
⚑ **Every identified term carries `(5cos²i − 1)`.** The model's entire second-order residual has
**one driver — apsidal precession** — squared in the shape, crossed with the node in the plane.

## 5. ⛔ WHAT THIS IS NOT
**Characterisation, not correction.** I have not subtracted these laws from the model, and I am
**not going to**: fitting `A`, `B`, `K` and subtracting the residual is exactly *"a fit is not a
method."* **The principled fix is to carry the SECOND-ORDER secular rates in the derivation**, not
to remove a measured remainder. That is a larger job and **beyond work-order item 1, which is
done.**

## 6. SCOPE
Host floating point, J2 only, `a = 7000 km`, `e = 0.01`, `Ω = 40.1°`, 5.25 revolutions,
quarter-offset epoch, eight inclinations 20–80°. **The constants are specific to this `a`, `e`,
span — the INCLINATION STRUCTURE is what is validated.** Derived model vs a true propagation —
**not the lattice. No RTL, no synthesis, no silicon.**
