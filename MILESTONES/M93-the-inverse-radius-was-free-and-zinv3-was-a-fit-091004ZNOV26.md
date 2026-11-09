# M93 — ⛔ `zinv3` WAS A FIT, AND THE INVERSE RADIUS WAS FREE ALL ALONG

`091004Z NOV 26` · head at start `b9c0a09` (M92)

---

## ⛔⛔⛔ THE FINDING THAT CONTRADICTS ME, FIRST

**`zinv3.sv`'s coefficients are `np.polyfit` output.**

```python
c = np.polyfit(np.linspace(1.0, PHIF, 4000), xs**-3.0, nterms-1)
# [-187039, 1396857, -4238110, 6578852, -5291208, 1806169]
```

Work order **item 1** is *"DERIVE the short-period coefficients instead of FITTING them,"* and
the file's own banner says *"a fit is not a method."* I spent most of a watch **optimising the
LUT cost of a fit** — sweeping its width, truncating its products, folding it in time — without
once asking where its numbers came from. M91 caught the same error class in the perturbation
tops nine hours earlier.

## ⛔⛔ AND I BUILT FOUR BLOCKS TO COMPUTE WHAT THE FOUND FORM ALREADY CARRIES

The CO asked the question I had not: *"always ask if there is an existing way to get something
before we go building math blocks."* There was.

```
r   = a(1 − e cos E)             the found form, already in the machine
1/r = (1 + e cos ν)/(a(1−e²))    the SAME one-term shape, read in the OTHER anomaly
```

**MEASURED 1.063e-15** over 20,000 random (a,e,E); the inverse square and inverse cube follow by
powering a bounded term. **CONTROL FIRES**: the same expression read in `E` instead of `ν` gives
**4.012e+00**. And `cos ν = Re(z)/|z|` is a *component of the pair form* — **1.166e-15** — so
nothing new is computed.

⇒ **there was never a general reciprocal to build.**

## ⚑⚑⚑ WHAT REPLACED IT: `zrad3.sv`, DERIVED, NOTHING FITTED

`|z| = 1 − e cos E` falls out of the arms **exactly, no square root — measured 2.220e-16**. So
`x := 1 − |z| = e cos E` is **one subtract**, bounded by `e`, and

```
|z|^-3 = (1−x)^-3 = Σ C(n+2,2) x^n     triangular numbers 1,3,6,10,15,21,28,36…
                                        from a TWO-TERM recurrence t_n = t_(n-1) + (n+1)
```

| e | N=4 | N=8 | N=12 | N=16 |
|---|---|---|---|---|
| 0.0167 Earth | 2.80e-08 | 5.72e-15 | **0.00e+00** | 0.00e+00 |
| 0.0934 Mars | 1.73e-04 | 3.50e-08 | 5.10e-12 | 5.81e-16 |
| **0.2056 Mercury** | 1.06e-02 | 5.07e-05 | **1.75e-07** | 5.11e-10 |

⛔ **CONTROL FIRES**: planting `10 → 11` in the recurrence degrades 1.75e-07 → **1.52e-02**, 87,000×.

**SYNTHESISED, unrolled, every constant a true literal: 2,768 CLB LUT / 250 CARRY8 / 0 DSP.**
Against the unrolled fit (4,267 LUT, 6.428e-04): **35% fewer LUT and 3,679× more accurate.**
Coefficients max at **91 — 7 bits**, every one a shift-add (3=2+1, 15=16−1, 28=32−4, 66=64+2).

⚑ **THE DATAPATH TAPERS**: `|t_n x^n|` falls **~2.25 bits per term**, self-truncating at n=14 for
a 24-bit LSB. Widths in the generator are the MEASURED magnitudes, not a guess.

⛔ **NOT VERIFIED IN RTL.** Synthesised and area-measured; **no testbench against the host yet.**
Three of my blocks this watch had defects only simulation or synthesis exposed. Not working until
a TB says so.

## ⛔ THREE RTL ATTEMPTS THAT FAILED, AND WHY

| form | arithmetic | CLB LUT | CARRY8 |
|---|---|---|---|
| `zinv3` unrolled | ⛔ fitted binary array | 4,267 | 454 |
| `zinv3_seq` folded | ⛔ fitted, but 3.74× smaller | **1,141** | 108 |
| `zcascade` folded | derived — **but TABLE-INDEXED** | **5,990** | 493 |
| `zcasc_u` unrolled | derived, 26-bit literals | **54,859** | 8,098 |
| **`zrad3` unrolled** | **✅ derived, 7-bit literals** | **2,768** | 250 |

1. **`zcascade` — I wrote `FA[k]` with `k` a runtime counter.** That is a **phase→value table**
   and a runtime multiply. *"NO INDEX… the error that cost 92.9% of a chip"* + M53's *"a constant
   is free ONLY as a literal."* Folding destroyed the one property that made it cheap.
2. **`zcasc_u` — unrolled so the literals are literals, and it is 48× WORSE.** `F(39) =
   63,245,986`, 26 bits, 40 of them. The work order named this exactly: *"0 DSP IS NOT A NATIVITY
   TEST. finder72 is 0 DSP and 42,437 LUT."* Mine is 0 DSP and 54,859.
