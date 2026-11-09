# DERIVATIONS — the native orbit model, from first principles

`090131Z NOV 26`, written so the CO can step back from any step without re-deriving it.

**How to read this.** Every section says what it is:
- **DERIVED** — algebra, reproducible with pen and paper from the line above it.
- **MEASURED** — a number from a run, with the script that produces it.
- **ASSUMED** — an external input. Named, never hidden.
- **RETRACTED** — I claimed it and it was wrong. Left in, with the reason.

⛔ **Nothing here is validated against flight data.** It is validated against closed-form
Kepler, against numerical integration, and at four points against published external numbers
(Hohmann's transfer, the critical inclination, Jupiter's GM, the J2 value).

---

## 0. The arithmetic: ℤ[φ] and why there are no floats

**DERIVED.** φ = (1+√5)/2 satisfies **φ² = φ + 1**. So every element of ℤ[φ] is `a + bφ` with
`a, b ∈ ℤ`, and the product closes without leaving the ring:

```
(a + bφ)(c + dφ) = ac + (ad + bc)φ + bd·φ²
                 = ac + (ad + bc)φ + bd(φ + 1)
                 = (ac + bd) + (ad + bc + bd)φ
```

That is the whole multiply: **3 integer multiplies and 3 adds**, no irrational ever formed.
`plate1/zphi.py:zmul` is this line; `rtl/golden_mul.sv` is this line in hardware.

⛔ **`a + bφ` is NEVER formed in the datapath.** M54 proved why by accident: a print of
`a + b·φ` in float read `0.000e+00` at ladder rung 46 where the true value was ~1e-10 —
catastrophic cancellation. The limbs were exact; the *display* was not. **Carry the pair,
collapse it only at the very last step, in the host, for comparison.**

Quaternions over ℤ[φ] are stored as **numerators over 2**: the component is `(a + bφ)/2`.
So the real unit 1 is the limb pair `(2, 0)`.
⚠ **This convention bit me this watch** — I built basis vectors as `(1,0)`, which is ½, and
`qmul`'s exact-halving assertion fired. Read `zphi.py:QONE` before writing a test.

---

## 1. The carrier: the 600-cell / binary icosahedral group 2I

**MEASURED** (`plate1/plate.py` self-test, runs on import, all green):
- **120 unit icosians**, all with `|q| = 1` exactly in ℤ[φ].
- Element orders `{1:1, 2:1, 3:20, 4:30, 5:24, 6:20, 10:24}`.
- Every vertex has **degree 12** — the 600-cell's edge graph, inner product `φ/2`.
- Latitude shells by the `w` limb: `30` nodes at `w = 0` (the equator/belt), `12` at `w = ±φ/2`,
  `20` at `w = ±1/2`, `12` at `w = ±1/(2φ)`, and the two poles `±1`.

⛔ **`plate1/plate.py`'s `tofloat` carries φ to 7 digits only** (`0.809017`). That makes
`|g₅| = 1.000000006`, `det C = 1.00000005`, and orthogonality fail at 2.5e-8. **It is a display
helper, not an instrument.** For geometry compute `(a + bφ)/2` with φ in full double precision.
⚠ I spent a measurement blaming the math for my own 7-digit φ this watch.

---

## 2. The tick, and the two angles it actually carries

**DEFINITION.** The tick is the **two-sided** map

```
C(q) = g₅ · q · g₆
```

with `g₅` = node 1 and `g₆` = node 87 in the canonical ordering.

**MEASURED** (`plate.py` self-test):

| | |
|---|---|
| `C` as a permutation of the 120 | order **30**, 4 cycles of 30 |
| `C¹⁵` | the **antipodal map**, 120/120, with **0 fixed points** |
| `C³⁰` | identity, 120/120 |
| left only, `g₅·q` | order **5**, 24 cycles of 5 |
| right only, `q·g₆` | order **6**, 20 cycles of 6 |
| tick image is a graph neighbour | **0 / 120** — the tick is *not* a small step on the 600-cell |

