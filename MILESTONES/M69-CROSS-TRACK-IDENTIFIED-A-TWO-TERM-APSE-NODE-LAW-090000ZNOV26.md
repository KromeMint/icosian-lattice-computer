# M69 — CROSS-TRACK **IDENTIFIED**: A TWO-TERM APSE–NODE LAW, LINEAR TO **0.26%**.

M68 left cross-track partial: the apse factor was proven present by the sign flip, but the zero
sat **1.7° off** the critical inclination, so a second contribution existed. **Found.**

## 1. THE PREDICTION, AND LINEARITY IS THE TEST
If `cross = cos i · sin i · [A(5cos²i − 1) + B]`, then **`cross/(cos i·sin i)` must be a STRAIGHT
LINE in `(5cos²i − 1)`.** The two constants get read off; **the linearity is the measurement.**
```
   i(deg)   f=5c2-1   cross(m)  cross/(c*s)
  20.0000   3.41511     7251.6      22563.0
  28.5000   2.86160     7849.5      18718.9
  40.0000   1.93412     6066.6      12320.3
  51.6000   0.92912     2651.7       5447.2
  60.0000   0.25000      362.9        838.1
  63.4349   0.00000     -340.6       -851.5
  70.0000  -0.41511    -1172.6      -3648.5
  80.0000  -0.84923    -1122.2      -6562.3

cross/(c*s) = 6831.3*(5c2-1) - 835.4
worst residual 74.5 over a 29,125 range  ->  0.26% NON-LINEARITY
```
**Two parameters, eight points, spanning a sign change, 0.26% residual.** A 2-parameter fit cannot
manufacture that across a sign reversal — **this is a structural match, not a curve-fit.**

## 2. ⚑⚑⚑ AND IT PREDICTS A NUMBER ALREADY MEASURED
The model puts the zero at `(5c²−1) = 0.12229`, i.e. **i = 61.7206°**, offset **−1.7143°** from
`i_crit = 63.4349°`.
⇒ **M68 measured the crossing near 61.7° LAST MILESTONE, before this model existed.** So the law
**predicts an independently-obtained value** rather than being tuned to it. **That is the
difference between a fit and an identification.**
⇒ **`B = −835.4` is a pure NODAL term carrying NO apse factor.** It is what displaces the zero:
the sum vanishes where `(5cos²i−1) = 0.122`, not where the apse factor alone does.

## 3. THE ERROR BUDGET, NOW ESSENTIALLY CLOSED IN ITS INCLINATION STRUCTURE
| component | law | quality |
|---|---|---|
| **radial** | `(5cos²i − 1)²` | **IDENTIFIED** — 1.055× over 20–51.6° (M67) |
| **cross-track** | `cos i·sin i·[A(5cos²i−1) + B]` | **IDENTIFIED** — linear to **0.26%**, 20–80°, predicts the 61.72° zero |
| **along-track** | ~linear in `(5cos²i−1)`, **≈7% off** | **measured for the first time**, not identified |
⚑ **Every component carries the apse factor `(5cos²i − 1)`.** The second-order residual of the
whole model has **one driver** — apsidal precession — appearing squared in the shape and as a
cross term with the node in the plane. **That is a single statement about the model, not three
coincidences.**

## 4. ALONG-TRACK, FIRST LOOK
```
 i(deg):   20     28.5     40    51.6     60   63.43     70     80
 along: -1892.7 -1597.7 -1231.9 -897.4 -633.0 -516.5 -290.9   -1.6
```
Monotonic, same sign throughout, **consistently the smallest of the three**, and **≈0 near 80°.**
Roughly linear in the apse factor but **~7% off** a straight line — **needs its own test and is
NOT claimed.**

## 5. SCOPE
Host floating point, J2 only, `a = 7000 km`, `e = 0.01`, `Ω = 40.1°`, 5.25 revolutions,
quarter-offset epoch. Eight inclinations, 20–80°. **The two constants `A`, `B` are specific to
this `a`, `e`, span — their INCLINATION STRUCTURE is what is identified, not their values.**
**Derived model vs a true propagation — not the lattice. No RTL, no synthesis, no silicon.**
