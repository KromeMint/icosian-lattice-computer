> ⛔ **DTG CORRECTION, `080739Z`.** This file's name and header say `080752Z`. That is **13
> minutes in the future** — I stamped it from feel instead of from `date -u`, which is a logged
> repeat fault for me, not a new one. **The work in it was done at `080730Z`–`080739Z`.** The
> filename is left as-is because it is already pushed and renaming a pushed path is a deletion;
> the discipline is append-only. ⇒ **Read the DTG in this note, not the one in the filename.**

# M22 — AUDIT OF M21. THE "vs TRUTH" COLUMN IS WITHDRAWN.

`080752Z NOV 26` · audits [`M21`](M21-POST-ROUTE-AND-THE-BELT-TAP-READOUT-080727Z.md) · appends, deletes nothing

CO `080740Z`: *"The decisive checks are whether the IAM and MODEL implementations use
independently calculated state updates, whether they compare position and velocity at identical
physical epochs, and why the SGP4-class approximation diverges so substantially from Cowell. I
also want the reported nonaccumulation checked across every revolution from 1 through 100, not
only the first and last."*

**All four checks found real defects. Two M21 claims are withdrawn. One survives, strengthened.**
Script: `silicon/guidance/tg_audit.py`. Raw: `results/tg_audit_080745Z.txt`.

---

## ⛔ WITHDRAWN

| M21 claim | status |
|---|---|
| the `‖Δr‖ vs TRUTH` column, **all nine cells** | ⛔ **WITHDRAWN** — it measures my harness initialisation, not either propagator |
| "IAM and SGP4-class agree against physical truth to 0.5 m out of 5,345 km" | ⛔ **WITHDRAWN as evidence.** The agreement is real but it proves only that both rows share my *initialisation*, which was already known by construction |
| "the MODEL column is **the engine's own contribution**" | ⚠ **NARROWED** — it is the **readout's** contribution. The propagator was never exercised |
| non-accumulation, from first-vs-last | ⚑ **UPHELD and strengthened** — now by slope over all 100 revolutions |

---

## A. THE IAM AND MODEL STATE UPDATES ARE **NOT** INDEPENDENT

Answered by reading the code, not by a test:

```
tg_belt_compare.iam(T,K)   = belt_read(kep2cart(a0,e0,inc,*secular(T)))
tg_belt_compare.sgp4ish(T) =           kep2cart(a0,e0,inc,*secular(T))
```

**The IAM row called the same `secular()` and the same `kep2cart()` as the row it was compared
to. The tick never advanced state.** So `‖Δr‖ vs MODEL` measures **readout quantisation only.**
That is a true statement about the readout and an overstatement about the propagator. M21 said
"the engine's own contribution"; the correct phrase is "the **readout's** own contribution."

An integer-tick / integer-carry-accumulator path was then built (`iam_native`), advancing by
`k` ticks with `k//30` revolutions and `k%30` phase, never calling `secular()`:

```
  1 orbit:   |r_native - r_floatphase| = 0.000000 m
 10 orbits:  |r_native - r_floatphase| = 0.000000 m
100 orbits:  |r_native - r_floatphase| = 0.000000 m
```

⇒ **The CARRY MECHANISM is verified** — integer accumulators reproduce the float phase exactly
at the quantisation floor. ⛔ **But it is still the same orbit model.** Independence of the
*accumulator* is established; independence of the *dynamics* is **NOT MEASURED and not claimed**,
and cannot be until the tick itself carries the state.

---

## B. EPOCHS ARE IDENTICAL — BUT THE REFERENCE WAS VALIDATED AT THE WRONG SPAN

All propagators are evaluated at `T = k·(period/30)`, `k` integer — exact tick epochs. Position
and velocity come from the same call at the same `t`. That check passes.

⛔ **M21's reference convergence was demonstrated at 1 ORBIT and then used at 100.** The step
count was `40000·min(norb,10)`, i.e. **4,000 steps/orbit at 100 orbits — ten times coarser per
orbit than where it was validated.** Re-measured *at* 100 orbits:

```
   500 steps/orbit   r=[ 4003.163196  2433.128781  5190.288390]
  1000 steps/orbit                                                |dr| vs prev =  20.019 m
  2000 steps/orbit                                                |dr| vs prev =   0.699 m
  4000 steps/orbit                                                |dr| vs prev =   0.044 m
  8000 steps/orbit                                                |dr| vs prev =   0.080 m
```

⇒ The TRUTH reference carries **~0.1 m of its own error at 100 orbits** (bottoming into float
noise between 4k and 8k). That is **6% of M21's 1.659 m IAM figure** — not fatal, but it was
unmeasured when published.

---

## C. THE 54.9 km IS A MEAN-MOTION RATE ERROR IN **MY HARNESS**

RSW decomposition of the SGP4-class error:

```
 orbit    radial m   ALONG-TRACK m    cross m      total m
     1      -215.0       -54,865.5      -60.2     54,866.0
     2      -859.9      -109,727.7     -120.5    109,731.1
     3    -1,934.8      -164,583.1     -180.8    164,594.6
```

