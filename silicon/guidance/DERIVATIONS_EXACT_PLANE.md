# DERIVATIONS — the invariant plane, with no eigensolver anywhere

`090320Z NOV 26`. Closes `NATIVENESS_AUDIT.md` §5: the readout plane basis was coming from
`np.linalg.eig`. The planes are **algebraic**, so that was a *provenance* hole, not an accuracy
one — and this is the exact derivation that removes it.

Checked by `exact/exact_plane.py` (asserts at every stage) and `exact/ring30.py`.
Tags as elsewhere: **DERIVED** · **MEASURED** · **CITED**.

---

## 1. The ring the planes live in

**DERIVED.** The tick's invariant planes sit at **84°** and **204°** (`DERIVATIONS.md` §2.2),
both multiples of 12°. Let

```
  t  =  2 cos(2π/30)  =  ζ₃₀ + ζ₃₀⁻¹
```

From `Φ₃₀(z) = z⁸ + z⁷ − z⁵ − z⁴ − z³ + z + 1`, divide by `z⁴` and group into
`p_k = z^k + z^-k`:

```
  Φ₃₀(z)/z⁴  =  p₄ + p₃ − p₁ − 1
```

With the Chebyshev-like recursion `p_{k+1} = t·p_k − p_{k−1}`, `p₀ = 2`, `p₁ = t`
(so `p₂ = t²−2`, `p₃ = t³−3t`, `p₄ = t⁴−4t²+2`):

```
  Ψ₃₀(t)  =  t⁴ + t³ − 4t² − 4t + 1  =  0        ⇒        t⁴ = −t³ + 4t² + 4t − 1
```

**MEASURED:** `Ψ₃₀(2cos12°) = 0` to 1e-12 in double, and the implemented reduction returns
exactly `(−1, 4, 4, −1)` for `t⁴`.

### 1.1 ℤ[φ] sits inside it — so this ring is an *extension*, not a replacement

**DERIVED.** `36° = 3 × 12°`, so `2cos36° = p₃(t)`:

```
  φ  =  t³ − 3t
```

**MEASURED:** `φ = t³−3t` evaluates to 1.618033988749896, and **`φ² − φ − 1 = (0,0,0,0)` as an
exact ring identity** — not numerically, identically.

### 1.2 And every one of the 30 phases is in it

**MEASURED**, `p_k(t) = 2cos(12k°)` for `k = 0,1,2,3,5,6,7,10,15,17`, worst error 8.9e-16:

| k | angle | `p_k(t)` | value |
|---|---|---|---|
| 1 | 12° | `t` | 1.956295201 |
| 3 | 36° | `t³ − 3t` | **= φ** |
| 5 | 60° | `1` | rational |
| 6 | 72° | `−1 − 3t + t³` | = 1/φ |
| **7** | **84°** | **`−2 + 3t + t² − t³`** | **0.209056927 ← plane A** |
| 10 | 120° | `−1` | rational |
| 15 | 180° | `−2` | rational |
| **17** | **204°** | **`2 − t²`** | **−1.827090915 ← plane B** |

⇒ **the 30-phase clock and the plane basis need the SAME ring.** One extension buys both
(`NATIVENESS_AUDIT.md` §7 item 2).

### 1.3 ⛔ CORRECTION to `NATIVENESS_AUDIT.md` §4 — √3 is *not* in this ring

That audit said *"the missing quadratic generator is √3."* **That is wrong.**

**DERIVED.** `ℚ(ζ₃₀) = ℚ(ζ₁₅)`, and `Gal(ℚ(ζ₁₅)/ℚ) ≅ (ℤ/15)* ≅ ℤ/2 × ℤ/4`. Complex conjugation
is `−1 ≡ 14`, which is the element `(1, 2)`. The quotient `(ℤ/2 × ℤ/4)/⟨(1,2)⟩` has order 4 and
the image of `(0,1)` has order 4 in it, so the quotient is **cyclic**.

⇒ **`ℚ(cos 12°)` is cyclic of degree 4, so it has exactly ONE quadratic subfield.** That subfield
contains `φ` (= `p₃`), so it **is** `ℚ(φ)` — and **√3 is not in the field at all.**

**MEASURED:** the closest integer combination `c₀ + c₁t + c₂t² + c₃t³` with `|cᵢ| ≤ 6` to `√3`
is off by `2.23e-03`.

