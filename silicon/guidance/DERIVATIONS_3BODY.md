# DERIVATIONS — the three-body problem, full path

`090237Z NOV 26`. Companion to `DERIVATIONS.md` (the two-body / native-form path).

**Every step here is checked numerically** by `threebody/verify_3body.py` — **21 gates, rc=0**.
Residuals quoted inline are that script's output, not estimates. Tags as before:
**DERIVED** (pen and paper from the line above) · **MEASURED** · **ASSUMED** · **CITED**
(a theorem I rely on but do not prove here).

⛔ A derivation document that is only prose is an assertion. Each section below re-derives its
step a second, independent way and compares.

---

## 1. The equations of motion

**ASSUMED:** Newtonian gravitation, three point masses, no other forces.

**DERIVED.** With `U = −G Σ_{i<j} m_i m_j / r_ij` and `r_ij = |r_j − r_i|`:

```
  m_i r̈_i  =  −∂U/∂r_i
```

Differentiating `U` with respect to `r_i` picks out the `j ≠ i` terms:

```
                      m_j (r_j − r_i)
  r̈_i  =  G    Σ     ───────────────
               j≠i      |r_j − r_i|³
```

and written out in full:

```
  r̈₁ = G m₂ (r₂ − r₁)/r₁₂³  +  G m₃ (r₃ − r₁)/r₁₃³
  r̈₂ = G m₃ (r₃ − r₂)/r₂₃³  +  G m₁ (r₁ − r₂)/r₁₂³
  r̈₃ = G m₁ (r₁ − r₃)/r₁₃³  +  G m₂ (r₂ − r₃)/r₂₃³
```

**Order: 18 first-order ODEs** — 9 positions, 9 velocities.

---

## 2. The ten classical integrals, each derived

### 2.1 Barycentre (6)

**DERIVED.** Sum `m_i r̈_i` over `i`. The pair `(i,j)` contributes

```
  G m_i m_j (r_j − r_i)/r_ij³  +  G m_j m_i (r_i − r_j)/r_ij³  =  0
```

so every pair cancels and `Σ m_i r̈_i = 0`. Integrating twice:

```
  Σ m_i ṙ_i = const     (3)        Σ m_i r_i = R₀ + V₀ t     (3)
```

**MEASURED:** `|Σ m_i r̈_i| = 7.05e-18`.

### 2.2 Angular momentum (3)

**DERIVED.** `L = Σ m_i (r_i × ṙ_i)`, so

```
  dL/dt = Σ m_i (ṙ_i × ṙ_i)  +  Σ r_i × (m_i r̈_i)  =  Σ r_i × F_i
```

The first sum vanishes termwise. For the pair `(i,j)`, with `c = G m_i m_j / r_ij³`:

```
  c [ r_i × (r_j − r_i) + r_j × (r_i − r_j) ]  =  c [ r_i × r_j + r_j × r_i ]  =  0
```

using `r × r = 0` and antisymmetry. Hence `dL/dt = 0`.

**MEASURED:** `|Σ r_i × m_i r̈_i| = 1.94e-18`.

### 2.3 Energy (1)

**DERIVED.** `E = ½ Σ m_i |ṙ_i|² + U`. Then

```
  d/dt (½ Σ m_i |ṙ_i|²)  =  Σ m_i ṙ_i · r̈_i  =  Σ ṙ_i · F_i  =  −Σ ṙ_i · ∂U/∂r_i  =  −dU/dt
```

because `U` has no explicit time dependence. So `dE/dt = 0`.

**MEASURED:** `d(kinetic)/dt = −0.006035553`, `d(potential)/dt = +0.006035553`,
sum `8.67e-19`.

**Total: 10.** `18 − 10 = 8`; removing the time origin and the node orientation leaves **6**.

### 2.4 There are no more — CITED

- **Bruns (1887):** no further *algebraic* integrals.
- **Poincaré (1890):** no further uniform *analytic* integrals.

⇒ **The three-body problem is non-integrable.** This is the reason M73's dictionary has no
analogue here: `J± = (L ± A√(μa))/2` exists because the **two**-body problem has SO(4) symmetry
and a conserved Laplace–Runge–Lenz vector `A`. Three bodies have `L` and `E` and nothing else —
**no LRL vector, no SO(4), no spin pair, and no amount of precision creates one.**

### 2.5 ⛔ And the integrals are lost at a close encounter — MEASURED, not hidden

The same code and the same step count, two configurations:

| configuration | min separation | momentum | energy | \|L\| |
|---|---|---|---|---|
| chaotic (close encounter) | **5.372e-04** | 5.07e-14 | **8.95e+01** | **2.26e-04** |
| hierarchical (m₃ far out) | 1.0000 | 4.53e-17 | **4.50e-15** | **1.02e-14** |