Negative controls in the same run: `g₆·q·g₅` behaves like `C`; `g₅·q·g₅` has order 5 and is
*not* antipodal at 15; `g₆·q·g₆` has order 3; a planted swap of two images destroys the order.

### 2.1 The half-angles — and a correction to my own record

**DERIVED.** A unit quaternion `u` with `Re(u) = cos(α)` acting by conjugation rotates 3-space by
`2α`. Acting by one-sided multiplication on 4-space it rotates by `α` in two planes.

**MEASURED, with φ in full precision:**
```
Re(g₅) = −0.809017 = −φ/2   ⇒  half-angle 144.000000000000°  ⇒  rotation 288°
Re(g₆) = +0.5               ⇒  half-angle  60.000000000000°  ⇒  rotation 120°
```
⛔ **`g₅` IS 288°, NOT 72°.** Its rotation *order* is 5 because `288 × 5 = 1440 = 4 × 360`.
My memory entry `the-step-angles-are-72-120-144-180-not-108-90` says *"`g5` carries 288° and
`g6` carries 120° in their own right"* — correct, and **I predicted 72 this watch and read past
my own note.** The error was productive only because it was checked.

### 2.2 The double rotation — the central new result

**DERIVED.** For `a = exp(α û)` and `b = exp(β v̂)`, the map `q ↦ a·q·b` is an SO(4) **double
rotation**: it fixes two orthogonal 2-planes and rotates them by **α + β** and **α − β**.

With `α = 144°` and `β = 60°`:
```
θ_A = α − β =  84°
θ_B = α + β = 204°
```

**MEASURED** — signed eigen-angles of the 4×4 matrix of `C`, built column by column from the
real `qmul`: `{−156°, −84°, +84°, +156°}`, exactly (`det = 1.000000000000000`,
`|CᵀC − I| = 8.3e-17`). The `156` is `204` folded, because an eigen-angle is read modulo
reflection: `360 − 204 = 156`. **Both predicted angles confirmed to 7 decimals.**

### 2.3 The 12° grid, the strides, and the clock schedule

**DERIVED.** `84 = 12 × 7` and `204 = 12 × 17`, and `12° = 360/30`. So **both planes advance by
an integer number of steps on a 30-point uniform circle**, with strides 7 and 17.

```
gcd(7, 30) = 1        gcd(17, 30) = 1
```

⇒ **each plane's orbit visits all 30 phases of the 12° grid**, in a permuted order.

**MEASURED, both planes:** out-of-plane leakage `< 7e-16`; a single exact step value per plane
(`276° = −84°`, and `204°`); radius spread `< 1.6e-15`; closes at `k = 30` to `1.6e-15`; at
`k = 15` the point is the **antipode** (distance exactly 2.0); all **30 of 30** distinct phases
visited, every one a multiple of 12°.

**DERIVED — the clock schedule.** To reach phase `12m°`, invert the stride mod 30:
```
plane A:  k = 7⁻¹ · m  = 13m  mod 30      (7 × 13 = 91 ≡ 1)
plane B:  k = 17⁻¹ · m = 23m  mod 30      (17 × 23 = 391 ≡ 1)
```
**MEASURED:** both inverses verified.

⇒⇒ **THE LATTICE'S ORBITAL RESOLUTION IS 30 PHASES PER REVOLUTION, 12° OF λ, EXACTLY AND
FOREVER.** The phase never drifts and the orbit closes exactly. The *offset* of the grid is set
by the seed's own phase, so any one 30-point grid can be hit; **no finer grid exists on this
carrier.** That is a hard architectural limit and it is stated, not worked around.

### 2.4 Why 15 and not 30 is the physical period

