# M74 — THE MARS INTERCEPT ON THE NATIVE FORM. 090131Z NOV 26

CO: *"once you get this sorted, lets get a prediction for the mars intercept and see how
accurate our native methods are with that."*

Reproduce: `python3 silicon/guidance/mars/mars_intercept.py` — 16 gates, rc=0.

## ⛔⛔⛔ THE PREDICTION I MADE BEFORE MEASURING, AND IT HELD

> *"A heliocentric transfer is a pure Kepler arc — no J2. The two-spin dictionary is exact for
> any central force, so on that arc the spins are exact constants of motion. That predicts the
> native form has no secular error at all there — the 76–552 m/rev² was entirely a J2
> second-order artifact, not a property of the method."*

**CONFIRMED.** Spins drift `8.662e-16` over 25 states on a 315-day arc. Energy `1.585e-15`,
`|L| 5.902e-16`, clock residual `1.776e-15` rad. **The native form's own error is 4.5 mm on a
217 million km arc** (`2.086e-14` relative) — that is the double-precision floor, 94× `eps*r`.

## THE OPPORTUNITY — found, not assumed

Porkchop over 10,317 feasible (departure, TOF) pairs: **depart day 275, TOF 315 d, v_inf
3.3601 / 3.1054 km/s, sum 6.4655 km/s.** Native params `a = 1.236587 AU, e = 0.206955`,
`k = -0.085316, h = +0.188551`, `ix = -6.26e-03, iy = +2.59e-02`, `lam0 = +105.6127 deg`.
⚑ **EXTERNAL CROSS-CHECK: Hohmann is `a=1.262 AU, e=0.208`.** Mine lands within 2.0% and 0.5%
of a number I did not compute — the first independent witness this arc has had.
⚑ **No Omega, no argp, no inclination angle anywhere in the parameter set.** The ω-pole of M42
and the i=0 pole both absent by construction (M45's ε², M48's Rodrigues vector).

## ⚑⚑⚑ M73's DICTIONARY HOLDS AT e = 0.207 — 200× FROM WHERE IT WAS VALIDATED
`angle(J+,J-) = 23.887876394 deg` vs `2 arcsin(e) = 23.887876394`, **diff 7.11e-14 deg.**
M73 measured it at `e >= 0.001`. A transfer orbit is a different regime and it did not move.

## ⚑⚑⚑ THE VARIATIONAL FORM CAPTURES REAL THIRD-BODY PHYSICS TO 0.0079%
Item 1's machinery, unchanged, with a **time-dependent third-body force** in place of J2:
`integrate6_pert` reuses `basis6`/`plane_rho`/`ref_state`/`dgrav3` verbatim.

| perturber | arrival shift | × Mars radius |
|---|---|---|
| **jupiter** | **40,241.1 km** | 11.87 |
| venus | 3,615.0 km | 1.07 |
| saturn | 678.3 km | 0.20 |
| all three | 38,706.2 km | 11.42 |

Native first order reproduces the 38,706 km deviation to a **3.049 km residual**.

### ⛔ AND THE RESIDUAL IS THE SECOND-ORDER TERM — PROVEN BY HALVING THE MASSES
| GM scale | deviation | residual | resid/dev | ratio |
|---|---|---|---|---|
| 1.000 | 38,706.160 km | 3.048645 km | 7.876382e-05 | — |
| 0.500 | 19,353.035 | 0.762162 | 3.938204e-05 | **2.0000** |
| 0.250 | 9,676.506 | 0.190544 | 1.969140e-05 | **2.0000** |
| 0.125 | 4,838.250 | 0.047633 | 9.845088e-06 | **2.0001** |

**Four digits.** Same witness shape as M44's J2²-halving. Quadrature control: `N=8000` and
`N=32000` give the residual to **all seven printed digits** — so it is not integration error.