3. ⛔⛔ **MY HOST "330 ADDS" WAS A MISLABEL.** Each rung's `x·φ^k` is a ℤ[φ] multiply by a growing
   Fibonacci literal — **not an add**. I counted multiplies as adds and then reported the cascade
   as "adds and shifts." **That mislabel is why the host figure looked like a win and every
   synthesis said otherwise.**

✅ `zinv3_seq` verified **824/824 bit-exact** vs the combinational reference; the comparator
detects a 1-LSB discrepancy 11/11.

## ⚑⚑ φ/2 IS THE CARRIER CONTRACTION — AND IT IS THE ONLY BASE THAT BOUNDS THE LIMBS

Field equations **line 285**: `ζ⁽ʳ⁾ := Σ (φ/2)^{rn} = 1/(1 − (φ/2)^r)` — *"the SURVIVAL CASCADE
at rung r… the default decay is the carrier contraction φ/2."* Same φ/2 as `|λ₂|` (226) and the
spectral gap (307).

- **φ embeddings 1.618 / 0.618 — one GROWS.** `φ^-k` limbs reach **514,229** at k=28 while its
  value shrinks: limbs track the **conjugate**, at a flat ratio **0.7236 = φ/√5, k=6…30**.
- **φ/2 embeddings 0.809 / 0.309 — BOTH SHRINK.** Limbs of `(φ/2)^k` at fixed binary scale fall
  **1.000 → 0.00118** by k=28, monotone.

⇒ **this derives the machine's own representation, which I had but never justified:
`(ℤ[φ] pair)/2^s` — golden mantissa, BINARY exponent.** A factor of 2 shrinks both conjugates;
a factor of φ cannot.

### ⚑ AND THE ZOOM IS A UNIT — `golden_norm.sv` ALREADY IMPLEMENTS IT
`(φ/2)·(2φ) = φ² = (1,1)`, **N = 1, a UNIT** — invertible over the integers, no division
(`φ^-2 = (2,−1)`, also N=1, and `(1,1)·(2,−1) = (1,0)`). The information a contraction sheds is
**exactly one bit per limb and fully recoverable: 3000/3000.** `golden_norm.sv`'s *"all 8 lanes
even ⇒ shift right, s−1"* **is** that zoom — it contracts only when the contraction loses
nothing. I had been carrying it as a normaliser. ⚠ Only **8/120** tick images are freely
halvable.

⛔ Carrying the odd bits *exactly* explodes — **81 bits at K=10, 474 at K=20, overflow at K=30**;
the exponent grows by `3k` per rung, quadratic. Exactness is not a width I can pay.

## ⛔ WITHDRAWN THIS WATCH

- **"The ring forces a binary multiplier array."** Wrong — I tested φ and 2 and never tested
  **φ/2**, the framework's own contraction, which satisfies my own criterion.
- **"Perturbers drop a braid term by being summed."** Withdrawn. **Left and right actions commute
  EXACTLY on the carrier, 120/120** — `(g₅·q)·g₆ = g₅·(q·g₆)`, associativity. Zero control fires:
  two generators on the *same* side differ on **120/120**. Plane and apse are the two **commuting**
  sides of `so(4) = su(2)_L ⊕ su(2)_R` (M72), with independent orders 5 and 6. ⇒ **`perturb_unit`'s
  two separate accumulators are STRUCTURALLY CORRECT, at every radius.** My 41°–171° "axis angles"
  measured `r × F` in the **inertial** picture, which mixes the two factors back together.
- **"Near-parallel axes explain the small commutator."** Measured false — Mars Jupiter/Venus is
  **171.4°**. The real reason is that it is second order in a quantity already ~1e-7/rev.

## ⛔ TWO MEASUREMENTS THAT WERE VOID, NOT NEGATIVE

- **Carry-save SRT reciprocal**: residual escaped to **168.56** where it must stay under 1. I was
  building a conventional divider in native vocabulary.
- **Powers-by-stepping**: **the control FAILED** — correct `>>1` gave 4.474e+00 and planted `>>2`
  gave 4.473e+00, identical. A harness insensitive to the thing under test proves nothing. Cause
  found: one running lane used for two different products; the recursion needs a
  **runtime×runtime** product, so only the bare power `(φ/2)^k` steps freely.

## THE SEPARATION — GEGENBAUER IS NOT NEEDED, THE MODULUS IS THE BLOCKER

The carrier is **closed — products in the set 14400/14400** — so two bodies' relative
configuration is a **quotient `q₁·conj(q₂)`, itself a carrier element**, not a difference vector.
Following that, `|d| = r₂·|1 − w|` — the same `|1 − ·|` shape as the orbit.