The identity `cos12° = cos72°·½ + sin72°·(√3/2)` is numerically true (verified to 1.11e-16), but
**neither `sin72°` nor `√3` is individually in the field** — only that product combination is.
*A true identity between real numbers says nothing about which field each term lives in.*

---

## 2. The plane, derived in that ring

### 2.1 C is orthogonal, so there is no inverse to compute

**DERIVED.** Build `C` as a 4×4 matrix over ℤ[t]: column `j` is `C(e_j) = g₅·e_j·g₆` from
plate1's own `qmul`, with each component `(a + bφ)/2` embedded via §1.1.

**MEASURED:** `C·Cᵀ = I` with **0 entries differing**, as an exact ring identity.
⇒ **`C⁻¹ = Cᵀ`.** (Which is also *why* the down arm is free in hardware — M52.)

### 2.2 `S = C + Cᵀ` has the two plane angles as its eigenvalues

**DERIVED.** For a double rotation, `C + C⁻¹` acts as `2cos θ_A` on the A-plane and `2cos θ_B`
on the B-plane. So `S = C + Cᵀ` is symmetric with those two eigenvalues, each doubled, and its
**eigenspaces are exactly the invariant planes.**

**MEASURED:** `S` is symmetric, and with `λ_A = p₇(t)`, `λ_B = p₁₇(t)`:

```
  (S − λ_A I)(S − λ_B I)  =  0        — all 16 entries exactly zero in the ring
```

⇒ those **are** its only eigenvalues, proven rather than found numerically.

### 2.3 The plane is a kernel, computed by exact elimination

**DERIVED.** `A-plane = ker(S − λ_A I)`. Gaussian elimination over the *field* `ℚ[t]/(Ψ₃₀)`,
with inverses from the extended Euclidean algorithm on `ℚ[t]`.

**MEASURED:** kernel dimension **exactly 2**; `K v = 0` exactly for both basis vectors; and
`C` maps the kernel into itself exactly (`K·C·v = 0`).

### 2.4 An orthogonal pair — exactly, with no Gram–Schmidt in floats

**DERIVED.** For `v` in the plane, `C` rotates by 84°, so `v·Cv = |v|² cos84° = |v|² λ_A/2`.
Therefore

```
  e₁ = v                           e₂ = C v  −  (λ_A/2) v
```

is orthogonal **identically**: `e₁·e₂ = v·Cv − (λ_A/2)|v|² = 0`.

**MEASURED:** `e₁·e₂ = (0,0,0,0)` — the exact zero element, not 1e-16.

And the pair's length ratio is the rotation's own sine:

```
  |e₂|²/|e₁|²  =  1 − λ_A²/4  =  sin²(84°)
```

**MEASURED:** `|e₂|²/|e₁|² = ½ + t/4` exactly — a two-term ring element — equal to
`sin²84° = 0.989073800367` to 1e-12. *The whole plane reduces to `½ + t/4`.*

### 2.5 `t` itself, with no `cos()` call

**DERIVED.** `t` is the root of `Ψ₃₀` near 1.956. Newton in **exact rationals**:

```
  x ← x − (x⁴ + x³ − 4x² − 4x + 1) / (4x³ + 3x² − 8x − 4)
```

**MEASURED:** 60-digit target, residual `7.9e-168` as an exact `Fraction`, and the result agrees
with `2cos12°` to **0.00e+00** in double. ⇒ **no trigonometric function appears anywhere in the
provenance chain.**

### 2.6 The only approximations, named

The two normalisations `|e₁|` and `|e₂|` are square roots and leave the ring; they are computed
by **integer Newton (`math.isqrt`) on scaled integers** at the stated digit count. **MEASURED:**
the resulting basis is orthonormal to `1.2e-168`.

⇒ steps 2.1–2.4 are **exact ring algebra**; 2.5–2.6 are **arbitrary precision with a stated
digit count**; the ℤ[φ] fixed-point rounding in §3 is the **only** approximation, and it is the
one the hardware forces.

---

## 3. The verification that matters, and the honest result

⛔ **The exact plane and the eigensolver plane must be the same plane.** Compare **projectors**,
which do not depend on basis choice inside the plane:

```
  max | P_exact − P_eigensolver |  =  2.220e-16
```

