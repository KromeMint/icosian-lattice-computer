> ⛔⛔⛔ **AUDITED AND PARTLY WITHDRAWN BY [`M22`](M22-AUDIT-OF-M21-THE-TRUTH-COLUMN-IS-WITHDRAWN-080752Z.md), `080752Z`.
> READ M22 BEFORE QUOTING SECTION 3 OF THIS FILE.** The `‖Δr‖ vs TRUTH` column is withdrawn — it
> measures a mean-motion rate error in my own harness initialisation, not either propagator. The
> `vs MODEL` column stands but is the **readout's** contribution, not the propagator's: the IAM
> and SGP4-class rows called the same `secular()` and `kep2cart()`, so the tick never advanced
> state. Non-accumulation is **upheld and strengthened** by M22 (slope over all 100 revolutions).
> Sections 0, 1, 2 — post-route numbers, the belt tap, the certificate — are **untouched.**

# M21 — POST-ROUTE NUMBERS, AND POSITION COMES OFF THE BELT TAP

`080727Z NOV 26` · supersedes M20's timing claims · appends to, deletes nothing from, M20

---

## 0. WHAT THIS MILESTONE CORRECTS IN M20

M20 stated verbatim *"Nothing has been placed, routed, or run on silicon — every number here is
OOC synthesis or host measurement."* That gap is now closed for both guidance engines, and
closing it **changed two numbers M20 reported and invalidated one comparison M20 did not
contain but I had begun.**

| claim in M20 | status | corrected value |
|---|---|---|
| `orbit_engine` 469.704 MHz | **synth-only** | **188.715 MHz post-route** |
| `perturb_unit` 570.451 MHz | **synth-only** | **473.934 MHz post-route** |
| "the native force field is +53 LUT of that, **zero timing cost**" | ⛔ **RETRACTED** | +53 LUT stands; the timing cost is **−48.8 MHz (−20.5%)** |
| 63.87 ns/orbit | scaled | **158.9 ns/orbit** at the routed clock |

The force model's "zero timing cost" was an artifact of comparing two *unrouted* designs:
at synthesis both arms report 469.704 MHz identically, because synthesis had no placement to
price. Post-route they separate.

---

## 1. POST-ROUTE, WITH THE GATES AND A POSITIVE CONTROL

Flow: `synth_design -mode out_of_context` → `create_clock 10.0 ns` → `opt_design` →
`place_design` → `phys_opt_design` → `route_design`. Script now **committed** at
`silicon/guidance/scripts/route_guidance.{tcl,sh}`.

⛔ **The positive control ran first and it is what makes the route numbers believable:** the
flow reproduced the recorded `080625Z` synthesis **exactly** — 1,379 LUT, 1,281 FF, WNS 7.871,
469.704 MHz — before any post-route figure was accepted.

| design | LUT | FF | DSP | BRAM | SRL | WNS | WHS | synth fmax | **post-route fmax** |
|---|---|---|---|---|---|---|---|---|---|
| `orbit_engine` W=21 NC=30 FORCE_EN=1 | 1,379 | 1,281 | 0 | 0 | 0 | +4.701 | +0.085 | 469.704 | **188.715 MHz** |
| `orbit_engine` W=21 NC=30 FORCE_EN=0 | 1,326 | 1,281 | 0 | 0 | 0 | +5.790 | +0.085 | 469.704 | **237.530 MHz** |
| `perturb_unit` | 294 | 177 | 0 | 0 | 0 | +7.890 | +0.118 | 570.451 | **473.934 MHz** |

All three: gates pass, **DSP cross-checked 0 by two independent instruments**
(`get_cells -hier -filter {REF_NAME == DSP48E2}` and `report_utilization`), hold met, zero SRL.
Derating is **2.49×** for `orbit_engine` and **1.20×** for `perturb_unit`.

⚑ `place_design` cost more than `route_design` recovered: 469.704 → 226.757 at place, back to
229.410 at route (defaults arm). The wall is **placement**, not routing.

