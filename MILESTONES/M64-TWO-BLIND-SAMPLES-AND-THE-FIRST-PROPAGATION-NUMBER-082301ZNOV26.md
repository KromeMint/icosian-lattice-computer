# M64 — TWO BLIND SAMPLES IN A ROW, AND THE FIRST HONEST PROPAGATION NUMBER.

First attempt at the figure the whole work order points at: **how far off is the native derived
model after N revolutions?** The number is now measured. **Getting to it took catching two
self-blinding samples and a fourth clock error.**

## 1. ⛔⛔ THE FOURTH CLOCK ERROR OF THE WATCH
I evaluated the model at `lam = n*t`. **`n*t` is the MEAN longitude; `lam` is the ECCENTRIC
longitude.** They are related by Kepler's equation `lam − e sin lam = n t`, and at e=0.01 that is
```
max |lam − n t| over a revolution = 9.480841e-03 rad = 66,365.9 m of along-track
```
⇒ **66 km.** The bell names this exact tell: *"every bug was a CLOCK-MISMATCH bug, not physics."*
**Fourth instance this watch**, and the one the mission statement warns about directly — *CLOCK E,
NOT M.*

## 2. ⛔⛔⛔ AND MY SAMPLE COULD NOT SEE IT. TWICE.
**First sample — integer revolutions.** At `rev = 1,2,5,10,20`, `lam = 2*pi*rev`, so `sin lam = 0`
and **`lam == n*t` IDENTICALLY.** Three error values came back **byte-identical** across a 66 km
clock change — `2873.503`, `5022.255`, `18031.908`. **That repetition is what exposed it.**
**Second sample — half-integer revolutions.** I "fixed" it with `2.5, 5.5, 10.5`. But
`sin(pi*(2k+1)) = 0` as well, so those are **equally degenerate:**
```
  revs   FIXED lam (m)       n*t (m)   clock fix buys
  0.25        4431.075     72825.028        68394.0   <- valid
  0.75        6302.129     64044.264        57742.1   <- valid
  1.25        4485.983     72858.030        68372.0   <- valid
   2.5        6741.306      6741.306            0.0   <- BLIND
   5.5        6341.433      6341.433            0.0   <- BLIND
  10.5        7082.034      7082.034            0.0   <- BLIND
```
⇒⇒ **THE DEGENERATE SET IS EVERY MULTIPLE OF HALF A REVOLUTION, NOT JUST THE INTEGERS.** I fixed
the symptom and re-picked from inside the same null set.
⚑ **A SAMPLE CHOSEN AT THE SYMMETRY POINTS OF THE THING UNDER TEST IS NOT A SAMPLE.** Same family
as the 6.67% fmax stride (M14) that skipped every failing slot: **the grid aligned with the
structure.** ⇒ **Sample at points with NO relation to the period — quarter offsets here, and
state WHY the sample can see the effect before trusting any number from it.** The B0 control now
prints `|lam − n t|` per sample point so blindness is visible rather than assumed.

## 3. THE NUMBER, AND IT IS NOT GOOD ENOUGH
**With the clock correct, sampled where the sample can see: 4,431 / 6,302 / 4,486 m at 0.25 /
0.75 / 1.25 revolutions.**
⇒ **4.4–6.3 km against a true 3-D J2 propagation inside 1.5 revolutions.**
⛔ **That is 4–6x the theory's own ~1,016 m floor (M44), so this is a TERM ERROR IN MY
RECONSTRUCTION, NOT a theory limit. I have not found it.**
⚑ **Leading suspect, stated as a suspect:** I rebuild position by evaluating `ref_state` at
**perturbed elements**, which is a **nonlinear** reconstruction of a **linear** correction. At
1.25 rev `δλ ≈ 9.1e-4 rad ≈ 6.4 km` — **the same order as the error**, so the second-order term is
not negligible. The linear form is `pos = ref + Σ coeff·basis`, which is what the extraction
actually solved. **Not yet measured either way.**

## 4. WHAT PASSED
`ZERO CONTROL: J2=0 gives identically zero corrections (max 0.000e+00)` · 2-lane difference stack
carries a linear drift over 500 ticks exactly, and **fails on a quadratic** so the check can fire ·
the clock-visibility control.

## 5. ⇒ NEXT, AND WHY THIS ONE AND NOT ANOTHER
**Reconstruct position LINEARLY (`ref + Σ coeff·basis`) and compare to the nonlinear
element-perturbation rebuild.** If the linear form drops the error toward the 1 km floor, the
second-order term was the whole gap. **That is a one-run discriminator** and it tests the specific
suspect rather than re-deriving anything.

## 6. SCOPE
Host floating point. e=0.01, i=51.6°, J2 only. One eccentricity. **No RTL, no synthesis, no
silicon.** Numbers are model-vs-truth position error, not hardware.
