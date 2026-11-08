# M67 — THE ERROR MECHANISM: **THE SQUARED APSE FACTOR.** (CO's "inertial factor" hint, followed.)

CO, awake, live: *"if we are seeing wild or incremental errors, refer back to the corpus, and
don't forget there is an inertial factor too."* **Both followed. The corpus answer was negative;
the inertial reading was right and led to the mechanism.**

## 1. THE CORPUS DOES NOT USE "INERTIAL" IN THE MECHANICAL SENSE
Searched with a **positive control first** (the field-equations file reads: 381 lines, `G_nat` 6,
`gap` 10, `mass` 22 — so an empty result means absent, not unreadable).
```
in C-PrimeFramework_FieldEquationsV_3: inert 0  momentum 0  angular 0  moment 0  torque 0
                                        (spin 5, frame 3, rotat 2)
stem "inert" across ALL 541 .md sidecars: 4 files -- all chemical ("noble ... inert")
                                        or `g_6 is class-inert`
```
⇒ **Not the corpus's vocabulary for it.** The `.md` sidecars are the extracted `.docx`, so that is
the corpus content, not a subset. ⚑ **Reported as a measured absence with its control, not as
"I couldn't find it."**

## 2. ⚑⚑⚑ SO I TOOK THE PHYSICS READING AND IT SPLIT BY INCLINATION
Decomposed the residual into the RSW frame — **cross-track is the orbit plane, i.e. the inertial
orientation:**
```
i=51.6, 5.25 rev: |err| 3137 m = radial 1416, along -897, CROSS 2652   -> CROSS dominant
i=28.5, 5.25 rev: |err|15731 m = RADIAL 13538, along -1598, cross 7849 -> RADIAL dominant
```
⇒ **The 4.8× inclination dependence of M66 is not one mechanism scaling — it is a DIFFERENT
DEGREE OF FREEDOM TAKING OVER.** At mid inclination the plane orientation carries the error; at
low inclination the shape does.

## 3. ⚑⚑⚑ AND THE RADIAL LAW IS IDENTIFIED: `(5cos²i − 1)²`
```
 i(deg)  5cos2i-1   radial(m)   rad/f^2
   20.0    3.4151     19606.3    1681.1
   28.5    2.8616     13538.3    1653.3
   40.0    1.9341      5961.1    1593.5
   51.6    0.9291      1416.3    1640.6
   60.0    0.2500       505.0    8080.1   <- breaks, CORRECTLY
```
**1681 / 1653 / 1594 / 1641 — a 1.055× spread across four inclinations.**
⇒⇒ **THE RADIAL ERROR IS THE SQUARE OF THE APSIDAL PRECESSION FACTOR** — second-order coupling of
the apse rate into the orbit shape. `(5cos²i − 1)` is exactly the factor in `dω/dt`, so **squaring
it is the signature of a first-order rate appearing at second order.** Mechanism identified, and
it is the dominant term below ~45°.
⚑ **60° breaks it for the right reason:** the critical inclination is **63.4°**, where
`(5cos²i − 1) → 0`. The normaliser vanishes while the error does not, so the ratio must blow up.
**A law that fails exactly where its own factor is zero is confirmed by that failure, not refuted.**

## 4. ⛔ AND MY GATE WAS WRONG — FIFTH TIME THIS WATCH
I gated *"spread < 2×"* over a sample **containing the singular point.** The gate FAILED at 5.07×
while the law holds to 1.055× on its domain. ⇒ **I tested a span containing a known pole.**
**Same family as every other mis-specified gate tonight: I wrote the shape I expected instead of
the property I needed, and did not ask where the property stops being defined.**

## 5. ⚠ CROSS-TRACK IS **NOT** IDENTIFIED
`cross/(cos i)²` spreads **1.5×** over 20–51.6° (8212 → 10164 → 10338 → 6873). `cos i` is the
nodal factor and is **approximately** right — **not clean enough to claim.** Stated as open.

## 6. SCOPE
Host floating point, J2 only, `a=7000 km`, `e=0.01`, five inclinations at 5.25 revolutions.
Quarter-offset epochs (half-revolution multiples are clock-blind, M64). **Derived model vs a true
propagation — not the lattice. No RTL, no synthesis, no silicon.**
