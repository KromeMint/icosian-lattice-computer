# M61 — THE FOLD FORBIDS `|z| = 1 − e cos E` FROM **ANY** SINGLE TAP OF ONE LOOP.

The item I named to the CO as open: *the radius law has never been checked against the readout.*
Checked. **It fails, and the reason is structural rather than a bug.**

## 1. THE TEST IS NOT A FIT, AND IT IS CONTROLLED BOTH WAYS
`1 − e cos E` has exactly two nonzero DFT bins over a cycle: **DC and h=1.** Any `h≥2` falsifies it.
```
pure 1-0.3cos E      : DC=1.000000  h1=0.150000  max h>=2 = 7.167e-16   ACCEPTED
+ 0.02 cos 2E planted: DC=1.000000  h1=0.150000  max h>=2 = 1.000e-02   REJECTED
```
**The detector accepts the law and rejects a 2% perturbation, so it can fail.**

## 2. ⛔ THE MAGNITUDE `|xyz|` — FUNDAMENTAL IDENTICALLY ZERO
```
 seed   arm        DC        h1   max h>=2      nonzero harmonics    exact period
    *  sum/diff  ~0.6-1.3  0.00000  0.09-0.37   [2,4,6,8,10,12,14]        15
```
**h1 = 0.00000 on all ten arm/seed pairs; only EVEN harmonics; period exactly 15.**
⇒ `C¹⁵ = −I`, so `q → −q` after 15 ticks, and **`|xyz|` cannot distinguish `q` from `−q`.** Any
**even** function of the state is period-15 by construction, which **forces the fundamental to
vanish.** Not a defect — a consequence of the fold.

## 3. ⛔ THE POLE TAP `Re q` — DC IDENTICALLY ZERO
The record already said the radius belongs here: *"the SCALAR axis (radius) is carried by the POLE
PAIR… radius and direction come off DIFFERENT taps."* **I had used the DIRECTION tap's magnitude.**
```
CONTROL: Re(C^15 q) == -Re(q)   max |sum| 0.000e+00   -> the pole tap IS odd, period 30
 15 arm/seed pairs: DC = 0.00000 and h1 = 0.00000, content at h>=2
```
The pole tap clears the period-15 blocker **exactly** — and its **DC is identically zero**, which
is also forced: `C¹⁵ = −I` pairs every value with its negative, so
`Σ_{k=0}^{29} Re(C^k q) = Σ_{k=0}^{14} [Re(C^k q) − Re(C^k q)] = 0`.

## 4. ⇒⇒ THE RESULT: THE FOLD BLOCKS IT FROM BOTH SIDES
| observable | under the fold | consequence | measured |
|---|---|---|---|
| `\|xyz\|` (**even**) | blind to `q→−q` | period 15 ⇒ **h1 = 0** | `0.00000` |
| `Re q` (**odd**) | flips sign | antipodal cancellation ⇒ **DC = 0** | `0.00000` |

**`1 − e cos E` requires a nonzero DC *and* a fundamental. No single scalar observable of one
30-tick C-loop can supply both.** The parity that kills one kills the other.
⇒ **The radius must come from a COMBINATION of an even and an odd tap, or from a different
clock mapping** (e.g. the 30 ticks being a *double cover* — half a Keplerian revolution, so
`E = πk/15`, whose fundamental lands off the integer DFT bins entirely). **Both are hypotheses.
NEITHER IS MEASURED. I am not picking one tonight.**
⚑ This is the **clock-mismatch tell at its root** — the bell's *"every bug was a CLOCK-MISMATCH
bug, not physics"*. The carrier cycle is 30 ticks but `C¹⁵ = −I` makes it a **double cover**, so
the tick index is not the Keplerian clock and never was.

## 5. ⛔ WHAT THIS DOES **NOT** TOUCH
- **Not the physics.** M44–M48 are host-float derivations validated against true propagations
  (J2² ratios 0.4998/0.4999/0.5000; nodal rate 0.9987). **Unaffected.**
- **Not the pair form.** `|z| = 1 − e cos E` is a statement about the complex `z`, not about a
  carrier tap. What is falsified is **my assumption that a carrier tap IS that `z`.**
- **Not M60.** Planarity of the combination arms stands; this is the radius, not the plane.
⇒ **What is falsified is one of MY mappings, not the architecture and not the record.**

## 6. SCOPE
Host exact-integer carrier arithmetic; `a + b·φ` formed in float for the **measurement** only
(limbs in `[-2,2]`). Five seeds, three arms, 30 ticks. **No RTL change, no synthesis, no silicon.**