**MEASURED: they are the same 2-plane.** The two bases differ by exactly **6.000000°** inside it
(= 12°/2, from the real/imaginary-part convention on the complex eigenvector).

⇒ **The eigensolver was NOT producing a wrong plane.** This refinement bought **provenance, not
accuracy** — and saying otherwise would be a false claim. The generator now *asserts* the
projector agreement and refuses to emit if it fails, so the eigensolver has been demoted from
source to gate.

⚑ Curiosity, measured: the two literal sets are the *same multiset* of values, permuted and
sign-flipped. A structural symmetry of this particular plane, not a basis relation.

---

## 4. ⚑⚑⚑ The basis rotation is a free design knob — and it was not being used

**DERIVED.** Any rotation of the basis *inside* the plane is an equally valid readout basis: it
only moves the phase origin, which the seed's own phase already absorbs. `C^k` gives **30 such
rotations, all exactly derivable.**

So the literal cost is a **search**, not a given. **MEASURED** at `WP = 10`, NAF weight (the
number of adds a constant multiply costs) across the 30 rotations: **22 … 55**.

### 4.1 ⛔ And the objective was wrong: cost subject to accuracy, never minimum residual

Picking the *closest* literal buys precision the physics cannot use and pays LUTs for it — the
M56 error class. Re-posed as *cheapest literal whose residual clears a margin*:

| per-literal margin | best k | NAF wt | max\|lit\| | W | **end-to-end radius error** | vs 1016 m floor |
|---|---|---|---|---|---|---|
| 1 | 5 | 22 | 518 | 24 | **1599.3 m** | **0.6× — FAILS** |
| 20 | 5 | 31 | 520 | 24 | 52.0 m | 19.5× |
| **200** | **0** | **47** | **1010** | **25** | **5.99 m** | **170×** |
| 3000 | 5 | 55 | 2063 | 26 | 2.96 m | 344× |

⛔⛔ **THE ERROR BUDGET DOES NOT COMPOSE FROM PER-LITERAL RESIDUALS.** Setting each literal's
residual *at* the floor puts the **end-to-end error 1.6× OVER it**. Eight literals accumulate
through a 4-component dot product, so the per-literal tolerance must be **~200× tighter** than
the end-to-end target. **I would have gotten this wrong by inference; only measuring the full
pipeline caught it.** This is the M46 denominator lesson in a new place: *the tolerance must be
set on the quantity you actually care about.*

### 4.2 What it bought, measured

Against the committed M75 baseline, same part (`xck26-sfvc784-2LV-c`), 0 DSP:

| | M75 (eigensolver, closest literals) | M78 (exact algebra, cost-optimal) |
|---|---|---|
| provenance | `np.linalg.eig` | **exact ring algebra, no eigensolver, no trig** |
| datapath W | 27 | **25** |
| CLB LUT | 7,192 | **5,958  (−17%)** |
| FF | 50 | 50 |
| CARRY8 | 962 | **790  (−17%)** |
| WNS @ 2 ns | −2.035 | −2.193 |
| radius error | 2.13 m | 5.99 m — **170× under the floor** |
| xsim | 0 / 120 mismatches | **0 / 120, planted fault 50** |

⛔ **Still does not meet 500 MHz**, at any width tested. No PAR, no bitstream, **no silicon.**
⚠ The accuracy got *worse* (2.13 → 5.99 m) and that is the **point** — it bought 17% of the area
by spending margin the physics cannot use. Both numbers are far under the floor.

---

## 5. What is still open

- **The clock is still solved in float.** §1.2 shows the 30-phase sines and cosines live in this
  same ring, so a native clock is now a known-reachable target — **not attempted.**
- **The 204° plane is unused**; only the 84° plane is wired.
- `plate1/plate.py`'s `tofloat` still carries φ to 7 digits. It is a display helper, it cost me
  one measurement this watch, and it is **not** in this derivation's path.
- All orbital mechanics above the carrier remains double-precision host arithmetic
  (`NATIVENESS_AUDIT.md` §3), and should stay there until there is a measured reason not to.

## 6. Reproduce

```
python3 silicon/guidance/exact/ring30.py        # the ring (import-time asserts)
python3 silicon/guidance/exact/exact_plane.py   # the plane, asserts at every stage
python3 silicon/guidance/rtl/zint/gen_zorbit.py # emits the RTL; the projector gate is in build()
```
