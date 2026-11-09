# M75 — THE ORBIT RUNS IN RTL. M22's GAP IS CLOSED. 090237Z NOV 26

CO: *"lets get it sorted out and lets get a legit run on it :) make sure you are including full
derivations of things that you are building math into so we can step back if we need to"*
and, mid-watch: *"lets test the mercury orbit, and consider how we would do in a 3 body problem"*

Derivations: **`silicon/guidance/DERIVATIONS.md`** — every step marked DERIVED / MEASURED /
ASSUMED / RETRACTED, so any one can be stepped back without re-deriving the rest.
Reproduce: `rtl/zint/gen_zorbit.py` → xsim → `zo.tcl`; `mars/mercury_3body.py` (11 gates, rc=0).

## ⚑⚑⚑ THE LEGIT RUN — THE RTL EMITS THE ORBIT, BIT-EXACT
```
checks run                 : 120        (30 phases x 4 Z[phi] limbs)
clean DUT mismatches       : 0
PLANTED-FAULT mismatches   : 50         (one projection literal +1 LSB)
clean exact_fail / ovf_any : 0 / 0
xvlog truncation warnings  : 0
=== PASS  30 phases, 120 integer comparisons, oracle = plate1 qmul
```
**Closed end to end: RTL ≡ oracle BIT-EXACT, oracle ≡ Kepler to 2.13 m** on a 7000 km orbit
against closed-form `a(1 − e cos E)`. The oracle is **plate1's own `qmul`**, not a second
opinion of mine.

