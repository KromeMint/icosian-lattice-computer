# M46 — THE MISSING VELOCITY TERMS. THE APSE RATE IS FIXED; A FALSE-PASS GATE IS RETRACTED.

## 1. ⛔⛔⛔ A GATE I REPORTED PASSING IN **TWO** MILESTONES WAS A FALSE PASS

M44 and M45 both celebrated this as the derivation's strongest evidence:
> At `i = 0`, `R = k/r^3` is central, so `da/dt = de/dt = 0` exactly. Nothing in the code knows
> that — and both came out at **~1e-5 of their own periodic amplitudes.**

**The ratio was real and the gate was meaningless.** It divided the secular drift by the
**periodic amplitude (9.47 km)** — a number so large that a `da/dt` **one thousand times the
truth** still reads `1.361e-05` and looks negligible.
```
      e    TRUTH da/dt      MINE (M44/M45)
  0.010   2.237596e-10       -1.233132e-07     <- 550x the truth, gate said 1.361e-05  PASS
```
⇒⇒ **A CONSERVATION WITNESS COMPARED TO THE WRONG SCALE IS NOT A WITNESS.** The denominator has
to be the quantity being claimed zero — i.e. **the truth** — not whatever large number happens to
be nearby. I had the right idea (use something the code was never told) and then **normalised it
into uselessness.**
⚑ The truth reference is new here: osculating `a` and the eccentricity **vector** read straight
off a propagated state. No variational equation, no linearisation, no closed form.

## 2. ⇒ WHAT I FIRST BLAMED, AND IT WAS WRONG — the disproof is the useful part

I predicted the **linearisation** was degrading over the averaging span (`δλ` drifts 1.7e-2
rad/rev ≈ 119 km, so quadratic terms should matter). **Measured and disproved:**
```
   nrev    derived dh/dt / e
      2       7.050991468e-07
     12       7.048111829e-07      <- 0.04% over nrev 2 -> 12
```
Span-independent. **Not the linearisation.** Stating the hypothesis in advance is what made the
disproof cheap.

## 3. ⚑⚑⚑ THE ACTUAL BUG: I DROPPED EVERY TERM WHERE THE *COEFFICIENT* VARIES

The reference velocity is `V = (n/ρ)·∂z/∂λ`. **Both `n` and `ρ` depend on the parameters**, and I
had computed only `(n/ρ)·∂b/∂λ`:
```
dV/da   = (dn/da)/rho * Zlam       + (n/rho) dZlam/da     dn/da     = -(3/2) n/a
dV/dk   = -(n/rho^2)(drho/dk) Zlam + (n/rho) dZlam/dk     drho/dk   = -cos lam
dV/dh   = -(n/rho^2)(drho/dh) Zlam + (n/rho) dZlam/dh     drho/dh   = -sin lam
dV/dlam = -(n/rho^2)(drho/dlam)Zlam+ (n/rho) Zlamlam      drho/dlam = k sin lam - h cos lam
```
⇒ **Perturbing `a` changes THE CLOCK RATE, not just the shape** — the same lesson as M43, where
the secular growth also turned out to live in the clock rather than the geometry. Twice now, the
clock was the thing I failed to differentiate.
⚑ This is exactly the fault the work order says to look for **before** rebuilding: *"make sure
you are calculating that in the right order and in the right direction… a small ordering that
could be switching a sign."* **It was switching a sign** — see e = 0.3 below.

### THE APSE RATE, AGAINST TRUTH — BEFORE vs AFTER
```
      e    TRUTH dw/dt       BEFORE   ratio        AFTER   ratio
  0.010   1.260828e-06   7.049494e-07  0.5591  1.453685e-06  1.1530
  0.030   1.393651e-06   6.598440e-07  0.4735  1.456014e-06  1.0447
  0.100   1.466246e-06   4.838581e-07  0.3300  1.482904e-06  1.0114
  0.300   1.753713e-06  -4.128486e-07 -0.2354  1.755095e-06  1.0008
```
**The sign flip is gone and it converges to 0.08% of truth** where truth is most reliable.
⚑ Judged only for `e ≥ 0.03`: below that **truth itself** is contaminated — the winding regime of
M45, where `|δe|` is not ≪ `e`.

## 4. ⛔ STILL OPEN AND NOT EXPLAINED: `da/dt`
```
   MINE 2.453320e-09   TRUTH 2.237596e-10   ->  11.0x
   physical: 1.43 cm/rev  vs truth 0.13 cm/rev   (was 72 cm/rev before the fix)
```
**50× better, still 11× the truth. Cause unknown. The gate FAILS and stays failing.** I am not
substituting an explanation for a measurement.
⚑ Also noted: truth's own `da/dt` goes **negative at e = 0.3** (`−5.99e-08`), so the truth readout
degrades there too — that row is not usable as a reference.

## 5. ⛔⛔ A NUMBER FROM M44/M45 IS SUPERSEDED
```
peak short-period displacement:   23,620.933 m  (M44, M45)  ->  13,359.711 m  (here)
10-rev growth:                    +0.52 m/rev               ->  +1.45 m/rev  (0.1% of peak, PASS)
```
**Do not quote 23,620.933 m.** It carried the missing velocity terms.

## 6. ⚑ AND ONE MORE MIS-SPECIFIED GATE, FIXED
M45's `B == ε²/(2(1+s))` gate asserted the naive and stable forms **agree** — but the rewrite
exists precisely because they do not. Re-tested against the **exact limit `e²/4`**:
```
e = 1e-10 .. 1e-6:   naive (1-s)/2  rel err = 1.220      <- 122% WRONG
                     eps^2/(2(1+s)) rel err = 2.500e-13
```
**Testing a replacement against the thing it replaces measures nothing.**

## 7. GATES PASSING NOW
identity 1,998 pts to **8.544e-12 km** · `ρ` identity **5.551e-16** · pivot spread **flat to
1.1459× over three decades** (vs M44's 1/e; worst 2.1263e+03 vs 9.2773e+06) · solve residual
**sub-mm** · apse rate **4.47% worst vs truth** · 10-rev non-growth · ZERO control **exactly 0** ·
J2 linearity **0.50000, 0.50000**.

## 8. SCOPE, UNCHANGED
`i = 0`, radial-only J2, exactly planar. Host floating point. **No integer datapath, no RTL, no
silicon.** Do not quote `dω/dt` below e ≈ 0.003.