**DERIVED.** `C¹⁵ = −I` on 4-space. For a *rotation* of 3-space, `q` and `−q` are the same
rotation, so the physical period is **15**; the 30 is the **spinor double cover**.
M72 reinterpreted M61 on exactly this point: 15 *is* the physical period, so a physical
observable must have period 15, and a readout showing period 30 is seeing the non-physical
spinor sign.

---

## 3. The pair form

### 3.1 From the Kepler ellipse

**DERIVED.** In the perifocal frame with the focus at the origin and `E` the eccentric anomaly,
```
r(E) = ( a(cos E − e),  a√(1−e²) sin E )
|r|  = a(1 − e cos E)
```
Write `s = √(1−e²)`, `A = (1+s)/2`, `B = (1−s)/2`, and `z = x + iy`. Then
```
z(E) = a[ A e^(iE) + B e^(−iE) − e ]
```
**Check, by hand:** `A + B = 1` and `A − B = s`, so the real part is `a(cos E − e)` ✓ and the
imaginary part is `a·s·sin E` ✓.

⇒ **An orbit is two counter-rotating circular arms plus a constant focus offset.** The up arm
carries amplitude `A`, the down arm `B`, and the offset is `−e`.

### 3.2 The identity that makes it cheap

**DERIVED** (M50):
```
A·u + B·d = ((1+s)/2)u + ((1−s)/2)d = ½[ (u + d) + s(u − d) ]
```
⇒ **the SUM arm has coefficient exactly 1 — free — and all the eccentricity rides on ONE
constant `s` multiplying ONE arm.** `rtl/zint/zpairform.sv` is this line as a netlist.

⛔ **RETRACTED (M50):** I had claimed "the s-form beats the (A,B) form 8 of 8, up to
19,601,234×." That alternative violated `A + B = 1`, which no competent implementation would.
Enforced, **the two forms are algebraically identical (0.000e+00)**. I caught it because the same
number `8.491930e+01` appeared at two different eccentricities.

### 3.3 The regular form — killing the ω pole

**DERIVED** (M45). Writing `ε = e·e^(iω̄) = k + ih` and `λ = ω̄ + E`:
```
z = a[ ((1+s)/2) e^(iλ) + (ε²/(2(1+s))) e^(−iλ) − ε ]
```
The down arm's amplitude is **`ε²/(2(1+s))`, not `(1−s)/2`**, and the two agree because
```
(1 − s)(1 + s) = 1 − s² = e² = |ε|²
```
⇒ **`B = (1−s)/2 = ε²/(2(1+s))`, so there is no pole: `ω` never appears alone, only inside `ε`.**
At `e = 0` the down arm's amplitude is `0`, not `0/0`.

**MEASURED:** the naive form's conditioning at `e → 0` goes `9.2773e+06` → **`9.2780e+02`,
flat 1.1833× over three decades**; peak error 443 mm → 0.22 mm.

⛔ **RETRACTED (M45):** M42/M44's apse "proof" — a clean `1/4` — was **two independent errors
multiplying**: `0.4930 / 1.9893 = 0.248`. My textbook reference was 2× truth, *and* `dω/dt` is
not defined at `e = 0.001` because the e-vector winds once per orbit (`|δe| = 3.37e-03` vs
`e = 1e-03`). ⇒ **A suspiciously clean ratio can be two mistakes agreeing.** Gate on
`|δx| ≪ x`, never on an absolute number.

### 3.4 The plane — killing the Ω pole the same way

**DERIVED** (M48). `Ω` is undefined at `i = 0` for the same reason `ω` is undefined at `e = 0`:
an *angle* goes undefined where the *vector* it describes degenerates to zero. Use the
Rodrigues/Gibbs vector:
```
g = tan(i/2) · n̂,     n̂ = ẑ × ĥ / |ẑ × ĥ|     (so g lies in the xy-plane: g = (ix, iy, 0))
M(g) = I + 2(G + G²)/(1 + |g|²),               G = skew(g)
```
**MEASURED:** `M(0) = I` to **0.000e+00** — `i = 0` is the *origin* of the parameter space, not
a special case. Nodal rate 0.9987 vs truth, resolution-independent to 6 digits, 1.4e-06 vs the
closed form.

