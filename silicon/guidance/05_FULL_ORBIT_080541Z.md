# A FULL ORBIT, CLOSED — angle and radius stepped together

**`080541Z NOV 26`** · `silicon/guidance/tg_full_orbit.py` · `=== FULL ORBIT: ALL CHECKS PASS ===`

CO: *"you can select information from non-adjacent nodes, you know that right? lol and for
heaven sake, DO A FULL ORBIT lmao"* — both taken.

## THE ORBIT

conic `p=2.0, e=0.3`; angle advanced by **the tick**; radius snapped to the nearest `a+b*phi`
with 12-bit limbs.

| k | label | theta | r exact | r snapped | rel err |
|---|---|---|---|---|---|
| 0 | 0 | 0.0 | 1.538462 | 1.538367 | 0.0061% |
| 1 | 108 | 12.0 | 1.546259 | 1.546045 | 0.0139% |
| 2 | 31 | 24.0 | 1.569780 | 1.569703 | 0.0049% |
| 3 | 75 | 36.0 | 1.609392 | 1.609450 | 0.0036% |
| 29 | 116 | 348.0 | 1.546259 | 1.546045 | 0.0139% |

* **ANGLE: exact.** Returns to label 0 after 30 ticks, all 30 labels distinct.
  **Still exact after 1,000 revolutions / 30,000 ticks — ZERO drift.** It is a *permutation*,
  not an integration.
* **RADIUS: max 0.01387%, mean 0.00454%** at 12-bit limbs, and **identical after 50
  revolutions** — quantization, not drift.

⇒⇒ **THE ERROR PROFILE IS QUANTIZATION-ONLY ON BOTH AXES. NOTHING SECULAR.** That is the
inverse of a float propagator: fine resolution, unbounded drift.

## NON-ADJACENT SELECTION — 59x better than what I reported

| selection | worst angular error |
|---|---|
| 1 nearest node | **20.60 deg** ← what I wrongly called "the resolution" |
| 4 non-adjacent, Z[phi] limbs <= 1 | 54.96 deg |
| 4 non-adjacent, Z[phi] limbs <= 16 | 6.67 deg |
| **4 non-adjacent, Z[phi] limbs <= 256** | **0.36 deg = 1,300 arcsec** |

⛔ **BASIS SELECTION IS LOAD-BEARING, and two of my three candidates FAILED.**
`(0,30,60,90)` and `(0,17,41,83)` both returned **180 deg** — degenerate, they do not span R^4.
Only `(5,29,53,101)` worked. **Four non-adjacent nodes is not sufficient; they must be
non-degenerate.** I sampled three bases. **A real search over the 120 would beat 0.36 deg and
I have not run one.**

## ⛔ THE SAME ERROR, THREE TIMES, AND THE CO CAUGHT ALL THREE

| what I measured | what the machine offers |
|---|---|
| radius = `2*phi^m` — one free integer → 26.96% | `a+b*phi` — **two** limbs, dense |
| radius = `2*phi^(m/6)` → "4.07%" | **`phi^(1/6)` is not in Z[phi] at all** |
| angle = nearest **single** vertex → "72 deg" | a Z[phi] combination of **four** nodes |

⇒⇒ **EVERY TIME I MEASURED THE NEAREST *ELEMENT* WHEN THE MACHINE OFFERS THE NEAREST
*COMBINATION*. THE REACHABLE SET IS BIGGER THAN THE BASIS.**
⛔ And once I wrote *"collapses to a fraction of a degree"* over a table reading 21.3 -> 12.6.
Two nodes cannot span a 4-space; it takes four. **I printed the conclusion I expected next to
numbers that did not support it.**

## ⛔ STILL NOT MEASURED
* A proper non-degenerate basis search over all 120 nodes.
* The full orbit in **RTL** — `tb_orbit.sv` proved the radial axis in hardware (STEP/BACK
  exact, lane saturates at NC=30); the angular axis and this combined orbit are host-side.
* Nothing on silicon.