**Momentum survives the encounter** because it is *linear* in the forces, so only roundoff
enters; energy and `|L|` are quadratic and nonlinear and are destroyed. ⇒ **fixed-step RK4 is
not a valid instrument near a close approach.** That is a property of the three-body problem,
and it is the domain statement, measured: *the integrals hold when the bodies stay apart and
fail when they do not.*

---

## 3. Jacobi coordinates — the perturbed-Kepler form the native method uses

**DERIVED.** Let `M₁₂ = m₁ + m₂`, `β = m₁/M₁₂`, and define

```
  r    =  r₂ − r₁                                    (inner relative vector)
  R₁₂  =  (m₁ r₁ + m₂ r₂)/M₁₂                        (inner barycentre)
  ρ    =  r₃ − R₁₂                                   (outer body from it)
```

Inverting: `r₁ = R₁₂ − (1−β) r`, `r₂ = R₁₂ + β r`, `r₃ = R₁₂ + ρ`. Hence the two substitutions

```
  r₃ − r₁  =  ρ + (1−β) r
  r₃ − r₂  =  ρ −    β  r
```

**MEASURED exact:** `8.33e-17` and `1.11e-16`.

### 3.1 The inner equation

**DERIVED.** Subtract the raw equations for bodies 2 and 1:

```
  r̈ = r̈₂ − r̈₁
    = [ G m₃(r₃−r₂)/r₂₃³ + G m₁(r₁−r₂)/r₁₂³ ] − [ G m₂(r₂−r₁)/r₁₂³ + G m₃(r₃−r₁)/r₁₃³ ]
```

The two `r₁₂` terms combine into `−G(m₁+m₂) r/r³`, and substituting the two identities above:

```
                 G M₁₂ r          ⎡   ρ − βr          ρ + (1−β)r   ⎤
  r̈   =   −  ───────────  +  G m₃ ⎢ ───────────  −  ─────────────  ⎥
                   r³             ⎣  |ρ − βr|³       |ρ+(1−β)r|³   ⎦
          └── pure Kepler ──┘     └──────────── perturbation ──────────┘
```

**MEASURED** against `r̈₂ − r̈₁` computed directly from the raw equations: relative difference
**2.64e-18**.

### 3.2 The outer equation

**DERIVED.** `ρ̈ = r̈₃ − R̈₁₂`. In `m₁r̈₁ + m₂r̈₂` the mutual `r₁₂` terms cancel, leaving

```
  R̈₁₂  =  (G m₃/M₁₂) [ m₁ (ρ+(1−β)r)/|ρ+(1−β)r|³  +  m₂ (ρ−βr)/|ρ−βr|³ ]
```

and `r̈₃ = −G m₁(ρ+(1−β)r)/|·|³ − G m₂(ρ−βr)/|·|³`. Combining:

```
              G(M₁₂ + m₃)  ⎡     ρ + (1−β)r             ρ − βr      ⎤
  ρ̈   =   −   ───────────  ⎢ m₁ ─────────────  +   m₂ ───────────   ⎥
                   M₁₂     ⎣    |ρ+(1−β)r|³           |ρ − βr|³     ⎦
```

**MEASURED** against `r̈₃ − R̈₁₂` direct: relative difference **1.25e-16**.
To leading order in `r/ρ` the bracket is `M₁₂ ρ/ρ³`, recovering `ρ̈ ≈ −G(M₁₂+m₃) ρ/ρ³` — a
Kepler orbit of body 3 about the inner pair's barycentre.

### 3.3 Why this is the whole basis of the native form

**The leading term of §3.1 is a pure Kepler arc**, which the pair form solves *in closed form
with no integration* (`DERIVATIONS.md` §3) — measured error **4.5 mm on 217 million km** (M74).
Everything in the bracket goes into the first-order variational equation (`DERIVATIONS.md` §4).

**The expansion parameter is the force ratio**, not a distance ratio:

```
  η  =  |a_pert| / |a_Kepler|
```

**MEASURED** on the test configuration: `η = 1.585e-02`, and the split
`Kepler + perturbation = full equation` is exact to `1e-14`.
⛔ I first gated M74 on the *position* ratio squared and it failed 2492×. The force ratio was
already in my own output. **A halving law, not a scale match, is what settled it:** halving the
perturbing masses halves `resid/dev` to four digits (2.0000, 2.0000, 2.0001).

---

## 4. The circular restricted problem (CR3BP)

**ASSUMED:** `m₃ → 0` (it does not perturb the primaries), and `m₁, m₂` on a *circular* orbit
of radius `a`. Both are genuine restrictions, named here.

**DERIVED.** Mean motion `n = √(G(m₁+m₂)/a³)`. Work in the frame co-rotating at `ω = n ẑ`, origin
at the barycentre, so the primaries are **fixed** at

```
  x₁ = −a m₂/(m₁+m₂)        x₂ = +a m₁/(m₁+m₂)
```

