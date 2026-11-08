# M45 — THE PAIR FORM'S OWN REGULAR FORM, AND A CLEAN 1/4 THAT WAS TWO ERRORS MULTIPLYING

## 1. ⛔⛔⛔ M44's APSE-RATE EVIDENCE IS WITHDRAWN. BOTH HALVES OF IT.

M44 reported, as evidence the derivation was right:
> `dω/dt` alone is 0.2493× classical, but `d(ω+E)/dt = 2.911161e-06` vs classical
> `2.906794e-06` — **ratio 1.0015**, against a closed form nothing was fitted to.

**Both numbers are withdrawn, for two different reasons, and neither is a coordinate artifact.**

### (a) At e = 0.001, `dω/dt` IS NOT A DEFINED QUANTITY
An external witness — the eccentricity **vector** read off a true RK4 propagation, independent of
both my derivation and the textbook — returned `dω/dt = 1.080926e-03 rad/s`, which **is the mean
motion** (`n = 1.078008e-03`). The e-vector is **winding once per orbit, not precessing:**
```
      e    |de|/e  turns/rev
  0.001    3.3740     1.0032     <- winds; dw/dt is not a rate
  0.003    1.1269     0.0020
  0.010    0.3411     0.0015     <- genuinely precesses
```
**The cause was already printed in M44's own table and I read past it:** the J2-induced swing in
the e-vector is `3.374e-03` against `e = 1.0e-03` — **more than 3× the element it perturbs.**
When the perturbation to a vector exceeds the vector, its *direction* has no secular rate.
⛔ **THIRD APPEARANCE OF THIS EXACT PATTERN.** M41 had `de = 1.59e-03` against `e = 1e-03`; M42
named it; I then walked past it twice more. **The gate must be `|δx| << x`, never an absolute
threshold.**

### (b) THE TEXTBOOK FORMULA I QUOTED IS 2× THE TRUTH
```
      e    TRUTH dw/dt       CLASSICAL     cls/truth
  0.003   1.461248e-06    2.906841e-06        1.9893
  0.010   1.460928e-06    2.907370e-06        1.9901
  0.030   1.463228e-06    2.912028e-06        1.9901
  0.100   1.490857e-06    2.965808e-06        1.9893
  0.300   1.769570e-06    3.510190e-06        1.9836
```
**Flat at 1.99 across two decades ⇒ a definitional factor, not noise.**
`(3/4) n J2 (RE/p)^2 (5cos^2 i − 1)` is **not the right reference for radial-only J2 at i = 0.**
⚑ My **force** is verified correct and is not the problem: `U_pert = −k/r^3` ⇒
`f_r = −∂U/∂r = −3k/r^4`, which is what the code integrates.
⇒ **THE TRUTH PROPAGATION IS THE AUTHORITY FOR THIS RATE FROM NOW ON. DO NOT RE-QUOTE THE
CLOSED FORM.** Fixing which textbook expression is right at i = 0 is a separate question and I am
not guessing at it.

### (c) ⇒⇒ AND THIS IS THE LESSON: `0.4930 / 1.9893 = 0.248`
**M44's "clean 1/4" was the PRODUCT OF TWO INDEPENDENT ERRORS** — a reference 2× too big and a
derived rate ~0.5× too small. Neither was visible on its own; multiplied, they produced a number
so tidy that I reported it as structure.
⛔ **A SUSPICIOUSLY CLEAN RATIO IS NOT EVIDENCE OF STRUCTURE. IT CAN BE TWO MISTAKES AGREEING.**
This is the opposite failure from M43's `50.0000%`/`2.000000`, where roundness *was* the
diagnosis. Round numbers demand an explanation in **both** directions.