### ⛔ A REPRODUCIBILITY HOLE FOUND AND CLOSED

No synthesis or route script for `orbit_engine` existed anywhere in the repo. The `080625Z`
synthesis was a heredoc in `/dev/shm` and is gone. The only surviving evidence of what
469.704 MHz was measured *under* was the preserved log, which records
`-generic W=21 -generic NC=30 -generic FORCE_EN=1`.

**That cost a wrong number before it was caught.** My first route passed no generics, built the
RTL defaults (**1,319 LUT**, smaller than *either* recorded arm), and I compared its fmax to the
1,379-LUT design and reported the difference as a correction. Both scripts are now committed so
this cannot recur.

---

## 2. POSITION IS THE Re=0 BELT TAP — AND IT WAS ALREADY WIRED

### 2.1 What I did wrong

M20's pointing figure (167 arcsec) came from searching **all 8,214,570 four-node subsets of the
600-cell for numerical conditioning** and picking exactly-orthonormal 4-frames such as
`(26,60,76,118)`. That is a basis **I chose by a criterion I invented.**

The architecture already names the position tap: **one Re=0 node per tick loop**. And
`rtl/manip216_top.sv` already wires it, with a comment on the line:

```systemverilog
  always_ff @(posedge clk) begin
    if (rst)          phase <= 8'd0;
    else if (run)     phase <= (phase == 8'd29) ? 8'd0 : phase + 8'd1;   // THE FREEZE
  end
  assign tap0 = inj_s[   0*NB +: NB];      // literal taps, one per orbit family
  assign tap1 = inj_s[  45*NB +: NB];      // an Re=0 node          <- THE BELT TAP
  assign tap2 = inj_s[ 119*NB +: NB];      // the antipode of slot 0
```

Its own header reads *"NO ADDRESSED READOUT. The console selects a LAG, not a node."* The freeze
is the `run` gate on a mod-30 phase counter. **Both mechanisms I proposed to build were built.**

### 2.2 The prediction, stated before the code ran

Every belt node has `Re = 0`. Four vectors in the `Re=0` hyperplane **cannot span R⁴** — at most
R³. If the belt is the position observable that is not a defect: **physical position *is* a
3-vector and R³ is exactly what the Re=0 subspace is.** So: the belt spans rank 3; the minimal
tap spans rank 3; four taps therefore determine a 3-vector with **one redundant equation**, and
that redundancy is a free consistency certificate; and the **scalar axis (radius) rides the pole
pair**, which the console already taps separately as `tap0`/`tap2`.

### 2.3 Measured on his codebook — `silicon/guidance/tg_belt_readout.py`

```
tick loops                     : 4 of size 30
Re=0 belt                      : 30 nodes      per loop {0:4, 1:6, 2:6, 3:14}
node 45 loop 0 · 47 loop 1 · 49 loop 2 · 52 loop 3      all Re=(0,0), all four loops covered
ways to pick one belt node per loop = 2016  (= 4*6*6*14)        <- reproduces his 231330Z

[PASS] the whole 30-node belt spans EXACTLY rank 3                    rank 3 of 4
[PASS] the minimal tap [45,47,49,52] spans EXACTLY rank 3             rank 3 of 4
[PASS] the POLE PAIR carries the scalar axis, rank 1                  node 0 = (-2,0), 119 = (+2,0)
[PASS] CONTROL: swap one belt node for a pole -> rank jumps to 4       a scalar contaminates the read
```

All four predictions confirmed, and the control fires — so rank 3 is a property of the belt, not
of my solver.

### 2.4 ⇒⇒ THE CERTIFICATE IS FOUR LITERALS IN THE ICOSAHEDRAL ALPHABET

The redundant equation is a null vector of the 4→3 map. Verified in **exact ℤ[φ] integers**, all
four quaternion components:

```
n = [1, -phi, 1, -1]        sum_i n_i * b_i == (0,0) in EXACT Z[phi], every component
```