⇒⇒ **ORIENTATION AND SHAPE ARE THE SAME KIND OF OBJECT:** a vector degenerating to zero, not an
angle going undefined. One fix, applied twice.

### 3.5 The clock

**DERIVED.** Kepler's equation is `M = E − e sin E` with `M = n(t − t₀)`, `n = √(μ/a³)`.
In the regular variable `λ = ω̄ + E`, substitute `E = λ − ω̄`:
```
e sin E = e sin(λ − ω̄) = e(sin λ cos ω̄ − cos λ sin ω̄) = k sin λ − h cos λ
```
⇒ **the regular Kepler equation, with no `ω` in it:**
```
λ − (k sin λ − h cos λ) = n(t − t₀) + [λ₀ − (k sin λ₀ − h cos λ₀)]
```
Its derivative is `ρ = 1 − (k cos λ + h sin λ)`, which is also the radius factor `r/a`.
Newton's step is therefore `δλ = f/ρ` — **the same quantity serves as the Jacobian and the
radius.**

⛔ **FOUR CLOCK ERRORS IN ONE WATCH, all mine.** `n·t` is the **MEAN** longitude; `λ` is the
**ECCENTRIC** longitude. Using one for the other cost **66,365.9 m** of along-track (M64). Then
I "fixed" it by sampling at **half-integer** revolutions, which are **equally degenerate**
(`sin λ = 0` at both integer and half-integer revs, so `λ ≡ n·t` there). Exposed by three
*byte-identical* errors across a 66 km change. ⇒ **Suspicious arithmetic is my most reliable
instrument.**
⚠ And `rv_to_native` returns `λ` wrapped by `atan2` while `M₀ + n·dt` grows monotonically, so the
clock residual must be compared **mod 2π**. An unwrapped comparison reads exactly `6.283` rad.

---

## 4. The variational equations

**DERIVED.** With `dt = (ρ/n) dλ` from §3.5, the operator transforms as `d/dt = (n/ρ) d/dλ`, so
```
d²/dt² = (n²/ρ²) d²/dλ² − (n²/ρ³)(dρ/dλ) d/dλ
```
Setting `d²δr/dt² = ∂g/∂r · δr + a_pert` and solving for the λ-derivatives:
```
δr'' = (ρ'/ρ) δr' + (ρ²/n²)[ ∂g/∂r · δr + a_pert ],    ρ' = k sin λ − h cos λ
```
with the point-mass gradient
```
∂g/∂r · δr = −μ δr/|r|³ + 3μ r (r·δr)/|r|⁵
```
`tg_pair_inclined.py:integrate6` is this; `mars/native_pert.py:integrate6_pert` is this with a
time-dependent `a_pert` and a non-zero clock origin.

### 4.1 The velocity partials — and the term I dropped

**DERIVED.** `V = (n/ρ) ∂z/∂λ`, and **both `n` and `ρ` depend on the parameters**:
```
∂V/∂p = −(n/ρ²)(∂ρ/∂p) Z_λ + (n/ρ) ∂Z_λ/∂p ,     Z_λ = ∂z/∂λ
∂V/∂a  additionally carries  (−3n/2a)/ρ · Z_λ      from ∂n/∂a
```
⛔ **I had only `(n/ρ)·∂b/∂λ` and dropped every term where the coefficient varies (M46).**
Perturbing `a` changes **the clock rate**, not just the shape. Apse rate went
`−0.2354 → 1.0008`. ⇒ **Twice now, the clock is the thing I failed to differentiate.**

### 4.2 The expansion parameter

**DERIVED.** First-order perturbation theory's small parameter is the **force ratio**
`η = |a_pert| / |a_sun|`, so the neglected second-order term is `O(η)` *relative to* the
first-order deviation.

