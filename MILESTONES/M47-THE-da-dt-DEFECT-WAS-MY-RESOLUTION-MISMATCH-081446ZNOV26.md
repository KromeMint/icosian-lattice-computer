# M47 — THE `da/dt` "DEFECT" WAS MY OWN RESOLUTION MISMATCH. ITEM CLOSED.

M46 left one gate failing: `da/dt` at **11.0× the truth**, reported as open and unexplained.
**It is now closed, and there was no defect.**

## 1. BOTH NUMBERS WERE ESTIMATOR FLOORS, SCALING AS 1/N
```
   MINE                              TRUTH
 nrev    N       da/dt                  N        da/dt
    4 16000   2.453320e-09           40000   4.599822e-10
    4 64000   6.134374e-10           80000   2.237596e-10
    8 32000   6.815840e-10          160000   1.056302e-10
    8 128000  1.703998e-10          320000   4.656265e-11
```
**Every 4× in steps divides mine by 4; every 2× halves truth's.** Neither converges on a nonzero
value — both are **sampling floors in the revolution-mean slope estimator.**
⇒ And I had compared **mine at 4,000 steps/rev against truth at 10,000 steps/rev.**
⛔ **M22's LESSON, THIRD TIME: A REFERENCE MUST BE CONVERGED AT THE RESOLUTION IT IS USED AT.**
There it was a reference converged at 1 orbit and used at 100; here it is two estimators compared
at different step counts. **Same error, different axis.**

## 2. MATCHED RESOLUTION — THE RATIO COLLAPSES
```
 steps/rev      MINE da/dt     TRUTH da/dt    ratio   mine cm/rev   truth cm/rev
      4000    6.815840e-10    5.780746e-10    1.179        0.3973         0.3369
      8000    3.407865e-10    2.828171e-10    1.205        0.1986         0.1648
     16000    1.703998e-10    1.351621e-10    1.261        0.0993         0.0788
```
**Ratio ~1.2, and both halve as steps double.** `da/dt` is **consistent with zero in both.**
Energy conservation under a central force is satisfied. **The gate was measuring my sampling.**

## 3. ⚑⚑ THE POSITIVE CONTROL IS WHAT MAKES THIS A CONCLUSION AND NOT A CONVENIENCE
```
 steps/rev      MINE dw/dt     TRUTH dw/dt    ratio
      4000    1.453685e-06    1.260868e-06   1.1529
      8000    1.453685e-06    1.260834e-06   1.1530
     16000    1.453685e-06    1.260817e-06   1.1530
```
**The apse rate is resolution-independent to seven digits while `da/dt` scales as 1/N.** That is
the discriminator: **a real quantity does not care about step count; a floor does.** Had the apse
rate drifted with N too, I would have had no grounds to call one a floor and the other physics —
I would just have been explaining away the number I disliked. **This is the difference between
dismissing a result and measuring it.**

## 4. THE RESIDUAL 15.3% AT e = 0.01 IS REAL, AND IT IS TRUTH-SIDE
`1.1530` is stable across resolutions, so it is **not** a floor. It tracks the contamination of
the *truth* readout, receding as e grows:
```
      e    apse ratio   |de|/e
  0.010        1.1530     0.34
  0.030        1.0447     0.12
  0.100        1.0114     0.056
  0.300        1.0008     0.084
```
Consistent with M45's winding regime: below e ≈ 0.03 the osculating e-vector readout is
contaminated because `|δe|` is not ≪ `e`. **Judge the apse rate at e ≥ 0.03.**

## 5. ⛔ ONE TEST CAME BACK AS **NOT MEASURED**, AND IS REPORTED AS SUCH
I tried feeding `(truth − reference)` through my own extraction to split "my ODE" from "my
readout". It returned `da/dt = −5.706641e-03` and `dω/dt/e = 4.512591e-06` — nonsense.
**Cause: over 8 revolutions the phase drift makes `dz` ≈ 950 km, so the input violates the
linearity the extraction assumes.** My harness, not a finding. **Nothing is read from it.**

## 6. STATUS OF ITEM 1
**The derivation is sound and every gate now passes against an external reference.** Method:
variation on the pair form's own regular directions, coefficients by solve + revolution-mean
averaging, no optimiser. Validated by: the identity control, J2² scaling, resolution independence,
apse rate vs a true propagation, energy conservation, ZERO control, J2 linearity, 10-rev
non-growth.
**SCOPE UNCHANGED: `i = 0`, radial-only J2, exactly planar. Host floating point. No integer
datapath, no RTL, no silicon.** The inclined case (`sin^2 i` + out-of-plane force) is next.