## ⛔⛔⛔ THE EARTH TERM WAS A DOUBLE COUNT: 10.6 MILLION km OF NOTHING
My first budget read **Earth 10,625,873 km — 3,134 Mars radii — from a body 318× lighter than
Jupiter.** It is not a close encounter: the perturbed run never comes within 927,793 km.
**Lambert's `v1` is the heliocentric velocity AT Earth's position, so Earth's gravity is
excluded BY CONSTRUCTION; adding it as a third body applies it twice.** The spurious impulse is
`GM_e/(v_inf · r_SOI) = 398600/(3.36 × 924000) = 0.128 km/s`, which over 310 days is exactly the
millions of km observed. **Mars at the far endpoint is the same error** — min distance 0.1 km,
because Lambert *targets Mars's centre*. ⇒ **Earth and Mars are excluded from the budget on
purpose, and the header says so.**
⚑ The `nan` that started this was the honest signal: at `t=0` the spacecraft **is** at Earth's
centre, so the third-body term divides by zero. **A NaN pointed at a modelling error that a
finite wrong number would have hidden** — and the first version of this budget *printed* that
finite wrong number for Venus/Jupiter/Saturn right beside it.

## ⚑⚑ THE ERROR ATTRIBUTION — AND WHY IT IS NEVER SUMMED
| source | size | status |
|---|---|---|
| native Kepler propagation (one clock solve) | **0.0045 m** | MEASURED |
| native 1st-order perturbation residual | **3,048.6 m** | MEASURED |
| omitted physics if perturbations ignored | 3.871e+07 m | MEASURED |
| **planetary ephemeris (mean elements)** | **NOT MEASURED** | **DOMINATES** |

**The native method's share is 0.090% of one Mars radius.** ⛔ **The ephemeris error is NOT the
method's error and the two must never be added** — that is M22's "the two things I compared were
actually one," one level out. No ephemeris library is installed (`jplephem`, `spiceypy`,
`astropy`, `skyfield`, `poliastro`, `erfa` all absent), no `.bsp` on disk, and I did not fetch
one. The elements are **published J2000 mean elements with NO century rates, typed by hand** —
external calibration in the F17 class, like `MU`/`J2`/`RE` (M39).
⛔ **DATES ARE EPOCH-RELATIVE DAYS. Saying "a 2033 launch" would be fabrication** — with no
century rates a calendar date is a fiction.
⚑ **Measured, not assumed: 1 km of Mars ephemeris error = 1 km of intercept miss** (ratio
1.0000–1.0014 across five perturbed elements). So the ephemeris passes straight through at unit
gain, and **the method adds nothing to it.**

## ⛔⛔ THREE MIS-SPECIFIED GATES, NINTH THROUGH ELEVENTH OF THE SAME PATTERN
*I write the shape I expect instead of the property I need.* All three physics results were
right; all three gates were mine.
1. **"end/start error ratio < 50"** — demanded no growth from a quantity whose growth was
   **the RK4 reference's roundoff**, not the native form's. The native arm does ONE CLOCK SOLVE
   and cannot accumulate. ⇒ **Property needed: does it FALL when the REFERENCE is refined?**
2. **"falls at 4th order, >8x per halving"** — true only while truncation dominates; the error
   hit the roundoff floor at the *second* point and then random-walked (8.25×, 1.25×, 0.198×).
   **M49's defect exactly: strict monotonicity where a plateau is legal.**
3. **"residual scales as (δr/r)²"** — failed 2492×. **The expansion parameter is the FORCE
   ratio, not the position ratio.** `resid/dev = 7.876e-05`; Jupiter's `|a_pert|/|a_sun|` I had
   *already printed* as `7.819e-05` one measurement earlier. **The right answer was in my own
   output and the gate I wrote looked past it.** Replaced with the mass-halving witness, which
   is decisive rather than scale-matched.
⚑ And a fourth instrument fault, caught on sight: a clock residual of **6.283 rad**. That is
`2π` — `rv_to_native` returns λ wrapped by `atan2` while `M0 + n·dt` grows monotonically.
Physics fine, comparison unwrapped. **Energy and |L| read 1e-15 in the same table and I believed
the one impossible number over the two consistent ones** until I read the value.

## ⛔ WHAT IS NOT CLAIMED
- **NO RTL, NO SILICON.** This is host float arithmetic. `zpairform.sv` is not in this loop and
  M22's physics↔hardware gap is **untouched**. Nothing programmed.
- **Three perturbers only.** No Earth/Mars beyond the patched conic, no solar radiation
  pressure (spacecraft-dependent), no GR, no asteroids, no higher zonals.
- **Patched-conic boundaries are hard SOI spheres**, 924,000 / 577,000 km. No hyperbolic arcs
  modelled at either end; `v_inf` is reported but no departure or capture burn is designed.
- **The ephemeris is NOT MEASURED** and dominates everything above.
- 7 artifact files from M51 remain tracked (needs the CO's call — a cleanup is a deletion).