**MEASURED (M74), and this is the decisive form of the test** — halve the perturbing masses:

| GM scale | deviation | residual | resid/dev | ratio |
|---|---|---|---|---|
| 1.000 | 38,706.160 km | 3.048645 km | 7.876382e-05 | — |
| 0.500 | 19,353.035 | 0.762162 | 3.938204e-05 | **2.0000** |
| 0.250 | 9,676.506 | 0.190544 | 1.969140e-05 | **2.0000** |
| 0.125 | 4,838.250 | 0.047633 | 9.845088e-06 | **2.0001** |

⛔ **I first gated this on `(δr/r)²` — the POSITION ratio — and it failed 2492×.** The force
ratio `7.819e-05` was **already printed in my own output one measurement earlier.**
⇒ **A scaling EXPONENT is the cheapest honest test of an interpretation**, and a halving law
beats a scale-match because a scale-match can be a coincidence.

---

## 5. The two-spin dictionary

**DERIVED.** Bound Kepler motion has symmetry group SO(4), and `so(4) = su(2)_L ⊕ su(2)_R`. The
two generators are built from the angular momentum `L` and the Laplace–Runge–Lenz vector
```
A = ((v² − μ/|r|) r − (r·v) v)/μ ,     D = A·√(μa) ,     J± = (L ± D)/2
```

**MEASURED over 1408 states (M73) and again on the Mars arc (M74):**

| identity | residual | meaning |
|---|---|---|
| `J₊ + J₋ = L` | 9.644e-17 | the **orbit PLANE** is the spin SUM |
| `J₊ − J₋ = D` | 4.636e-16 | the **APSE LINE** is the spin DIFFERENCE |
| `angle(J₊, J₋) = 2 arcsin e` | ≤ 8.0e-12 deg | the **ECCENTRICITY** is the opening angle |
| `\|J₊\| = \|J₋\| = √(μa)/2` | 7.066e-16 | the **SCALE** |

On the Mars transfer at `e = 0.207` — 200× from where it was validated — the angle identity holds
to **7.11e-14 deg**, and both spins are constants of motion to **8.7e-16**.

⛔ **The common magnitude is THE SCALE, not "the energy."** The CO caught that creep in flight.
Its native home is the **φ-exponent lane** (`m → −m` is an exponent *add*); `a` enters as a
φ-exponent, **never as an energy**. `μ` as a body calibration is fine (F17/M39); the word was the
error.

⚑ **Why this matters for the carrier:** registration on the lattice is left-multiplication
`L(g) ∈ SO(4)` (corpus theorem R3, in 171 files), and SO(4) is *also* the bound-Kepler symmetry
group. The corpus contains `Runge` in **zero** files. **The group was already there; the physics
name was not.**

---

## 6. The lattice realisation — where the math meets the carrier

This is §2 and §3 joined, and it is the part that was open until this watch.

### 6.1 The exact halving holds for VERTICES, not for arbitrary ℤ[φ] points

**DERIVED.** `C` is linear over the ℤ[φ]-module, so `C(Σ cᵢvᵢ) = Σ cᵢ C(vᵢ)`
(**MEASURED**, M55: 9600/9600 integer, 6000/6000 ℤ[φ]). But the *implementation* is
```
C(v) = (M · v) >> 1
```
with `M` an 8×8 integer matrix whose every entry is a power of 2 (**MEASURED** census
`{−2:2, −1:16, 0:38, 1:8}`, and `M` reproduces the real `qmul` on **120/120** vertices).

⛔ **The `>> 1` is exact only when `M·v` is componentwise even, which holds for lattice vertices
and fails for a general ℤ[φ] vector.** **MEASURED this watch:** a 13-bit fixed-point seed fires
the assertion on the first tick. `ztick8.sv` already carries a sticky `exact_fail` bit for
precisely this, and `zhalf` asserts it in the host.

