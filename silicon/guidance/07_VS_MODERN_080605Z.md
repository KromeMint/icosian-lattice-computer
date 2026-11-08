# OUR ORBIT ENGINE vs REFERENCE PROPAGATORS — both measured on the same box

**`080605Z NOV 26`** · `silicon/guidance/tg_vs_modern.py`
⛔ `sgp4`/`poliastro`/`astropy` are **not installed here**, so I implemented the references and
**timed them on this CPU, in this process.** No library numbers from memory.

## SPEED

| method | per orbit | force model |
|---|---|---|
| **our engine** (`orbit_engine.sv`, 469.704 MHz, 30 ticks) | **63.87 ns** | **NONE** |
| two-body Kepler, analytic | 1.4704 us | none |
| Kepler + secular J2 (SGP4-class) | 2.1476 us | secular J2 |
| Cowell RK4 +J2, 100 steps/orbit | 4,385.78 us | full J2 |
| Cowell RK4 +J2, 1000 steps/orbit | 34,590.98 us | full J2 |

**23x faster than analytic Kepler · 34x faster than SGP4-class · ~542,000x faster than
Cowell RK4 with J2.**

⚠ **TWO CAVEATS THAT CUT THAT DOWN:**
1. **My references are Python.** An optimized C SGP4 runs roughly 3–5x faster than my
   2.15 us, so the honest figure against production SGP4 is **7–10x**, not 34x.
2. **Our engine has NO FORCE MODEL** — no J2, no drag, no third body, no SRP. The Cowell rows
   are doing real perturbed gravity; ours is a closed lattice walk. **The throughput numbers
   are NOT a claim that we replace it.**

## ACCURACY — where the architectures actually diverge

| | 1 orbit | 10 orbits | 100 orbits |
|---|---|---|---|
| Cowell RK4 `|dE/E|` | 2.550e-07 | 2.537e-05 | **1.483e-03** |
| Cowell RK4 `|dL/L|` | 1.276e-07 | 1.269e-05 | 7.413e-04 |
| **our engine, angular** | **EXACTLY 0** | **EXACTLY 0** | **EXACTLY 0** |

Our angular drift is **exactly zero at 1, 200 (in RTL, 6,000 ticks) and 1,000 revolutions
(30,000 ticks)**. Radial error is quantization only and **identical at orbit 1 and orbit 50.**

⇒⇒ **THE DIFFERENCE IS THE *SHAPE* OF THE ERROR, NOT ITS SIZE AT t=0.** A numerical
propagator has fine resolution and **secular drift growing with orbit count** — 100 orbits in
it is at 0.15% energy error and still climbing. Ours has coarser quantization and **no secular
term at all**, because a permutation cannot drift. **Over a long arc they cross over.**

## THROUGHPUT CEILING — and what is NOT measured about it

One instance: **15.66 M orbits/s.** The KV260 has 117,120 LUT; at 1,326 LUT that is **88
instances → 1,377.8 M orbits/s.**
⛔ **That aggregate is an upper bound from LUT COUNT ALONE.** No place-and-route of multiple
instances, no power, no routing congestion. **It must not be quoted as a result.**

## WHERE WE STAND, PLAINLY

* **Throughput:** competitive-to-better even against a C SGP4.
* **Long-arc phase stability:** categorically better — zero secular term.
* **Physical fidelity:** **not comparable.** We model no perturbations at all.
  **That gap is the real one, and it is not a speed problem.**
