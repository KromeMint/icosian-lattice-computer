# THE PROPAGATOR, ACTUALLY STEPPED ON THE LADDER — `080445Z NOV 26`

`silicon/guidance/tg_propagate.py` · `=== ALL PROPAGATOR CHECKS PASS ===`
Companion to `00_TELEMETRY_GUIDANCE`, which measured only that the **primitives close.**
This one **steps an orbit** and prices it.

## ⇒⇒ THE VERDICT: ANGULARLY EXACT, RADIALLY COARSE

**The angular half is exact and free.** The label returns **120/120** after 30 ticks, the
invariant `Re⟨q,Cq⟩` has **zero** drift, propagation **is** the tick — 0 LUT.

⛔ **The radial half is quantized by the rung ratio, and φ's ladder is coarse.**

| clock | e=0.00 | e=0.10 | e=0.30 | e=0.60 |
|---|---|---|---|---|
| h30 | 23.61% | 24.90% | **21.21%** | 22.23% |
| h180 | 23.61% | 27.01% | **26.19%** | 26.20% |
| h1080 | 23.61% | 27.15% | **27.05%** | 27.06% |

⛔ **MORE ANGULAR RESOLUTION MAKES IT WORSE, NOT BETTER** — h30 21.21% → h180 26.19% →
h1080 27.05% at e=0.3. Denser angular sampling finds worse mid-rung positions. The radial
axis is quantized by the **ladder**, and the clock family cannot touch it.

## ⛔ TWO OF MY OWN ERRORS, BOTH CAUGHT BY MY OWN GATES

**1. I asserted finer clocks were *equal* (within 2%).** They are not — the error **increases
monotonically**. Both readings support "angular resolution does not fix radial quantization",
but the gate failed my sloppy phrasing and I restated it to the measured direction.

**2. I wrote the ladder bound as `(b−1)/(b+1)` and every measurement EXCEEDED it.**
The correct bound is **√b − 1**: at the log midpoint the neighbours are `bᵐ` and `bᵐ⁺¹`,
relative distance up is `√b−1`, down is `1−1/√b`, and the larger is what a round-in-log
snap can hit.

| base | ratio | my wrong bound | **correct √b−1** | measured e=0.6 |
|---|---|---|---|---|
| φ | 1.61803 | 23.61% | **27.20%** | 26.20% |
| 2 | 2.00000 | 33.33% | **41.42%** | 40.15% |
| √φ | 1.27202 | 11.97% | **12.78%** | 12.51% |
| φ² | 2.61803 | 44.72% | **61.80%** | 58.96% |

## ⛔ THE CONTROL ON THE LADDER ITSELF — is φ doing work here?

**No, not for range.** `√φ` **12.51%** < `φ` **26.20%** < base-2 **40.15%** < `φ²` **58.96%**.
**The error is set by the rung ratio and nothing else** — φ is not special for radial accuracy,
it is simply the ratio this ladder happens to have. ⇒ **A finer ladder (√φ rungs) measures less
than half the error.** Whether this machine's shells **provide** half-exponents is a **design
question I have NOT measured and will not assume.**

## CLOSURE

The exponent walk is **periodic over one revolution — net drift 0** at every clock depth and
both eccentricities tested. No secular radial drift.

## ⇒ WHAT THIS MEANS FOR A GUIDANCE ENGINE

**Right shape for:** attitude, phase, plane change, timing, range-RATE, and orbit
determination (Gauss-Newton, **exactly 0 residual** at cond(G) = 4.09×10⁹).
**Wrong shape, as built, for:** absolute range — 27% worst-case quantization.

## ⛔ STILL NOT MEASURED
* Nothing here ran on silicon. Host Python only — no synth, no route, no device.
* Whether the 600-cell's shells supply sub-φ radial rungs.
* `chiral_finder`: **0 bytes in 30 minutes. NOT MEASURED.**