⇒ **The state space is DISCRETE. A "perturbation" is a DIFFERENT VERTEX, not a small number.**
⇒ **The seed must be a vertex** — which is why `zpairform.sv`'s seed port is `LW = 3` bits.

### 6.2 No vertex lies in an invariant plane, and that is a field-theoretic fact

**DERIVED.** The invariant planes' eigenvalues are primitive 30th roots of unity, so the real
eigenspaces live in `ℚ(cos 12°)`, which is **degree 4** over `ℚ`. But
`ℤ[φ] = ℤ[2cos 36°]` is **degree 2**. `cos 12° ∉ ℚ(φ)`.

⇒ **No ℤ[φ] point — vertex or not — lies exactly in an invariant plane.**
**MEASURED:** the best of all 120 vertices has an out-of-plane fraction of **0.3204**; the best
*fixed-point* ℤ[φ] seed leaks `1.84e-04` at 3 bits, falling geometrically to `5.10e-15` at
20 bits (0.287 m at 10 bits on a 7000 km orbit, 6 mm at 13).

### 6.3 Therefore the irrational constants live at the READOUT

This is forced by 6.1 and 6.2 together, and it is consistent with every standing result:
**the tick is wires; everything that costs is the readout** (M52).

```
seed (a VERTEX, 3-bit limbs)
   │
   ├── up arm:   C^k   = ztick8.sv       exact, 18 adds, 0 multiplies, limbs stay in [−2,2]
   └── down arm: C^−k  = ztick8_inv.sv   conj(g₅)·q·conj(g₆), identical entry census
   │
   ├── sum  = up + d                     coefficient exactly 1 — FREE
   └── diff = up − d                     carries s, ONE literal
   │
num = (sum << Ws) + s·diff               zpairform.sv, golden_mul_cp ×4
   │
project onto plane A with ℤ[φ] literals  ← the irrational step, as fixed-point constants
   │
subtract ε = e·e^(iω̄)
   │
|z| — and |z|² needs NO square root: the norm's exponent arrives doubled
```

**MEASURED, full integer ℤ[φ] arithmetic end to end, nothing in float until the comparison** —
worst radius error over all 30 phases, against closed-form `a(1 − e cos E)`, on a 7000 km orbit:

| e | Ws=10, WP=10 | Ws=14, WP=14 | Ws=18, WP=18 |
|---|---|---|---|
| 0.001 | 0.820 m | 0.0019 m | 0.0000 m |
| 0.010 | 0.738 m | 0.0019 m | 0.0000 m |
| 0.100 | 0.398 m | 0.0055 m | 0.0000 m |
| 0.200 | 0.508 m | 0.0034 m | 0.0000 m |

With **exact** `s` and **exact** projection the pair form is exact to **8.98e-16** ⇒ **every
residual metre is QUANTISATION, not the plane-B residue.** M56's measured physics floor is
~1,016 m of theory error, so **Ws = WP = 10 sits 1,240× under the floor.**

**NEGATIVE CONTROL:** a 1-LSB bump in one projection literal reads **289.55 m** against a clean
0.0055 m — **52,947× worse.** The gate can fire.

⛔ **RETRACTED, same watch:** my first version of this table said "proj bits 16" while the
projection was being done **in float** — I built the literals into `PC`, computed `cc`, and never
used it. Dead code with a `*0` in it. **The label claimed a quantisation the arithmetic had not
applied.** Caught by reading my own loop, not by any gate.

### 6.4 What the carrier does and does not give

| | |
|---|---|
| **phase** | **EXACT.** 30 per revolution, 12° apart, closes exactly, never drifts. |
| **phase resolution** | **HARD LIMIT: 12° of λ.** No finer grid exists on this carrier. |
| **grid offset** | free — set by the seed's own plane phase. |
| **shape (`s`)** | quantised, one ℤ[φ] literal, error measured above. |
| **readout projection** | quantised, 8 ℤ[φ] literals, error measured above. |
| **amplitude `a`** | a φ-exponent (§5), not in the datapath. |