**54,865.5 of 54,866.0 m is ALONG-TRACK, growing exactly ×2 and ×3.** Short-period J2 is
**bounded and oscillates**; a linear along-track ramp is a **rate** error. Implied angular rate
error `1.3448e-06 rad/s = 1.2475e-03` relative `= 1.1522 × J2` — **J2-order.**

One free mean-motion scalar removes it:

```
best correction = +1.2473e-03 relative = +1.1521 x J2     (not at the scan edge)
  orbit    before (m)   after refit (m)
      1      54,866.0              60.2      <- 99.89% removed
      2     109,731.1             120.5
      3     164,594.6             180.6
```

⇒⇒ **THE 54.9 km IS MY INITIALISATION, NOT A PROPAGATOR PROPERTY AND NOT THE LATTICE.** A real
SGP4 ingests mean elements from a TLE and does not make this error. **The entire `vs TRUTH`
column of M21 is therefore withdrawn as an accuracy statement about anything.** The `vs MODEL`
column is unaffected, because both rows share the identical initialisation.

### ⛔ AND MY ATTRIBUTION FOR IT WAS WRONG — TWICE

**First error — the scan could not reach the answer.** My initial refit scanned `±400e-6`
= `±0.37 × J2` when the needed correction is `1.1521 × J2`. It returned the boundary value and
removed 32%, and **I printed "ONE J2-order scalar removes most of it" next to that.** The
conclusion was in the print statement; the numbers did not support it.
⇒ `[[no-conclusions-inside-print-statements]]`, and the scan-edge check is now in the script.

**Second error — the named mechanism does not fit.** I attributed it to a mean-vs-osculating
semi-major-axis mismatch and tested the Brouwer first-order correction:

```
a_osc 7000.000000 km -> a_mean 6999.256916 km  (delta -743.084 m)
  implied rate change = +1.5928e-04 = +0.1471 x J2
  rate change NEEDED  = +1.2473e-03 = +1.1521 x J2       agrees? False   (8x too small)
  residual after Brouwer: 54,866.0 -> 47,861.5 m          (13% removed, not 99.89%)
```

⇒ **The mechanism is confirmed to be a pure mean-motion rate error. My explanation for *why* is
wrong and I am not substituting another one.** The harness is miscalibrated at J2 order in a way
I have not identified, and that is the honest state. It does not touch the lattice result.

---

## D. NON-ACCUMULATION, ACROSS EVERY REVOLUTION 1..100 — ⚑ UPHELD

12 epochs per revolution × 100 revolutions, error vs MODEL at identical tick epochs. **The
verdict is the SLOPE of rev-maximum against revolution number, not two endpoints.**

| K | max over 100 revs | min | slope (m/rev) | growth over 100 revs | rev-means first 10 → last 10 |
|---|---|---|---|---|---|
| 24 | 205.386 m | 87.929 | **+1.201e-02** | +1.20 m vs a 205 m spread | 77.294 → 78.515 |
| 32 | 4.177 m | 1.789 | **−2.743e-04** | −0.027 m vs a 4.18 m spread | 1.691 → 1.699 |
| 36 | 0.576 m | 0.267 | **−4.042e-05** | −0.004 m vs a 0.576 m spread | 0.2235 → 0.2448 |

**Every slope is negligible against the per-revolution spread, and two of three are negative.**
Error is a stationary quantisation draw, not an accumulating term — which is what a permutation
rather than an integration predicts.

⛔ **M21's version of this test compared revolution 1 to revolution 100 only, and a two-point
comparison cannot distinguish a slope from noise.** The spread *within* one width is 2.3× at
K=24 and 2.2× at K=36, far larger than any trend, so two endpoints could have shown growth or
shrinkage at random. The claim was right; the test was not able to establish it.

---

## WHAT SURVIVES M22

* **Post-route numbers** (M21 §1) — untouched: `orbit_engine` 188.715 MHz, `perturb_unit`
  473.934 MHz, force costs −20.5% in timing, gates pass, positive control reproduced the
  recorded synthesis exactly.
* **The belt tap geometry** (M21 §2) — untouched and measured on his codebook: rank 3, pole pair
  rank 1, control fires, `2016 = 4·6·6·14`.
* **The certificate `[1, −φ, 1, −1]`** — untouched, exact in ℤ[φ], unique up to scale, control
  breaks it.
* **Pointing 0.119 arcsec on 24-bit limbs** — untouched.
* **Non-accumulation** — strengthened, now by slope over all 100 revolutions.
* **Timing flat with span vs Cowell linear** — untouched (both host Python).

## WHAT IS NOW THE TOP OF THE LIST

1. ⛔ **An IAM propagator whose state is advanced by the tick, not by `kep2cart`.** Until that
   exists there is no measurement of the lattice *as a propagator* — only of its readout.
2. Four-tap belt readout in RTL (3 literal wires + the certificate tree).
3. A harness whose initialisation is element-type-consistent, so a `vs TRUTH` column means
   something.
4. Generated reference arm in `orbit_engine` — the 1,281 fabric FFs.