For a frame rotating at constant `ω`, the inertial acceleration transforms as

```
  a_inertial  =  ẍ  +  2 ω × ẋ  +  ω × (ω × x)
```

With `ω = n ẑ`: `ω × (ω × x) = −n²(x, y, 0)` and `2 ω × ẋ = 2n(−ẏ, ẋ, 0)`. Moving both to the
right-hand side and writing the gravitational part as a gradient gives

```
  ẍ − 2n ẏ  =  ∂Ω/∂x
  ÿ + 2n ẋ  =  ∂Ω/∂y
  z̈         =  ∂Ω/∂z

  Ω  =  ½ n²(x² + y²)   +   G m₁/r₁  +  G m₂/r₂
        └ centrifugal ┘     └──── gravitational ────┘
```

`Ω` is the **effective potential**. Coriolis has no potential and does not appear in it — §4.2
is why that is harmless.

**MEASURED, two independent checks:**
- analytic `∇Ω` vs a numerical derivative: relative **1.51e-09** (central difference, `h=1e-7`);
- **the rotating-frame equations integrated for 3 time units, rotated back, against a fully
  inertial integration with the primaries moving on their circle: relative difference 4.43e-12.**
  That second one is the real test — it proves the frame transformation, not just the algebra.

### 4.1 Dimensionless form

With `G(m₁+m₂) = 1`, `a = 1`, `n = 1`, `μ = m₂/(m₁+m₂)`:

```
  Ω  =  ½(x² + y²)  +  (1−μ)/r₁  +  μ/r₂
  r₁ =  √((x+μ)²   + y² + z²)
  r₂ =  √((x−1+μ)² + y² + z²)
```

### 4.2 The Jacobi integral — the one surviving integral

**DERIVED.** Dot the three equations with `(ẋ, ẏ, ż)`. The Coriolis contribution is

```
  ẋ(−2n ẏ)  +  ẏ(+2n ẋ)  =  0        exactly
```

— **the Coriolis force is orthogonal to the velocity, so it does no work.** That is the whole
trick. What remains is

```
  ẋẍ + ẏÿ + żz̈  =  ∇Ω · ẋ        ⟺        ½ d(v²)/dt  =  dΩ/dt
```

(`Ω` has no explicit `t` in this frame). Integrating:

```
  C_J  =  2Ω − v²  =  n²(x² + y²)  +  2(G m₁/r₁ + G m₂/r₂)  −  (ẋ² + ẏ² + ż²)
```

**MEASURED:** `v · (Coriolis term) = 0.000e+00` exactly; `C_J` drift **1.40e-14** over 10 time
units and **2.89e-13** over 40; and in the real Sun–Jupiter system **4.1e-14 over 16 Jupiter
revolutions** (M75).

**NEGATIVE CONTROL, and it matters here:** the *energy* in the rotating frame drifts by
**2.84e+01** over the same 40 units that `C_J` holds to 2.89e-13. So `C_J`'s conservation is a
real statement about this system, not an artifact of a good integrator.

`C_J` is neither energy nor angular momentum — it is the single combination that survives. Its
level sets are the **zero-velocity (Hill) surfaces**, which bound the motion: `v² = 2Ω − C_J ≥ 0`
is only satisfiable where `Ω ≥ C_J/2`.

---

## 5. The equilibria

### 5.1 L₄ and L₅ — exact, and equilateral at every mass ratio

**DERIVED.** Equilibrium needs `ẋ = 0` and `∇Ω = 0`. In dimensionless form,

```
  ∂Ω/∂y  =  y [ 1 − (1−μ)/r₁³ − μ/r₂³ ]  =  0
```

For `y ≠ 0` the bracket must vanish: `(1−μ)/r₁³ + μ/r₂³ = 1`. **Try `r₁ = r₂ = 1`:** the left
side is `(1−μ) + μ = 1` ✓ for *every* `μ`. With `r₁ = r₂ = 1`,

```
  ∂Ω/∂x  =  x − (1−μ)(x+μ) − μ(x−1+μ)
         =  x − x + μ(1−μ) − μ(1−μ)  =  0        identically
```

so the `x` equation is satisfied automatically. Imposing `r₁ = r₂ = 1` and subtracting:

```
  (x+μ)² − (x−1+μ)²  =  0   ⇒   2x + 2μ − 1 = 0   ⇒   x = ½ − μ
  y²  =  1 − (½ − μ + μ)²  =  1 − ¼ = ¾           ⇒   y = ± √3/2
```

```
  L₄, L₅  =  ( ½ − μ ,  ± √3/2 ,  0 )        — an exact equilateral triangle, every μ
```

**MEASURED:** `|∇Ω| ≤ 3.72e-16` at `μ = 0.0001, 0.01, 0.1, 0.3, 0.5`, with
`r₁ = r₂ = 1.000000000000000` in every case.