---

## 7. The error budget, and the rule about adding

**MEASURED (M74), on an Earth→Mars intercept:**

| source | size | status |
|---|---|---|
| native Kepler propagation, one clock solve | **0.0045 m** | MEASURED |
| native 1st-order perturbation residual | **3,048.6 m** | MEASURED |
| lattice quantisation at Ws=WP=10 (7000 km orbit) | **0.82 m** | MEASURED |
| omitted physics if perturbations ignored | 3.871e+07 m | MEASURED |
| planetary ephemeris (mean elements, no century rates) | **NOT MEASURED** | **DOMINATES** |

⛔⛔ **THESE ARE NOT SUMMED.** The ephemeris is an **ASSUMED** external input; the others are
properties of the method. Conflating them is the M22 error ("the two things I compared were
actually one") one level out.
⛔ **Dates are epoch-relative days.** The mean elements carry no century rates, so a calendar
date would be a fiction. **"A 2033 launch" would be fabrication.**
⚑ **MEASURED:** 1 km of Mars ephemeris error = 1 km of intercept miss, gain 1.0000–1.0014 across
five perturbed elements. **Unit pass-through — the method adds nothing to it.**

---

## 8. ASSUMED inputs, in one place

| quantity | value | source |
|---|---|---|
| `μ_sun` | 1.32712440018e11 km³/s² | published |
| `μ_earth` | 398600.4418 km³/s² | published |
| `R_E` | 6378.137 km | published |
| `J2` | 1.08262668e-3 | published |
| planetary GMs | Venus/Mars/Jupiter/Saturn | published |
| planetary elements | J2000 **mean**, **no century rates**, typed by hand | published |
| Earth / Mars SOI radii | 924,000 / 577,000 km | published |

**No ephemeris library is installed** (`jplephem`, `spiceypy`, `astropy`, `skyfield`,
`poliastro`, `erfa` all absent), **no `.bsp` is on disk, and I did not fetch one.**
These are external calibration in the F17 class (M39) — the same class as `μ`: the body supplies
the constant, the framework supplies the form.

---

## 9. Open, and honestly open

- **Truth's `da/dt` plateaus at ~1.1e-08** (≈7 cm/rev) instead of vanishing. **Not an alias, not
  RK4 drift — cause UNIDENTIFIED.** "Small enough" is exactly the M46 false pass.
- **The along-track error law is not identified** (~7% off linear). It is the *smallest*
  component (−1893 m vs radial 19606), so least leverage, but it is not closed.
- **The calibration question:** do the lattice's fixed 84°/204° map onto J2's nodal and apsidal
  rates, and at what scale? **UNMEASURED.** Nothing here claims they do.
- **No silicon.** Per standing order. Nothing programmed.
- **Second-order secular rates are not carried** in the derivation. M70 characterised the
  residual with fitted laws and I deliberately did **not** subtract them: *a fit is not a method.*

---

## 10. The gate-writing rule this work produced

Eleven mis-specified gates across these milestones, **one pattern**: *I assert the shape I expect
instead of the property I need.* Before writing a gate, ask:

> **What reading would make this FIRE, and is that the defect I care about?**

The recurring specific failures:
- **wrong denominator** — normalise by **the quantity claimed zero**, never by a nearby
  amplitude (M46: a 550× error read 1.361e-05 and PASSED in two milestones).
- **a control built from the object under test** — projecting a vector onto its own span is a
  tautology; it read `0.000e+00` on a wrong basis.
- **an absolute tolerance where the property is relative** — gate on `|δx| ≪ x`.
- **monotonicity where a plateau is legal** — a quantity at its roundoff floor random-walks.
- **a span containing a known pole** — M67 tested across the critical inclination.
- **a correctness suite is not a relevance gate** — five green checks at 109× wrong.
- **and the positive form:** *run the negative control before a negative leaves my mouth*, and
  *a test that passes before the fix is not a test.*
