# M20 — TELEMETRY & GUIDANCE ON THE ICOSIAN LATTICE
## Fundamentals, engines, results, and where it stands

**`080655Z NOV 26`** · branch `main` · repos
[`icosian-lattice-computer`](https://github.com/KromeMint/icosian-lattice-computer) and
[`icosian-telemAndGuidance`](https://github.com/KromeMint/icosian-telemAndGuidance)

Everything below is **measured on the CO's own artifacts** — `machine_init.hex` and
`regenerate_codebook.py` — or synthesised OOC on `xck26`. Where something is an estimate, an
extrapolation, or unmeasured, it says so in that sentence.

---

# 1. THE FUNDAMENTALS

## 1.1 The state is a label and an exponent

**state = (DIRECTION = a label on the 600-cell, RADIUS = two ℤ[φ] limbs `a + b·φ`)**

There is no coordinate triple and no address. The direction *is* a vertex of the 600-cell —
one of the 120 unit icosians, the binary icosahedral group 2I. The radius is a pair of
integers interpreted in `ℤ[φ]`, `φ² = φ + 1`.

| operation | native form | cost |
|---|---|---|
| propagation / rotation | **the tick**, `C(q) = g₅·q·g₆` | group closure, **0 LUT** |
| `×φ`, `×φ⁻¹` | `golden_mul_cp`, CA/CB as elaboration constants | **a wire and one add** |
| `sqrt` | halve an **even** exponent | an exponent shift |
| `1/r²`, `1/r³` | negate / negate-and-triple the exponent | adds, **0 DSP** |
| plane change | relabel | a permutation |
| radial Δv | exponent step | an add |
| secular precession | fractional accumulator + carry | **one add per revolution** |

## 1.2 The tick is two-sided, and that has consequences

`C(q) = g₅·q·g₆` is **two-sided**, so it is an **SO(4)** rotation with **two independent
angles**, not an SO(3) rotation with one. Measured: `α = 204°`, `β = 84°` — the sum and
difference of g₅/g₆'s half-angles (144° and 60°), with `α+β = 288 = g₅` and `α−β = 120 = g₆`.

```
Sum_q Re<q, C^k q> / 120  ==  2cos(k*alpha) + 2cos(k*beta)     EXACT, 16 of 16 for k=0..15
k=1 is -phi EXACTLY: (0,-120)/120 = -1*phi, no residue
k=15 = -4 = the antipode, C^15 = -I
```

⇒ **The machine conserves TWO angular momenta, one per invariant 2-plane** — not one 3-vector.
A 3-vector cross product is **not equivariant** under a two-sided map, and testing `r × v`
drifted at 12 of 18 nodes before this was understood.

`ord(C) = 30`, four closed loops of 30, and the step is a **single exact ℤ[φ] value per loop**:

| loop | `Re⟨q,Cq⟩` | | angle |
|---|---|---|---|
| 0 | `(0,−2)` | `−2φ` | 72° |
| 1 | `(−2,0)` | `−2` | 120° |
| 2 | `(2,−2)` | `−2/φ` | 144° |
| 3 | `(0,0)` | `0` | **180°, ORTHOGONAL** |

## 1.3 The codimension ladder

```
codim-2   THE EDGE-LINK    dev_link = 2pi/3 = 120 deg   on ALL 720 edges   <- METRIC / GRAVITY
codim-3   THE VERTEX       link = ICOSAHEDRON, 12 neighbours               <- MATTER
          V - E + F - C = 120 - 720 + 1200 - 600 = 0 = chi(S^3)
group sector  THE TRIANGLE  dev_tri = 2pi/5 = 72 deg    on ALL 7,200 oriented
```

The **proper** holonomy telescopes to the identity (flat — teleparallel). The native object is
the **index-ordered** edge-transport product `P = q(v₀,v₁)q(v₁,v₂)···`, whose real part is a
2I invariant: `Re(P) = φ/2` on every triangle, `Re(P) = −1/2` on every edge-link.

**Shell descent on all 720 edge-links:** `φ/2 → 1/2 → 1/(2φ) → 0 → −1/2`, with **every
consecutive chord exactly `1/φ`** (2,880 of 2,880) — five 36° arcs walked against a 120°
geodesic, path excess exactly 60°.

The two sectors **never unify**: `⟨g₅,g₃⟩ = 2I`, ratio 3:5.

## 1.4 The inverse-square law is native

`K = ¼|[X,Y]|²` is Milnor's sectional curvature on a bi-invariant metric — and a sectional
curvature **is** `1/R²`. `[i,j] = 2k ⇒ ¼·4 = 1 =` unit S³ curvature, verified.

**Three curves, exact in ℤ[φ]:**

| curve | `K` | count | `R² = 1/K` | `\|[X,Y]\|²` |
|---|---|---|---|---|
| A | 0.345491503 | 30 | **`4φ/√5`** | `(768, −256)` |
| B | 0.800000000 | 60 | **`5/4`** | `(512, −256)` |
| C | 0.888888889 | 30 | **`9/8`** | `(512, 0)` |

Curve A's `R²` carries the **F12 tick eigenvalue `4φ`** directly.

**The radial law:** `K(r) = K_native · φ^(−2m)` with `|r| = R_native · φ^m`. Verified in
**exact integer arithmetic**: `φ^(−2m)·φ^(+2m) == (1,0)` for m = 1..24, integers up to
7,778,742,049, **no float anywhere**. The limbs are consecutive Fibonacci — `(2,−1)`, `(5,−3)`,
`(13,−8)`, `(34,−21)`, `(89,−55)`… ⇒ **`1/r²` is an exponent negate-and-double: two adds.**

## 1.5 G and M are both derived

```
G <- G_nat = kappa/gap = (pi/3)^2 / (1/(2*phi^2)) = 2*phi^2*pi^2/9 = 5.741991062
     the gap 1/(2*phi^2) was derived independently from the document's two expressions
     for G_nat BEFORE reading R15, and R15 states it.

M <- F15 mass law:  m_d = sqrt|lambda_d * lambda_d^galois|,
     lambda_d = 12*sin(d*pi/5)/(d*sin(pi/5))
       d=1   lambda = 12        m = 12
       d=3   lambda = 4*phi     m = 4      sqrt|4phi * -4/phi| = sqrt(16) = 4  EXACTLY
       d=3'  lambda = -4/phi    m = 4
       d=5   chi_5 = 1.2e-16    m = 0      MASSLESS, forced not imposed
     SPECTRUM {12, 4, 4, 0} -- INTEGER and phi-FREE.
```

`φ` **cancels** in the mass channel (Galois-invariant) and **survives** in amplification as
`−φ²` (Galois-covariant). One eigenvalue pair, two channels.

**The kernel identity**, measured on the 12-regular adjacency of the 120: **rank 95, nullity
25**, exactly the doc's "walk rank 95 = 120 − 25". The spectrum is
`12×1 · 6φ×4 · 4φ×9 · 3×16 · 0×25 · −2×36 · −4/φ×9 · −3×16 · −3.708×4`, with `6φ = 9.708204`
appearing as the **F12 transport register**.

⇒ **The only external quantity is the unit of length.** One calibration, not a force constant.

---

# 2. WHY THIS IS A FOUNDATION FOR TELEMETRY AND GUIDANCE

| guidance need | native form | measured |
|---|---|---|
| attitude / phase | a 600-cell label | returns **120/120** after 30 ticks |
| plane change | a relabel | 0 LUT |
| range | two ℤ[φ] limbs | **0.0024%** at 8-bit, **0.00011%** at 20-bit |
| range-rate (Doppler) | `(r·v)/\|r\|`, inner product + exponent negate | exact **33/33** |
| Δv burn | exponent step | **150/150** land on-lattice |
| orbit determination | Gauss-Newton normal equations | **EXACTLY 0** residual at cond 4.09e9 |
| secular precession | fractional carry accumulator | **one add per revolution** |
| long-arc stability | group closure, not integration | **zero** secular drift |

**Pointing resolution comes from non-adjacent node selection, not a single label.** Searched
**all 8,214,570** four-node bases: **1,838,970 (22.39%) are degenerate**. The 600-cell contains
**exactly-orthonormal 4-frames** (`cond = 1.000000`): `(26,60,76,118)`, `(15,22,88,99)`,
`(68,76,95,116)`, `(64,85,89,114)`, `(29,34,54,113)`. Best measured pointing: **0.0465° = 167
arcsec** at limb bound 1024, against 20.60° for a single nearest label — **443× better.**

---

# 3. THE ENGINES

## 3.1 `orbit_engine.sv` — angle, radius, and the native force

The tick as a **fixed wire list** (the 120-permutation from the CO's codebook), plus
`fib_lane_shift` for the radius, plus the force as a **2-bit class function**.

```
FORCE_EN=1   LUT 1,379   FF 1,281   DSP 0   BRAM 0   SRL 0   CARRY 10   469.704 MHz
FORCE_EN=0   LUT 1,326   FF 1,281   DSP 0   BRAM 0   SRL 0   CARRY  4   469.704 MHz
             the ENTIRE force field is +53 LUT and ZERO timing cost
```

In hardware: 30 distinct labels, closed, **200 further revolutions (6,000 ticks) all closed
with zero drift**, radius reversible while the angle ticks, `tick_en` low freezes the angle.

**The radial budget is CELL COUNT, not limb width.** `NC=30` gives `φ²⁹ = 1,149,851×` dynamic
range; the head **freezes** at `len == NC` and `ovf` never fires at W=32. The matched width is
**W=21** (the seed is 2, so the head carries `2·F_k`, not `F_k`).

## 3.2 `perturb_unit.sv` — secular perturbations as carry accumulators

```
LUT 294   FF 177   DSP 0   BRAM 0   SRL 0   CARRY 42   570.451 MHz
```

Three channels — nodal regression, apsidal rotation, radial decay. **Rounding per revolution
fails** (J2 regression is 0.013–0.322°/rev against a 1/3° tick, so every orbit class is
sub-tick; rounding gives 3.7–100% error). **Accumulating and letting it carry** — which is
what `1080 = 180×3×2 BY CARRY` means — tracks it to ~1e-5 ticks over 1,000 revolutions.

## 3.3 The weld, and `weld_diff.sv`

`Re⟨Cq, C⁻¹q⟩` is **constant across all 30 nodes of each loop**: `+2`, `0` (orthogonal),
`−2/φ`, `−2φ` — four literals for the whole carrier. Controlled: **0 of 300** random
permutations of the same cycle type are constant.

⛔ `weld_cert.sv` (inner-product form) was **wrong twice**: synth-illegal at **23 DSP48E2**,
and the inner product **aliases** — value 60 for 108 at node 0 gives the identical meeting.
`weld_diff.sv` tests the **difference** instead: exact, strictly stronger, **55 LUT, 0 DSP,
1.069 ns** — 12× faster and 8× shallower.

## 3.4 Full stack

```
orbit_engine  1,379 LUT  1,281 FF  469.704 MHz
perturb_unit    294 LUT    177 FF  570.451 MHz
       total  1,673 LUT  1,458 FF  = 1.43% of the KV260's LUTs
              0 DSP  ·  0 BRAM  ·  0 SRL      (DSP cross-checked on every build)
```

---

# 4. RESULTS, WITH COMPARISONS

## 4.1 Speed

| method | per orbit | force model |
|---|---|---|
| **this engine** | **63.87 ns** | native (secular) |
| two-body Kepler, analytic | 1.4704 µs | none |
| Kepler + secular J2 (SGP4-class) | 2.1476 µs | secular J2 |
| Cowell RK4 +J2, 1000 steps | 34,590.98 µs | full J2 |

**23× analytic Kepler · 34× SGP4-class · ~542,000× Cowell RK4.**
⚠ My references are **Python**; an optimised C SGP4 is ~3–5× faster, so against production
SGP4 the honest multiple is **7–10×**, not 34×.

## 4.2 The inverse-square law against Newton

One length calibration. `G` and `M` derived, not fitted.

```
  m        r (km)   NATIVE a (km/s^2)      Newton a      rel diff   exact limbs
  0       7,000.0  8.134702893878e-03  8.134702894e-03  2.13e-16   (1, 0)
  2      18,326.2  1.186837157360e-03  1.186837157e-03  9.14e-16   (5, -3)
  4      47,978.7  1.731572076406e-04  1.731572076e-04  3.04e-14   (34, -21)
  6     125,609.9  2.526329612439e-05  2.526329612e-05  2.52e-12   (233, -144)
 12   2,253,978.3  7.845822060679e-08  7.845819809e-08  2.87e-07   (75025, -46368)
```

**One calibration reproduces Newtonian gravity from 7,000 km to 2.25 million km — 322× in
radius — from integer Fibonacci limbs alone.** The growing error at high `m` is float
cancellation in the *evaluation*, not the law; the limbs are exact, verified to m=24.

## 4.3 Drift — the structural difference

```
                   1 orbit      10        100       1000
Cowell |dE/E|    1.283e-10  1.298e-08  1.226e-06  5.759e-06
Cowell |dL/L|    8.694e-13  8.686e-12  8.686e-11  8.686e-10
OURS, angular    0 EXACT    0 EXACT    0 EXACT    0 EXACT

ERROR GROWTH EXPONENT:   OURS  N^1.000      COWELL  N^1.551
at 1e6 revolutions: a factor of 2,015 between them
RELATIVE drift is CONSTANT in N -- LEO ISS 2.923e-08 at N=10 AND at N=1,000,000
```

**Ours grows linearly from one load-time quantisation; Cowell grows superlinearly from
per-step truncation.** Our relative error is **flat**, Cowell's **degrades** — so the advantage
grows with every revolution.

## 4.4 Accuracy is a width choice

| FW | adder | residue/rev | drift @1e6 revs | arcsec |
|---|---|---|---|---|
| 24 | 42 | 2.820e-08 | 2.820e-02 | 33.84 |
| 32 | 50 | 2.416e-11 | 2.416e-05 | 0.029 |
| 48 | 66 | 1.110e-16 | 1.110e-10 | 1.33e-07 |
| **56** | **74** | **0.000e+00** | **0.000e+00** | **0.000** |

**At FW=56 the rate is exactly representable and the drift is literally zero.** One adder,
74 bits. Linear LUT, exponential accuracy — the residue halves per bit. An integrator trades
accuracy against step size (which costs time); this trades it against **width** (which costs
LUTs once).

## 4.5 Range and pointing

```
limbs   half-gap   LEO 400km    GEO 35786    Moon 384400
    8   0.40653%    1.6261 km   145.481 km    1562.70 km
   12   0.03643%    0.1457 km    13.037 km     140.04 km
   16   0.00204%    0.0082 km     0.731 km       7.85 km
   20   0.00011%    0.0005 km     0.041 km       0.44 km
```

At 20-bit limbs: **0.5 m at LEO, 41 m at GEO, 440 m at the Moon.** Pointing **167 arcsec** from
an orthonormal 4-frame.

---

# 5. CONCLUSION

**What is established.** The icosian lattice supplies, natively and exactly: the inverse-square
law as a **commutator** (`K = ¼|[X,Y]|² = 1/R²`), three native radial curves
(`4φ/√5`, `5/4`, `9/8`), the radial dependence as an **exact Fibonacci exponent shift**, the
coupling `G_nat = 2φ²π²/9`, and an **integer mass spectrum** `{12,4,4,0}`. Propagation is a
**permutation**, so the angular axis has **zero secular drift** — not small, zero — at 1, 200
(in RTL) and 1,000 revolutions. Secular perturbations are **one add per revolution**. The whole
stack is **1,673 LUT, 0 DSP, 0 BRAM** at 469–570 MHz: **1.43% of a KV260.**

**What is not.** **Only secular perturbations are handled.** Short-period J2, drag varying with
density along the orbit, third-body with a moving perturber, SRP with eclipse — all
state-dependent, all need per-step evaluation, **none implemented.** The deficit field is a
**contact term**: an angular injection perturbs the 30 edges touching the source and **exactly
zero** beyond, so it has no range and cannot by itself produce an action-at-a-distance force.
**Nothing has been placed, routed, or run on silicon** — every number here is OOC synthesis or
host measurement. And the "Cowell would need 6.9 hours" figure is an **extrapolation** from an
`N^1.551` fit, not a measured run.

**The honest shape of it:** this is an exact, drift-free, extremely cheap engine for
**conservative two-body motion plus secular perturbations**, with accuracy set by register
width rather than step size. That is a strong position for long-arc ephemeris, station-keeping
deadbands, phase and plane targeting, and OD normal equations. It is **not yet** a
general-purpose perturbed propagator, and the gap is physics coverage, not speed.