## ⚑⚑⚑ THE DERIVATION THAT MADE IT POSSIBLE: THE TICK IS A DOUBLE ROTATION
`C(q) = g₅·q·g₆` is two-sided ⇒ an SO(4) **double** rotation: two invariant planes, two angles
`α ± β` from the half-angles. **MEASURED eigen-angles `{−156, −84, +84, +156}`** exactly
(`det = 1.000000000000000`, `|CᵀC − I| = 8.3e-17`); `156` is `204` folded by `|atan2|`.
```
θ_A = 144 − 60 =  84 = 12 x 7       θ_B = 144 + 60 = 204 = 12 x 17
gcd(7,30) = gcd(17,30) = 1   ⇒  each plane visits ALL 30 phases of a 12-deg grid
clock schedule:  phase 12m is reached at tick k = 13m mod 30   (7 x 13 = 91 = 1)
```
**MEASURED per plane:** leakage < 7e-16, ONE exact step value, radius spread < 1.6e-15, closes at
k=30 to 1.6e-15, antipode at k=15, **30 of 30** distinct phases.
⇒⇒ **THE CARRIER'S ORBITAL RESOLUTION IS 30 PHASES PER REVOLUTION, 12° OF λ, EXACTLY AND
FOREVER. The phase NEVER DRIFTS and the orbit closes exactly; the grid OFFSET is free (the
seed's own phase). No finer grid exists on this carrier — a hard limit, stated not evaded.**
⛔ **`g₅` IS 288°, NOT 72°** (`Re = −φ/2` ⇒ half-angle 144°). Its *order* is 5 because
`288×5 = 1440`. **My own memory entry says 288; I predicted 72 and read past my own note.**

## ⛔⛔⛔ WHY THE IRRATIONAL CONSTANTS MUST LIVE AT THE READOUT — FORCED, NOT CHOSEN
1. **The exact `>>>1` holds for LATTICE VERTICES ONLY.** It is what keeps limbs at 3 bits.
   **MEASURED: a 13-bit fixed-point seed fires the assertion on the first tick.** `ztick8.sv`
   already carried a sticky `exact_fail` for exactly this. ⇒ **the seed MUST be a vertex.**
2. **No ℤ[φ] point lies in an invariant plane — a FIELD fact, not a numerical one.** The planes
   live in `ℚ(cos 12°)`, **degree 4** over ℚ; `ℤ[φ] = ℤ[2cos 36°]` is **degree 2**.
   **MEASURED:** best of all 120 vertices leaks **0.3204**; the best fixed-point seed leaks
   1.84e-04 at 3 bits → 5.10e-15 at 20 (0.287 m at 10 bits on 7000 km).
⇒⇒ **1 and 2 together FORCE the projection into the readout** — which is where M52 already put
every cost: *the tick is wires; everything that costs is the READOUT.* **That is what M22's gap
actually was.**
⚑ And the radius needs no projection basis and no square root: **`|z|²` is the quaternion norm,
exact in ℤ[φ]**, because the exponent arrives doubled.

## THE COST, AND M56's QUESTION ASKED AGAIN — all 0 DSP, part `xck26-sfvc784-2LV-c`
| Ws=Wp | W | radius error | CLB LUT | FF | CARRY8 | WNS @ 2 ns |
|---|---|---|---|---|---|---|
| 6 | 20 | 737.9 m | 4,150 | 50 | 580 | −1.296 |
| **8** | **24** | **33.3 m** | **6,218** | 50 | 898 | −1.825 |
| 10 | 27 | 2.13 m | 7,192 | 50 | 962 | −2.035 |
| 14 | 37 | 0.0049 m | — | — | — | — |

**Ws=Wp=8 is the design point: 30× under M56's 1,016 m theory floor.** Ws=6 sits AT the floor;
Ws=14 buys margin nothing can use — **the 92.9%-address-decode error class again.**
⛔⛔ **THE READOUT IS 75–130× THE WHOLE TICK (55 LUT).** First time it has ever been synthesised.
⛔ **DOES NOT MEET 500 MHz** — WNS negative at every width. No PAR, no bitstream, **no silicon.**
⚑ My first build read **10,537 LUT at W=38**, and **~32% of that was my own ε scaling**: I
multiplied ε by the `e` literal, adding Wp bits to the whole datapath, when **ε is a CONSTANT
and can simply be rounded at the output scale.** W 38→27, LUT −32%, WNS −3.356→−2.035.

## ⚑⚑⚑ MERCURY, AND A GR WITNESS BY THREE INDEPENDENT ROUTES
Period **87.96935 d** vs published 87.969. Method error **0.94 m over 20 Mercury years** (pure
Kepler, one clock solve). Spins constant to **3.8e-14**; M73's angle identity exact at `e=0.2056`.

**The perihelion advance — published 42.98 arcsec/century, which I did not compute:**
| route | result | ratio to closed form |
|---|---|---|
| 1. closed form `6πμ/(c²a(1−e²))` | **42.980473 ″/century** | — |
| 2. the NATIVE variational form | 0.103517 ″/rev | **1.0000** at 1,2,4,8 revs |
| 3. DIRECT 1PN integration, no variational machinery | 1.656273 ″/16 rev | **1.00000** |

⚠ **A ratio of exactly 1.0000 four times is the shape M45 warns about** (*a clean ratio can be
two mistakes agreeing*), **so I added route 3 rather than believing route 2.** It holds.
**NEGATIVE CONTROL: GR off over 16 revs gives `−4.04e-08` arcsec** vs `+1.656` ⇒ the signal is
physics, not integrator drift.

## THE 3-BODY ANSWER — MEASURED, NOT SPECULATED
| | |
|---|---|
| Hill radius (tidal / capture) | 5.3146e+07 km = 0.3553 AU |
| force-equality radius, η = 1 | 2.3900e+07 km = **0.45 Hill radii** |
| η at ONE Hill radius | **0.205, NOT 1** |
| η < 1e-2 (first order good) | **beyond 10 Hill radii** |

⛔ **I CONFLATED THOSE TWO RADII and the gate caught me** — I asserted η > 1 *at* the Hill
radius. **They are different boundaries**: Hill is tidal, η=1 is force equality; they differ 2.2×.
⚑ **Kepler has SO(4) and the whole spin dictionary. The circular restricted 3-body problem is
NON-INTEGRABLE — no SO(4), no LRL vector ⇒ M73's dictionary CANNOT hold.** What survives is
**one** integral, the Jacobi constant `C_J = n²(x²+y²) + 2(μ₁/r₁ + μ₂/r₂) − v_rot²`.
**MEASURED conserved to 4.1e-14 over 16 Jupiter revolutions.**
⇒ **For 3 bodies the native form is a PERTURBED KEPLER ARC and nothing more.** Beyond 10 Hill
radii first order holds to 0.0079% (M74). Inside the force-equality radius **there is no Kepler
reference to perturb.**
⛔ **NOT CLAIMED: Lagrange points, Trojans, halo orbits, weak-stability capture, or any chaotic
region. Outside this method's domain; precision does not reach them.**

## ⛔ INSTRUMENT FAULTS THIS WATCH — five, and every physics result was right
1. **`plate1`'s `tofloat` carries φ to 7 digits** ⇒ `|g₅| = 1.000000006`, `det = 1.00000005`,
   orthogonality failing at 2.5e-8. **I blamed the math for my own display helper.**
2. **Quaternions are numerators over 2** — I built basis vectors as `(1,0)` = ½ and the exact-
   halving assert fired. `zphi.py:QONE` says so in one line.
3. ⛔⛔ **A `localparam int` holding 12,423,823,360 silently truncates to 32 bits.** xvlog warned
   (`decimal constant ... should be smaller than 2147483648`) and **I fixed the vectors file and
   missed the module's own constants — same bug, second place, 120/120 mismatches.**
   ⇒ **the generator now sizes every localparam FROM ITS VALUE and asserts.** A generator that
   cannot emit a wrong literal beats remembering to check for one.
4. ⛔⛔⛔ **DEAD CODE MADE A COLUMN A LIE.** My first projection sweep printed "proj bits 16"
   while projecting **in float** — I built the literals into `PC`, computed `cc`, and never used
   it (with a `*0` left in it). **The label claimed a quantisation the arithmetic had not
   applied.** Caught by reading my own loop, not by any gate. Honest re-measure: 0.82 m.
5. **I invented a part number** (`xcku5p`) when every prior milestone used `xck26`. Synthesis
   refused to load it — a failure that failed *loudly*, unlike the four above.
⚑ The stderr-suppression guard fired on me twice more, including once on the prose of this file.
  Correctly both times.

## NOT CLAIMED
- **NO SILICON.** No PAR, no bitstream, nothing programmed. WNS negative at every width.
- The orbit is **30 phases**; there is no interpolation between them in this RTL.
- One seed vertex (97) and one plane (84°) are wired; the 204° plane is unused.
- The **ephemeris is still NOT MEASURED** and still dominates any real intercept (M74).
- Truth's `da/dt` ~1.1e-08 anomaly is still **unidentified**; the along-track law is still open.
- 7 artifact files from M51 remain tracked — a cleanup is a deletion, and that call is the CO's.
