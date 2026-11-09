# NATIVENESS AUDIT — how much of this build is actually in the framework?

`090309Z NOV 26`. Read-only audit, ordered by the CO: *"check for nativeness, double check the
string math quaternions and gold maths to make sure we are in fundamental prime framework
dynamics and physics and equations if we can. Don't overwrite anything, just take a check
through, assess, and report."*

**Nothing was modified.** Two new read-only tools:
`audit/audit_native.py` (ring + quaternion algebra + file classification, rc=0) and
`audit/phase_ring.py` (which phases lie in the carrier's ring, rc=0).

---

## VERDICT IN ONE TABLE

| layer | arithmetic | status |
|---|---|---|
| ℤ[φ] ring (`zphi.py`) | **exact integers** | ✅ verified against an independent route |
| quaternion algebra over ℤ[φ] | **exact integers** | ✅ all axioms verified |
| the carrier 2I, 120 vertices | **exact integers** | ✅ closed, unit-norm, conj = inverse |
| the tick `C = g₅qg₆` and both arms | **exact integers** | ✅ 0 float tokens in the RTL |
| the pair form + amplitude `s` | **exact integers**, rounded literal | ✅ quantisation measured |
| the readout plane projection | **exact integers**, rounded literal | ⚠ **the constants are not ℤ[φ]-rational — a field fact, §4** |
| the plane *basis itself* | **derived through `np.linalg.eig`** | ⛔ **nativeness hole, §5** |
| all orbital mechanics (Kepler, Lambert, variational, GR, 3-body) | **double-precision float** | ⛔ **not native at all, §3** |

**Headline: the carrier and the datapath are genuinely native and now independently verified.
The physics is not — it is host double precision, and there is no claim otherwise.**

---

## 1. The ℤ[φ] "gold maths" — verified against an *independent* route

⛔ Checking `zmul` against `zmul` proves nothing. The independent route is **φ's companion
matrix**: `φ² = φ+1` means `φ ↦ M = [[0,1],[1,1]]`, so `a + bφ ↦ aI + bM`, and ring
multiplication *must* be matrix multiplication.

| check | result |
|---|---|
| `zmul` vs matrix multiplication, **28,561** products | **0 mismatches** |
| `M² − M − I` | exactly the zero matrix |
| field norm `N(a+bφ) = a²+ab−b²` multiplicative, **130,321** pairs | **0 failures** |
| Galois map `σ: φ ↦ 1−φ` is a ring homomorphism, 130,321 pairs | **0 failures** |
| `zhalf((0,3))` | **raises**, does not round — the exactness guard is real |

### 1.1 ⚑ And the one disagreement with floats is the *float's* fault

The exact-vs-float comparison "failed" my first gate at `2.548e-12`. Locating the worst case:

```
  worst at (a,b) = (-34, 21) × (c,d) = (-5, 3)
  |a + b·φ| = 2.129e-02        ← NEAR-CANCELLING
  exact (233, -144)  ->  3.10562001513403629e-03
  float              ->  3.10562001514194793e-03
```

**`−34 + 21φ = 0.0213`** — the float operand loses significance *before* the multiply. This is
M54's catastrophic cancellation reproduced on demand, and it is exactly why
`DERIVATIONS.md` §0 forbids forming `a + bφ` in a datapath. **The integers are right and the
float is the degraded one.** My gate initially blamed the exact arithmetic.

---

## 2. The "string math quaternions" — every axiom verified, in integers only

| check | result |
|---|---|
| `qmul` associative, 16³ = **4096** triples | 0 failures |
| norm multiplicative: `4·\|num(pq)\|² = \|num(p)\|²·\|num(q)\|²` in ℤ[φ] | 0 failures |
| `conj(pq) = conj(q)conj(p)` — a true involution | 0 failures |
| all 120 vertices `\|num(q)\|² = (4,0)` exactly | **120/120** |
| 2I closed under `qmul` | **14400/14400** products are vertices |
| `q·conj(q) = 1` for all 120 | 0 failures |
| **`conj(q)` IS `q⁻¹`** for every vertex | 0 failures |

That last line is the one the whole architecture rests on: the **down arm is free** because
`C⁻¹ = ḡ₅ q ḡ₆` needs no inversion hardware, only conjugated literals.

⛔ **The numerator-over-2 convention caught me THREE times in this one watch** — building basis
vectors as `(1,0)` (which is ½), and then twice in this audit's own gates. `zphi.py`'s docstring
says it plainly: *"For a unit quaternion this is 4."* **A convention that has produced three
false failures in one watch deserves a line in the file header, not just in a docstring.**
(Not changed — that would be an overwrite.)

---

## 3. Where the floats actually are — measured, file by file

| file | lines | float-op sites | exact-op sites | verdict |
|---|---|---|---|---|
| `plate1/zphi.py` | 202 | **0** | 47 | **EXACT** |
| `plate1/plate.py` | 284 | 11 | 61 | MIXED |
| `rtl/zint/gen_zorbit.py` | 232 | 15 | 16 | MIXED |
| `tg_pair_regular.py` | 500 | 45 | 1 | MIXED |
| `tg_pair_inclined.py` | 478 | 55 | 0 | **FLOAT** |
| `mars/lambert.py` | 90 | 48 | 0 | **FLOAT** |
| `mars/native_transfer.py` | 94 | 33 | 0 | **FLOAT** |
| `mars/native_pert.py` | 61 | 5 | 0 | **FLOAT** |
| `mars/mars_intercept.py` | 270 | 47 | 0 | **FLOAT** |
| `mars/mercury_3body.py` | 184 | 52 | 0 | **FLOAT** |
| `threebody/verify_3body.py` | 347 | 78 | 0 | **FLOAT** |

**Totals: 389 float-op sites, 125 exact-op sites.**

⇒ **Every physics result I have reported — the Mars intercept, Mercury, the GR advance, the
3-body work — is double-precision host arithmetic.** The word "native" in those milestones
means *the native parameterisation* (the pair form, the Rodrigues plane, the regular clock,
the two-spin dictionary), **not native arithmetic.** That distinction has been stated in each
milestone's NOT-CLAIMED section, and this audit confirms it quantitatively.

### 3.1 The RTL, by contrast, is clean

| module | lines | float / trig / φ-literal tokens |
|---|---|---|
| `ztick8.sv` | 58 | **0** |
| `ztick8_inv.sv` | 36 | **0** |
| `zpair8.sv` | 48 | **0** |
| `zpairform.sv` | 55 | **0** |
| `zorbit.sv` | 64 | **0** |
| `golden_mul_cp.sv` | 13 | **0** |

Pattern searched: `real`, `realtime`, `shortreal`, `$sqrt`, `$pow`, `$sin`, `$cos`, and the
φ decimal literals. **Zero hits in every synthesised module**, and `zpair8`'s `LW = 3` confirms
the limbs are still 3 bits. `a + bφ` is never formed in hardware.

---

## 4. ⚑⚑⚑ THE SHARPEST FINDING: which phases the carrier's own ring can express

The tick's invariant planes sit at **84° and 204°**, both on a **12° grid** (`DERIVATIONS.md`
§2.3). So: are the 30 phases ℤ[φ]-rational?