## 2. ⛔⛔ A REAL DEFECT, NOW DEBUGGABLE: MY DERIVED APSE RATE IS WRONG
```
      e   DERIVED dw/dt   der/truth
  0.003    7.203618e-07      0.4930
  0.010    7.049494e-07      0.4825
  0.030    6.598440e-07      0.4510
  0.100    4.838581e-07      0.3246
  0.300   -4.128486e-07     -0.2333     <- SIGN FLIP
```
**A sign flip is not a coordinate artifact.** Note the structure: the **radial** part of `ε̇` is
correct (`d|ε|/dt` passes at `8.180e-06` of its periodic amplitude — angular momentum conserved),
and only the **tangential** part is defective. That localises the bug to one term.
⇒ **NEXT MEASUREMENT.** And it now has a trustworthy external reference to debug against, which
is the thing that was missing for three milestones.

## 3. ⚑⚑⚑ WHAT DID LAND: THE PAIR FORM CONTAINS ITS OWN REGULAR FORM

Derived, not imported. Carry the **complex eccentricity** `ε = e e^(iω) = k + i h` and the
**eccentric longitude** `λ = ω + E`; with `u = |ε|²`, `s = √(1−u)`:

```
z = a [ ((1+s)/2) e^(i lam)  +  (eps^2 / (2(1+s))) e^(-i lam)  -  eps ]
```

**THE IDENTITY THAT MAKES IT REGULAR:** `B = (1−s)/2 = ε²/(2(1+s))·e^(−2iω)`, because
`(1−s)(1+s) = u = e²`. The naive down-arm coefficient `B e^(2iω)` *looks* singular — it carries
`e^(2iω)` with ω undefined at e = 0 — but **it is exactly `ε²/(2(1+s))`: a polynomial in ε over
something tending to 4. No pole.**
⇒⇒ **THE DOWN ARM'S AMPLITUDE IS ε² — THE SQUARE OF THE COMPLEX ECCENTRICITY.** The up arm
carries `(1+s)/2 → 1`, the down arm `ε²/4 → 0`, the offset `−ε`. **ω never appears alone, so
M44's degeneracy is structurally impossible here rather than merely small.**
⚑ Also regular: `ρ = 1 − e cos E = 1 − Re(ε̄ e^(iλ))`, and Kepler is
`λ − Im(ε̄ e^(iλ)) = ω + M`. Both polynomial in ε. **Clock λ, never M.**

**IDENTITY CONTROL RUN FIRST, BEFORE ANY CONCLUSION:** regular form == rotated pair form,
**1,998 points, e up to 0.9, max diff 8.544e-12 km.** `ρ` identity to `5.551e-16`.

**THE 1/e POLE IS GONE — the decisive test, predicted before measuring:**
```
      e    pivot spread     spread * e     M44 spread   improvement
 0.0001      9.2780e+02       0.092780     9.2773e+06       9999.2x
 0.0010      9.2927e+02       0.929274     9.2856e+05        999.2x
 0.1000      1.0979e+03     109.787981     1.0153e+04          9.2x
   pivot spread varies by only 1.1833x over three decades
```
Solve residual **442.8995 mm → 0.2232 mm** on a 7000 km orbit.

⚑ **AND THE REWRITE FIXES A REAL CANCELLATION**, which my own gate mis-tested (it asserted the
naive and stable forms *agree*, when the point is that they do not):
```
e = 1e-08:  naive (1-s)/2 = 5.551e-17     eps^2/(2(1+s)) = 2.500e-17     exact e^2/4 = 2.500e-17
```
**The naive form is wrong by 2.2× at e = 1e-8.** The gate was mis-specified; the result is good.

## 4. GATES THAT STILL PASS
`delta_a` no secular drift **1.361e-05** · `|ε|` no secular drift **8.180e-06** (both external
conservation witnesses) · 10-rev non-growth **+0.52 m/rev** · ZERO control **exactly 0** ·
J2 linearity **0.50000, 0.50000** · identity and `ρ` identities above.

## 5. NOT CLAIMED
- ⛔ 23,620.933 m is **not** comparable to M33's 1,086 m. Different quantities. No ratio.
- ⛔ **SCOPE: i = 0, radial-only J2, exactly planar.** Inclined case not derived.
- ⛔ Host floating point. No integer datapath, no RTL, no silicon.
- ⛔ **Do not quote `dω/dt` below e ≈ 0.003.** It is not a rate there.