**CITED, not derived here:** linearly stable iff `μ < (1 − √69/9)/2 = 0.038520897` (Routh).

### 5.2 The collinear points — a quintic

**DERIVED.** On the axis (`y = z = 0`), equilibrium requires

```
               (x + μ)              (x − 1 + μ)
  x  −  (1−μ) ─────────  −   μ   ───────────────   =  0
              |x + μ|³             |x − 1 + μ|³
```

Clearing the two denominators gives a **degree-5 polynomial** in `x` (Euler), with one root in
each of the three intervals `x < −μ`, `−μ < x < 1−μ`, `x > 1−μ`. There is no radical solution;
solve numerically.

**MEASURED, Sun–Jupiter (`μ = 9.538811574e-04`):**

| point | x | distance from m₂ | residual |
|---|---|---|---|
| L₁ | 0.932365449602 | 0.066680669 | 3.05e-16 |
| L₂ | 1.068830659850 | 0.069784541 | 1.58e-15 |
| L₃ | −1.000397450435 | 1.999443569 | 6.07e-16 |

Hill approximation `(μ/3)^(1/3) = 0.068253408`, so `L₁/Hill = 0.9770` and `L₂/Hill = 1.0224` —
**the leading-order prediction is good to ~2–3%, and the asymmetry (L₁ inside, L₂ outside) is
real, not numerical.**

---

## 6. The two radii, which are *not* the same thing

⛔ **I conflated these once on `090237Z` and a gate caught it.** They are derived from different
balances and differ by a factor ~2.2.

### 6.1 Hill radius — tidal balance

**DERIVED.** Near `m₂`, at along-axis distance `d ≪ a`, the primary's field in the rotating frame
contributes a tidal term `2Gm₁d/a³` plus centrifugal `n²d ≈ Gm₁d/a³`, i.e. an effective outward
`≈ 3n²d`. Balancing against the secondary's own pull:

```
  G m₂/d²  =  3 n² d  ,     n² = G(m₁+m₂)/a³
  ⇒  d³ = m₂ a³ / (3(m₁+m₂))
  ⇒  r_H  =  a ( m₂ / 3(m₁+m₂) )^(1/3)
```

**MEASURED:** at `d = r_H`, `G m₂/d² = 4.489031e-08` and `3n²d = 4.489031e-08`, ratio
`1.000000000000`.

### 6.2 Force-equality radius — where η = 1

**DERIVED.** The secondary's pull equals the *primary's* pull at the secondary's own distance:

```
  G m₂/d²  =  G m₁/a²       ⇒       r_eq  =  a √(m₂/m₁)
```

**MEASURED:** at `d = r_eq`, both sides `2.190244e-07`, ratio `1.000000000000`.

### 6.3 The numbers, Sun–Jupiter

```
  r_H   = 5.312927e+07 km = 0.355147 AU
  r_eq  = 2.405270e+07 km = 0.160782 AU  =  0.4527 r_H
  r_H / r_eq = 2.2089
  η at ONE Hill radius  =  0.204956      ⛔ NOT 1
```

⇒ **`r_H` is the tidal/capture boundary; `r_eq` is where the perturbation stops being a
perturbation.** The first-order method needs `η ≲ 1e-2`, which is **beyond ~10 Hill radii**
(M75, measured).

---

## 7. What this means for the native method — the domain, stated

| regime | what the native form does |
|---|---|
| `η < 1e-2` (beyond ~10 Hill radii) | **perturbed Kepler arc, first order holds to 0.0079%** (M74) |
| `1e-2 < η < 1` | marginal; second order needed and not carried |
| `η > 1` (inside `r_eq`) | **no Kepler reference to perturb — outside the domain** |
| close encounter | **the integrals themselves are numerically lost** (§2.5) |

⛔ **NOT CLAIMED, and precision does not reach them:** Lagrange-point orbits, Trojans, halo and
Lissajous orbits, weak-stability-boundary capture, resonance overlap, or any chaotic region.
Those need the CR3BP solved as a CR3BP — periodic-orbit continuation and manifold methods — not a
perturbed Kepler arc. **`C_J` is the only invariant available there**, and it is one number, not
a dictionary.

⚑ What *is* true and useful: `C_J` is cheap, exact in the same arithmetic, and is a hard filter —
a trajectory cannot cross a zero-velocity surface. That is the natural native object for a
three-body regime, and it is **conserved to 4.1e-14 over 16 Jupiter revolutions** already.

---

## 8. Reproduce

```
python3 silicon/guidance/threebody/verify_3body.py     # 21 gates, rc=0
```
Each gate re-derives a step a second way. The negative controls are in §2.5 (encounter vs
hierarchical), §4.2 (rotating-frame energy must drift while `C_J` does not), and §5.2 (the
residual of each root).