**MEASURED** — `cos(12k°)` tested for membership in `(1/2)ℤ[φ]`, which is where vertex
components live:

```
  Z[phi]-rational phases:  0, 36, 60, 72, 108, 120, 144, 180 deg
    multiples of 36 (g5's 5-fold grid):  0, 36, 72, 108, 144, 180
    multiples of 60 (g6's 3-fold grid):  0, 60, 120, 180
  12 deg itself: NOT in the ring
```

**Minimal degrees over ℚ:** `cos 36 = 2`, `cos 72 = 2`, `cos 60 = 1`, **`cos 12 > 2`** (it is 4).
So `ℚ(cos 12°)` strictly contains `ℚ(φ)`, index 2.

**What is missing, identified:** `30 = 2 × 3 × 5`, and
```
  cos 12 = cos(72 − 60) = cos72·(1/2) + sin72·(√3/2)      verified to 1.11e-16
```
The 3-fold part drags in **√3**, which is not in ℤ[φ]. (`√3 ∈ (1/2)ℤ[φ]`? **No**, measured.)

### ⇒⇒⇒ THE ASSESSMENT

> **Each generator alone is native.** `g₅`'s 36°/72° and `g₆`'s 60°/120° are all in the
> carrier's own ring. **The two-sided composition's invariant planes are not** — they live on
> the 12° lcm grid, which needs `√3` as well as `φ`.
>
> So the tick is *exactly* native as a **group element and a permutation** — pure integers,
> closes at 30, antipode at 15, zero error forever. But the **projection of its phases onto a
> plane** is not ℤ[φ]-rational, and therefore the readout literals **must** be rounded.
>
> **That is a necessity forced by the field, not an engineering shortcut.** It is the deepest
> form of the §6.2 result in `DERIVATIONS.md` ("no ℤ[φ] point lies in an invariant plane") and
> it explains *why*: the plane is defined over a quadratic extension of the carrier's ring.