| pair | u | Gegenbauer N=32 | **native y, N=32** | centred N=32 |
|---|---|---|---|---|
| Mars/Jupiter | 0.293 | 2.55e-14 | **2.64e-15** | 1.17e-08 |
| Mercury/Venus | 0.535 | 2.02e-05 | **1.49e-06** | 2.03e-02 |
| EMB/Mars | 0.656 | 1.01e-02 | **1.45e-03** | 5.21e-01 |
| Venus/EMB | 0.723 | 7.15e-01 | **3.87e-02** | 1.65e+00 |

- Gegenbauer's variable reaches **2.7989 > 1** — outside its disc. **That is its failure.**
- The native `y = 1 − |1−w|` is bounded by `u` **exactly (max |y|/u = 1.000000)** and wins 7–18×.
- Centring on the balance point `t = 2u cosψ/(1+u²)` is **always** inside the disc
  (max 0.999949 < 1, since `(1−u)² > 0`) but **converges slowest** — gate failed at 1.65e+00.

⛔ **`y` needs the modulus — a square root — and the orbit avoids it by an algebraic accident
the separation does not share**: `A+B=1, AB=e²/4` make `|z|²` a **perfect square** `(1−e cos E)²`,
while `|d|² = r₁²+r₂²−2r₁r₂cos ψ` has **no cos²ψ term** and cannot be one.
⚑ Native framing kept: **two bodies are two clocks**; the relative element advances at the
*synodic* rate — a single clock — so the separation *is* a one-clock two-arm object. Whether that
beat admits the amplitude relation that linearises its modulus is **NOT TESTED**.

## ⚑ BENCHMARK vs A CONVENTIONAL PROPAGATOR — Mars, 4 years, one state in, real DE441

| method | wall | residual |
|---|---|---|
| **native full stack** | **741 ms** | **15,636 km** |
| RK4 N-body, 16,000 steps | 11,122 ms | 212,723 km |
| RK4 N-body, 64,000 steps | 44,720 ms | 65,622 km |

**At 60× the native cost, conventional RK4 is still 4.2× less accurate.** Kepler-only isolates
why: **the native arc is CLOSED FORM — 36.1 µs/state regardless of how far ahead you ask** (146
queries, 5.3 ms, 72,952 km), where RK4 at 128,000 steps spent **3,695 ms and reached only 95,180
km**. Clock E, not M: there is no transcendental solve to iterate. ⚠ Both implementations are
Python+numpy, so the **ratio is algorithmic, not an absolute speed claim**; the crossing point
where RK4 actually reaches 15,636 km was still running at write time — **NOT MEASURED**.

## ⚑ PERTURBER ORDERING VERIFIED — all four bodies, coded order == measured order

| target | 1st | 2nd | 3rd | 4th |
|---|---|---|---|---|
| Mercury | Venus 44.6% | Jupiter 36.6% | EMB 18.3% | Mars 0.5% |
| Venus | Jupiter 51.6% | EMB 38.9% | Mercury 8.7% | Mars 0.8% |
| EMB | Jupiter 53.9% | Venus 39.2% | Mercury 5.8% | Mars 1.1% |
| Mars | Jupiter 62.1% | Venus 18.5% | EMB 15.3% | Mercury 4.1% |

**Mercury has no dominant perturber** (44.6/36.6/18.3) — why M91 found a *pair* of tops does
nothing for it. ⚠ The pairs the expansion cannot carry — **Venus/EMB at 38.9% of Earth's
perturbation** — are not uniformly minor.

## ⚑ `inv3_modes.py` — THE MANTISSA IS NOT OPTIONAL (8 body-epochs, real DE441)

Swapping **only** the inverse-cube evaluation inside the validated stack:

```
2010-2014  Kepler / exact / ladder / dither / poly6
 Mercury   24,133 /  2,696 / 107,991 /  2,226 /  2,700
 Venus     38,462 /  2,146 / 240,046 / 13,648 /  2,135
 EMB       85,096 /  4,393 / 334,577 / 28,434 /  4,366
 Mars      72,952 / 15,636 / 712,310 / 90,959 / 15,598
2020-2024 worst ratios: ladder 212.14x · dither 52.93x · poly6 1.00x
```

⛔ **The pure golden ladder (mantissa forced to 1, zero multiplies) is 45–212× worse than exact
and LOSES TO NO CORRECTION AT ALL on every body in both epochs.** The exponent lane carries the
scaling for free; the mantissa is earned.
⚠ Mercury's dither read 2,226 vs exact 2,696 in 2010-14 and **did not reproduce** (3,099 vs 705
in 2020-24). Held loosely, correctly — a second epoch is what showed it.

## OPEN

- `zrad3` has **no testbench**. Area measured, correctness NOT.
- The **separation modulus** — the one real blocker; the synodic-beat route is untested.
- `zinv3`'s fit is still what the stack uses; `zrad3` is not wired in.
- The floor remains **first-order truncation in the variational derivation** (M66's J2² scaling),
  untouched by any of this.
- GR not carried (~480 km of Mercury's) — **still a hypothesis**, the vector correction has never
  been propagated and compared.
- Ephemeris error of the input state: **NEVER MEASURED**, adds at unit gain.
- 7 M51 artifact files still tracked; 3 `.sdb` deletions sit in the tree **unstaged, deliberately**.
