# M73 — **THE NATIVE DICTIONARY.** SUM = THE PLANE. DIFFERENCE = THE APSE. ANGLE = THE
# ECCENTRICITY. AND THE MACHINE ALREADY EMITS SUM AND DIFFERENCE.

M72 identified the structure: an orbit is two equal `su(2)` spins. **This is the dictionary, and
every entry is an exact identity.**

## 1. ⚑⚑⚑ ALL FOUR, MEASURED
```
J+ + J- == L                      max rel 9.644e-17   -> the ORBIT PLANE is the spin SUM
J+ - J- == D (scaled LRL)         max rel 4.636e-16   -> the APSE LINE is the spin DIFFERENCE
angle(J+,J-) == 2*arcsin(e)       <= 8.0e-12 deg for e >= 0.001, over 1408 states
|J+| == |J-| == sqrt(MU a)/2      7.066e-16 (M72)     -> the SCALE
```
Swept over `a ∈ {7000, 26600}`, four inclinations, four `argp`, four true anomalies, eleven
eccentricities — **1408 states. An identity cannot care about any of them, and it doesn't.**

| orbital quantity | native expression |
|---|---|
| **orbit plane** | the spin **SUM** |
| **apse line** | the spin **DIFFERENCE** |
| **eccentricity** | the **ANGLE** between the spins, `2·arcsin(e)` |
| **scale** | the **common magnitude** — the φ-exponent lane (M72; *not* "energy") |

⇒⇒ **NO ELEMENTS. NO STORED `e`.** Eccentricity is not a number the machine holds — **it is how
far apart the two spins are.** At `e = 0` they coincide into a single spin, which is **the ω/clock
degeneracy of M44/M45 arriving from a completely independent direction.**

## 2. ⚑⚑⚑ AND THE MACHINE ALREADY COMPUTES IT
`zpair8` (M52, in silicon) emits exactly **`sum = C^k + C^-k`** and **`diff = C^k − C^-k`** from two
counter-rotating arms. **Those are the plane and the apse.** M60 measured that the single arm is
**never** planar (rank 3, all seeds) while **both combination arms always are** (rank ≤2) — which is
this dictionary showing up in the geometry before I knew what it meant.
```
zpair8 (both arms + sum/diff)        177 CLB LUT /  49 FF / 0 DSP
complete pair-form datapath (M71)    574 CLB LUT /  50 FF / 0 DSP / WNS +0.777
```
⇒ **The hardware was already the right shape. I spent five milestones trying to read classical
elements off it instead of asking what it natively computes.** The CO's correction —
*"stop putting square objects into round holes"* — was the whole fix.

## 3. ⛔ MY GATE FAILED ON CONDITIONING, NOT ON THE IDENTITY — EIGHTH THIS WATCH
```
e >= 0.001 : <= 8.009e-12 deg   (5.684e-14 at e=0.9)
e = 1e-06  :    1.081e-08 deg
e = 0      :    1.207e-06 deg   <- A -> 0, arccos of two near-identical unit vectors
```
At `e → 0` the LRL vector vanishes, so `arccos` of a dot product approaching 1 **catastrophically
cancels.** `1.2e-06 DEGREES` is numerical noise, not model error. **I set ONE absolute tolerance
across a range containing a numerically singular endpoint** — the same family as M67's span
containing a pole. **Eighth mis-specified gate, and the pattern has never changed: I write the
shape I expect instead of asking where the property stops being measurable.**

## 4. HOW J2 MOVES THE SPINS — measured, with the limit named
From a true 3-D propagation (M72's run, `a=7000`, `i=51.6°`):
```
both spins precess about z with LINEAR phase (fit residual ~1.1e-03 rad)
w- = -9.027464e-07 rad/s  vs  classical dOmega/dt = -9.029532e-07   (0.02%)
w+ - w- grows with e: -6.07e-09 (e=0.01) -> -2.30e-07 (e=0.30), ~= -e * domega/dt to ~6%
spin separation: 1.1459 deg (e=0.01) -> 34.9152 deg (e=0.30)
```
⇒ **J2 secular motion IS an so(4) element — two independent rotations about a common axis**, which
is structurally what the two-sided tick implements.
⛔ **NOT CLAIMED: that the lattice's fixed 72°/120° per tick ARE these rates.** The lattice rates
are set by the group; J2's depend on `a, e, i`. **The scale factor between them is unmeasured.**
⛔ Also: `|J±|` showed an 8.43e-04 spread over 20 revolutions — **short-period oscillation, not
secular drift** (both spreads identical at 22.2757, so they stay equal as SO(4) requires). **My
conservation gate tested total spread where the drift was the property. Seventh mis-specified gate.**

## 5. SCOPE
Host floating point. `MU` is body calibration per F17/M39 — **and "energy" is not the native name
for the Casimir; the SCALE is (M72, CO's correction).** No RTL change, no synthesis, no silicon.