⚑ This also reframes M72's 15-vs-30 structure: `lcm(5,3) = 15` is the physical period, and the
**5 and the 3 are precisely the two prime factors whose fields are and are not the carrier's.**
The 5-fold part is φ; the 3-fold part is √3.

---

## 5. ⛔ The one real nativeness hole I found

**`gen_zorbit.py` obtains the invariant plane from `np.linalg.eig` — a floating-point
eigendecomposition** — and then rounds the basis to ℤ[φ] literals. The *result* is verified
bit-exact in RTL, and the quantisation error is measured (0.82–737.9 m across widths), so no
reported number is wrong. But the **provenance of the readout constants runs through floats.**

**It is fixable in principle and I have not done it:** the planes are algebraic, defined over
`ℚ(ζ₃₀)` (degree 8, real subfield degree 4). An exact derivation in `ℤ[ζ₃₀]` — or equivalently
in `ℤ[φ, √3]` — would give the basis in closed form with no eigensolver. That is a real piece of
work, not a one-liner, and it is **named here as open rather than quietly tolerated.**

⚠ Second, smaller: `plate1/plate.py`'s `tofloat` carries φ to **7 digits** (`0.809017`). It is a
display helper, but it reads like an instrument, and it cost me a measurement this watch
(`|g₅| = 1.000000006`, `det C = 1.00000005`). **Not changed — an overwrite was not authorised.**

---

## 6. The scale convention — a correction to my own language

CO `090045Z`: the common spin magnitude is **the SCALE, in the φ-exponent lane**, and `a` enters
as a φ-exponent, never as an energy. **Checked what that costs:**

```
  a =  7000.000 km -> phi^18.398686 ;  phi^18 =  5778.000 km, error 17.457%
  a =  6778.137 km -> phi^18.331756 ;  phi^18 =  5778.000 km, error 14.755%
  a = 42164.000 km -> phi^22.130217 ;  phi^22 = 39603.000 km, error  6.074%
```

An **integer** φ-exponent grid is spaced by a factor φ, i.e. **61.8% steps**. So:

> **"`a` is a φ-exponent" is true of the EXPONENT LANE, not of `a` alone.** A bare integer
> exponent cannot represent a semi-major axis to better than tens of percent; `a` needs a
> mantissa alongside the exponent. The exponent lane is where the *scaling* lives (`m → −m` is
> an add, and that is the real win); the magnitude still needs its significand.

This does not contradict the CO's correction — it sharpens it, and it keeps me from over-reading
"φ-exponent" into "no mantissa needed."

---

## 7. What would move the needle, in order

1. **Derive the invariant-plane basis exactly in `ℤ[φ, √3]`** and regenerate the readout
   literals with no eigensolver in the path (§5). Closes the last float in the hardware chain.
2. **Carry the clock natively.** Kepler's equation is solved in float today. At the 30 lattice
   phases the required sines and cosines live in `ℚ(cos 12°)` — the *same* extension as §4 — so
   a native clock and a native readout need the identical ring. One extension buys both.
3. Everything above the carrier (Lambert, variational, GR, 3-body) is float and **should stay
   float until there is a reason not to** — it is host-side design work, not the datapath, and
   making it exact buys nothing measurable against a 1,016 m theory floor.

---

## 8. Reproduce

```
python3 silicon/guidance/audit/audit_native.py    # ring, quaternions, file census — rc=0
python3 silicon/guidance/audit/phase_ring.py      # which phases are in the ring — rc=0
```
Both are **read-only**. Neither writes, and nothing in the build was modified for this audit.
