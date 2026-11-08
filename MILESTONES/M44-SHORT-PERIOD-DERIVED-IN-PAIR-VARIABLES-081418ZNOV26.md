# M44 — THE SHORT-PERIOD COEFFICIENTS, DERIVED IN THE PAIR VARIABLES

**Work-order item 1.** Status: **the method works and is externally validated. One gate fails,
its cause is measured, and the cure is named.** A fit is still not a method — and there is no
fit anywhere in this.

## 1. WHY THE PREVIOUS THREE ATTEMPTS ALL FAILED THE SAME WAY (M43)

I kept trying to subtract a **growing** term using a basis of **non-growing** functions.
Closure/peak went `2.000000 → 1.755077 → 1.980554e-08` and the residual **still grew at
+94 m/rev**. Only the ten-revolution slope gate could see it; one-revolution closure was
achievable and meaningless.

⇒ **THE GROWTH WAS NEVER IN THE SHAPE. IT IS ENTIRELY IN THE CLOCK.** `dz/da` at fixed *time*
grows, because perturbing `a` changes `n`. `dz/da` at fixed *clock* does not. M43 used the
fixed-time partial, inherited its ramp, and then tried to cancel that ramp with periodic
functions — structurally impossible.

## 2. THE STRUCTURE, AND IT IS THE PAIR FORM'S OWN

`z0(E) = a[A e^(iE) + B e^(-iE) − e]` has exactly four perturbable things, and they **are** the
pair variables:

| direction | meaning | bounded? |
|---|---|---|
| `b_a = dz0/da\|_E = z0/a` | SIZE (z0 is degree 1 in a) | yes |
| `b_e = a[A' e^(iE) + B' e^(-iE) − 1]`, `A'=−e/2s`, `B'=+e/2s` | ECCENTRICITY | yes |
| `b_w = i z0` | PHASE — a rotation, free | yes |
| `b_E = dz0/dE` | THE CLOCK | yes |

**All four periodic in E to 2.452e-16.** All four analytic — no finite differencing, after M43's
hand-differenced basis failed the ODE control at `4.916e-04` and `4.626e-03`.

Coefficients come from **solving** a 4×4 system (position + velocity = four real numbers) at each
clock sample, then splitting each coefficient into a secular rate (slope of the **revolution
means** — averaging annihilates the periodic part exactly) and a periodic remainder.
**Solving and averaging are derivations. There is no optimiser.**

## 3. ⚑⚑⚑ THE EXTERNAL WITNESS — A CONSERVATION LAW THE CODE WAS NEVER TOLD

At `i = 0` the J2 disturbing potential `R = k/r^3` is **central**, so energy and angular momentum
are conserved and **`a` and `e` have NO secular drift — exactly zero.** Nothing in the
derivation knows this.

```
delta_a: secular/rev = -1.288575e-04   periodic peak = 9.466239e+00   ratio = 1.361e-05
delta_e: secular/rev =  2.760290e-08   periodic peak = 3.374376e-03   ratio = 8.180e-06
```

**Both at ~1e-5 of their own periodic amplitudes.** This is the strongest evidence so far that
the derivation is right, precisely because it is not a comparison against another method of mine
— two of my own methods agreeing is ONE witness (041830Z).

And the apse rate against an independent closed form:
```
derived   dw/dt       = 7.246147e-07 rad/s      ratio to classical = 0.249283  (~1/4)
d(w+E)/dt derived     = 2.911161e-06 rad/s
classical dw/dt       = 2.906794e-06 rad/s      [(3/4) n J2 (RE/p)^2 (5cos^2 i − 1), i=0]
                                                 ratio 1.0015  -- 0.15%
```
⚠ **The SUM matches to 0.15%; `w` alone does not.** That is not an error, it is §4.

## 4. ⛔⛔⛔ M42's POLE, FINALLY LOCATED — AND IT IS NOT WHERE I SAID IT WAS

I predicted this before measuring: `b_w = i z0` and `b_E = dz0/dE` both tend to `i a e^(iE)` as
`e → 0`, so **ω is not identifiable separately from E for a near-circular orbit.**

```
      e    pivot spread    spread * e
 0.0001      9.2773e+06    927.729993
 0.0010      9.2856e+05    928.564407
 0.1000      1.0153e+04   1015.286133
   (spread * e) varies by only 1.0944x over three decades  -> EXACTLY 1/e
```

⇒⇒ **THE POLE WAS NEVER IN THE LAGRANGE EQUATIONS AND IT IS NOT IN THE PAIR FORM EITHER. IT IS
IN THE (ω, E) PAIR BEING NON-IDENTIFIABLE.** M42 concluded "the classical elements are
singular"; the sharper and correct statement is that **one specific *combination* is
unobservable, and any representation that carries ω and E separately inherits it — including
mine.** The periodic parts of `δw` and `δE` are both ≈3.0 rad and near-equal: individually
meaningless, physical only in combination.
⚑ **So M42's prescription — "use equinoctial elements" — was right for the wrong reason.** The
cure is not a different element set, it is **carrying `ω + E` as one variable.**

## 5. THE ONE FAILED GATE, WITH ITS CAUSE MEASURED

`[FAIL] the 4x4 solve is exact` — worst relative residual `2.222e-08` against my `1e-9` gate.
**Not moved, diagnosed:**
```
      e    pivot spread    solve resid    resid/spread
 0.0001      9.2773e+06     6.3271e-08      6.8200e-15
 0.0010      9.2856e+05     2.2224e-08      2.3933e-14
 0.1000      1.0153e+04     4.2840e-10      4.2195e-14
```
`resid/spread` is flat to 6.2× across three decades, at 1–20× machine epsilon ⇒ **the residual
IS the condition number times roundoff.** Same pole, third appearance.
⛔ **AND IT COSTS REAL ACCURACY: `6.327e-08` relative is 443 mm on a 7000 km orbit.** Carrying ω
and E separately injects 44 cm of pure numerical noise at `e = 1e-4`.

## 6. GATES THAT PASSED

| gate | result |
|---|---|
| basis periodic in E | 2.452e-16 |
| 10-rev non-growth, all four coefficients | ≤1.05% of peak (was +94 m/rev) |
| 10-rev non-growth, reconstructed displacement | **+0.52 m/rev**, 0.0222% of peak |
| ZERO control, J2 = 0 | all coefficients **exactly** 0 |
| J2 linearity | 0.50000, 0.50000 |
| secular drift of a, e | 1.4e-05, 8.2e-06 — the external witness |

## 7. WHAT IS **NOT** CLAIMED

- ⛔ **Peak short-period displacement reads 23,620.933 m, and I am NOT comparing that to M33's
  1,086 m.** They are different quantities: this is the full osculating-vs-mean short period;
  M33's was the residual *left over after* M31's fitted form had absorbed most of it. A ratio
  between them would be meaningless and I am not computing one.
- ⛔ **SCOPE: `i = 0`, radial-only J2, exactly planar.** The inclined case adds the `sin^2(i)`
  terms and an out-of-plane force. Not derived, not estimated.
- ⛔ No integer datapath, no RTL, no silicon for any of this. Host floating point throughout.

## 8. NEXT

Carry `λ = ω + E` as a single variable, reducing to **three well-conditioned pair-variable
coefficients**. That should close §5's gate and remove the 44 cm noise floor. Then the inclined
case.