The null space of a rank-3 map on four vectors is **1-dimensional**, so that relation is
**unique up to scale — there is exactly one certificate.** It is not fitted, not stored, not a
table, and contains no value outside `{1, φ}`. By *"a constant is only free as a literal in the
source"* it costs an add/sub tree and no multiplier. **It is a verdict with no reference arm and
no stored copy** — the same property `rtl/dipole_cert.sv` was built for.

### 2.5 Pointing, as a function of limb width

```
     K  limb bits    worst err     mean err   worst @ 7000 km
     16         13     264.112"      97.582"      8,963.146 m
     24         18       6.049"       2.265"        205.286 m
     32         24       0.119"       0.044"          4.037 m
```

**0.119 arcsec on 24-bit limbs**, against 167 arcsec for the conditioning-picked frame in M20.
Control: the best single belt node over 300 targets is **1.085°** — the *tap set* is the
mechanism, not the width.

⚑ The ladder rests on `F[k+1] − F[k]·φ == (−1)^k·φ^(−k)`, **verified exact in ℤ[φ] integers for
k = 1..119** (spot check k=40: `(165580141, −102334155)`, limb for limb). Precision is **~1 bit
per bit of limb width.**

---

## 3. IAM vs ESTABLISHED PROPAGATORS — identical ICs, forces, spans

`silicon/guidance/tg_belt_compare.py`. ICs: a=7000 km, e=0.001, i=51.6°, RAAN=argp=M₀=0.
IAM reads **position off the four belt taps with ℤ[φ] weights, radius off the pole-pair ladder,
phase off the secular carry accumulator, at a frozen tick.**

⛔ **TWO REFERENCES, BECAUSE ONE CANNOT SEPARATE MODEL ERROR FROM REPRESENTATION ERROR.**
`TRUTH` = full-J2 RK4, converged (demonstrated: 20k→40k steps move the state 0.000000 m).
`MODEL` = the exact secular-only solution in double precision — **the dynamics both the IAM
engine and the SGP4-class propagator implement.** Reporting only-vs-TRUTH would charge the
lattice for a modelling choice every analytic propagator makes.

| span | propagator | ‖Δr‖ vs TRUTH | ‖Δr‖ vs MODEL | ‖Δv‖ vs MODEL (m/s) | wall |
|---|---|---|---|---|---|
| 1 orbit | **IAM (belt tap, K=32)** | 54,865.9 m | **0.543 m** | 0.002866 | 258.9 µs |
| | SGP4-class analytic | 54,866.0 m | 0.000 m | 0.000000 | 20.7 µs |
| | Cowell RK4 1000/orbit | 0.0 m | 54,866.0 m | 59.308 | 3,966 µs |
| 10 orbits | **IAM** | 548,517.7 m | **1.272 m** | 0.001427 | 224.1 µs |
| | SGP4-class | 548,518.2 m | 0.000 m | 0.000000 | 18.0 µs |
| | Cowell | 0.0 m | 548,518.2 m | 592.924 | 39,227 µs |
| 100 orbits | **IAM** | 5,345,388.4 m | **1.659 m** | 0.002609 | 226.9 µs |
| | SGP4-class | 5,345,387.9 m | 0.000 m | 0.000000 | 17.5 µs |
| | Cowell | 0.7 m | 5,345,388.6 m | 5773.367 | 382,001 µs |

**THE DECOMPOSITION IS THE RESULT.** IAM and SGP4-class agree against physical truth to **0.5 m
out of 5,345 km** at 100 orbits. That agreement is the proof the 5,345 km is **the shared
secular-only J2 model**, not a lattice property. The lattice's own contribution is the MODEL
column: **0.543 m at one orbit, 1.659 m at a hundred.**

### 3.1 It does not accumulate — with a working positive control

⛔ A single sample cannot answer "does it grow": quantisation error is a fresh draw per epoch, and
my first attempt at this column bounced 0.52×–4.55× on exactly that noise. Measuring the
**distribution** over 120 epochs inside revolution 1 against 120 inside revolution 100:

```
   K  bits | rev 1 max  rev 1 mean | rev 100 max rev 100 mean | accumulates?
  16    12 | 8,977.653   3,529.967 |   9,012.664    3,775.862 |      NO
  24    17 |   181.767      73.914 |     149.796       66.237 |      NO
  32    23 |     3.427       1.489 |       4.276        1.576 |      NO
  36    25 |     0.578       0.202 |       0.542        0.228 |      NO
  POSITIVE CONTROL -- Cowell RK4 vs TRUTH: 0.0016 m -> 0.0215 m -> 0.7262 m   <- THIS one grows
```

Identical at every width. **Accuracy is a width choice, not a step-size tradeoff** — the tick is
a permutation, not an integration. **25-bit limbs give 0.58 m worst case.**

### 3.2 Timing

**IAM is flat with span** — 258.9 µs at one orbit, 226.9 µs at a hundred. Cowell is linear:
3.97 ms → 382 ms, **96×**. SGP4-class is also flat and 12× faster *in Python*, because IAM's row
performs the four-tap solve and four ladder snaps in interpreted code — work that is wires in
hardware. **All wall times are host Python and compare only to each other.**

---

## 4. ⛔⛔ WHAT IS NOT ESTABLISHED

* **The four-tap readout is not in RTL.** `manip216_top.sv` wires **one** belt node (45); the
  other three are a host model. Position is a simultaneous cross-section of all four banks, so
  the console currently reads 1 of 4. The build is three literal wires plus the `[1,−φ,1,−1]`
  certificate tree — no mux, no decode, no address.
* **Above K≈36 the measured error worsens** (0.578 m → 6.524 m at K=44). That is a **host
  floor, not the ladder**: limbs reach 31 bits and `a + b·φ` evaluated as a double has
  ulp ≈ 2.4e-7, which is 1.7 m at 7,000 km. In hardware the limbs stay integers and are never
  evaluated as a float, so the engine has no such floor — **but it has not been measured past
  it.**
* **To beat SGP4-class on accuracy you need short-period terms, and they are not implemented.**
  Today the engine *matches* SGP4-class and adds a bounded ~1 m. Short-period J2,
  density-varying drag, moving third body, SRP with eclipse: all state-dependent, none built.
* **`orbit_engine` holds its state in 1,281 fabric flip-flops** — 240 × 21-bit lanes in
  `fib_lane_shift`, with no generated reference arm. `arch/rtl/residual_taps.sv` already states
  the correct form in its own header: *"the down arm need not be stored… the base is
  GENERATED… residual[n] = up[n] − base(n) limb-wise in ℤ[φ]. **One state, not two.**"* The
  stored quantity should be the sparse difference, not the field. **This is unaddressed.**
* **`0 DSP` is not a nativity test.** `finder72` is 0 DSP *and* 42,437 LUT with the multiplier
  inlined. `orbit_engine` does pass the real check — its RTL component report is Adders,
  Registers and Muxes with no multipliers — but it passes **on that evidence, not on the DSP
  count.**
* **Nothing is on silicon.** The KV260 is stowed and powered off. No bitstream, no board power,
  no ops/J for any guidance RTL.
* `silicon/guidance/tg_statevector_compare.py` is **RETRACTED in its own header and kept**: its
  IAM row and SGP4 row were the same code. Superseded by `tg_belt_compare.py`.

---

## 5. NEXT, IN ORDER OF WHAT IS BLOCKED ON WHAT

1. **Four-tap belt readout in RTL** — extend `manip216_top`'s `tap1` to `{45,47,49,52}` and add
   the `[1,−φ,1,−1]` certificate. Three wires and an add/sub tree; needs no new physics.
2. **Generated reference arm in `orbit_engine`** — store the sparse difference, not the field.
   This is the only item that attacks the 1,281 FF fabric store.
3. **Short-period perturbation terms** — the real physics gap, and the only route to beating
   SGP4-class rather than matching it.
4. Measure past the host precision floor by keeping limbs integral end to end.
