# Icosian Lattice Computer

An **exact arithmetic machine over the golden-ratio field ℤ[φ]**, built around the
**binary icosahedral group (2I) / unit icosians** — the 120-element structure that
generates the **E8 lattice**. This repository contains the hardware (SystemVerilog RTL),
a programmable machine and language (Python), the results of **running the core operation
on real FPGA silicon** (AMD Kria KV260 / xck26), and a growing set of exact,
simulation-verified engines built on the same carrier: a **persistent memory substrate**,
a **chiral (left/right) operator sector**, and a first **benchmark** (a prime sieve).

The central operation is the group tick **C(q) = g₅·q·g₆** on the 120-vertex carrier,
in exact ℤ[φ] arithmetic (no floating point, no rounding). C has order 30, so
**C¹⁵ = −I** (antipode / the fold) and **C³⁰ = +I** (identity) — a reversible, closed,
finite group action. The same C both **routes** data between nodes (a permutation — WHERE)
and **transforms** the exact golden value (arithmetic — WHAT).

## What is proven, and where

Everything is exact and deterministic, so **simulation is bit-identical to silicon**;
each row states how it was checked. "Verified in simulation" ⇒ a settled fact on-silicon;
only timing / power / physical execution are board-gated.

| Claim | Status | Evidence |
|---|---|---|
| C¹⁵ = −I, all 120 nodes (permutation) | **verified on silicon** | ILA capture, 1024/1024 samples bit-match an independent simulation reference |
| fmax of the exact tick | **measured on silicon** (two routes) | ~30 MHz single-cycle; **~90 MHz pipelined** (3×) |
| Correctness under optimization | **verified at each step** | negative-controlled sim gates + silicon re-verification for every variant |
| C¹⁵ = −I on the **arithmetic** tick (`golden_tick`, value-exact) | **verified in sim** | all 120 vertices, exact at W=32 **and** W=16 (the normalized path) |
| **Persistent memory substrate** (write → circulate → recall) | **verified in sim** | bit-exact recall after C³⁰=I; a 120-word × 32-bit image + ASCII message over 3 periods |
| **Chiral sector** SU(2)_L × SU(2)_R | **verified in sim** | 7200 two-sided ops; the magnitude-preserving sub-sector is A₅ (60 conjugations) |
| **Fold-parity ECC** (free per-node integrity) | **verified in sim** | antipodal `q ↔ −q` invariant holds every tick; single-cell faults detected |
| **Benchmark #1** — wheel-30 residue sieve | **verified on silicon** | KV260/xck26: ILA mark-bitmap bit-exact to sim, 30/30 survivors; 3.1% LUT, timing MET @25 MHz (fmax ~38), 2.51 W |
| **Capstone** — WHERE = WHAT on one C | **verified in sim** | golden datums transported by the arithmetic tick; value folds at t=15, recalls at t=30 |
| A programmable machine (register ISA + control flow) | **runs in emulation** | factorial / fibonacci on the golden ALU |
| A declarative exact-algebra language (PRIME) | **runs in emulation** | x²=1+x → φ, quadratics, √2, exactly |

**Honestly scoped:** the *arithmetic primitive* is validated on the fabric. The memory
substrate, the chiral sector, the sieve benchmark, and the capstone are **simulation-verified**
(exact ⇒ sim ≡ silicon) and await a board re-plug for timing/power and a physical run; the
programmable ISA machine and the language run in emulation on a CPU. The differentiator of
this machine is **exact algebraic computation over ℤ[φ]** and **memory in the geometry**
(reach = storage, self-certifying via the fold), not raw universality or wall-clock speed.

## Layout

- `rtl/` — the golden ALU (`golden_mul`, `golden_add`, `golden_qmul`), the arithmetic tick
  (`golden_tick`), the permutation tick (`prime_group_tick`), the in-place 120-node machine
  (`golden_machine`), the seam plate, the register-ISA CPU (`golden_reg_cpu`), and the
  pipelined / SIMD variants (`*_p`, `*_p2`, `*_p3`, `*_simd`).
- `tb/` — testbenches (differential vs an exact oracle; the scan-15 = −I assertion).
- `sim/` — `Makefile`, generators, cocotb harness, generated carrier data.
- `machine/` — the Lattice-Machine ISA emulator + cost model; the PRIME language.
- `compiler/` — cost/benchmark tooling and the carrier bridge.
- `silicon/` — KV260 bitstreams, the JTAG bring-up recipe, ILA captures, and verification
  scripts (see `silicon/RESULTS.md`).
- `silicon/coresident/interferometer/` — the simulation-verified engines: the memory
  substrate (`memory_top`, `select_cpu`, `magnitude_cpu`), the chiral sector
  (`chiral_cpu`, `conjugation_cpu`, `chiral_mesh`, `parity_mesh`, `antipode_mesh`),
  benchmark #1 (`sieve_top`, `sieve_ref.py`), the capstone (`capstone_top`), and the
  `C¹⁵=−I` arithmetic-tick signing (`tb_c15_sign`). Each `*_SIM.txt` / `*_EXPLAINER.md`
  records how to reproduce it and what it shows; `BOARD_READINESS.txt` lists what is signed
  in sim vs board-gated.
- `docs/reports/` — the human-readable project, silicon-milestone, and phase reports.

## Reproduce

**Complete open-source and recorded-silicon reproduction:**
```
make reproduce
```

This regenerates the carrier, runs all Python and RTL checks, verifies every committed
ILA capture (including expected overclock failures), validates artifact hashes, and checks
that executable paths do not escape the repository.

**The co-resident engines** (memory / chiral / sieve / capstone) each reproduce with a
single `verilator` line given at the top of their `*_SIM.txt` in
`silicon/coresident/interferometer/`.

**Fresh silicon** (Vivado + KV260): `make silicon-build VARIANT=p3`, then use the
repository-local bring-up/capture scripts. No source or project path depends on the
original developer machine.

See `REPRODUCING.md` for the clean-clone and board procedures, `ARCHITECTURE.md` for the
math and datapath, and `PROVENANCE.md` for the record.

---

# GUIDANCE / ORBIT STACK — state as of 090825Z NOV 26

Work order `05 HAIL - DESK/01 HAIL - DESKTOP/00 WORK ORDER 081200Z NATIVE GUIDANCE.md`.
Derivations: `silicon/guidance/DERIVATIONS.md` · `DERIVATIONS_3BODY.md` ·
`DERIVATIONS_EXACT_PLANE.md` · `NATIVENESS_AUDIT.md` — every step tagged
**DERIVED / MEASURED / ASSUMED / CITED / RETRACTED**.

## The top stack, bottom to top

| layer | module | what it is | status |
|---|---|---|---|
| ring | `plate1/zphi.py` | ℤ[φ]: `(a+bφ)(c+dφ)` = 3 int-mults, φ²=φ+1 | exact; verified against φ's companion matrix, 28,561 products |
| carrier | `plate1/plate.py` | the 120 icosians, 2I | closed 14400/14400, unit norm 120/120, conj = inverse |
| tick | `rtl/zint/ztick8.sv` + `_inv` | `C(q)=g₅qg₆`, **18 adds, 0 multiplies**, limbs stay in [−2,2] | sim-verified, synthesised, **55 LUT** |
| pair | `rtl/zint/zpair8.sv` | up/down arms; the down arm is conjugated literals | `C³⁰=I`, `C¹⁵=−I` in RTL |
| amplitude | `rtl/zint/zpairform.sv` | `num = sum·2^WS + s·diff` (M50's identity) | `ovf` retired — it could not fire (M79) |
| readout | `rtl/zint/zorbit.sv` | project onto the tick's 84° invariant plane | **0/120 bit-exact** vs plate1's own `qmul` |
| multiply | `rtl/zint/gen_zphi_mul_t.py` | ℤ[φ] literal multiply, **balanced tree** | bit-identical to `golden_mul_cp`, 42,094 comparisons |
| growth | `rtl/golden_norm.sv` | "all 8 lanes even ⇒ shift, s−1" | the exponent lane; **not yet in my readout path** |
| secular | `silicon/guidance/rtl/perturb_unit.sv` | secular rates as carry accumulators, ONE ADD/rev | pre-existing; secular only |
| force | `silicon/guidance/rtl/orbit_engine.sv` | tick as a wire list + φ-ladder radius + `rho_hat` | pre-existing, FORCE_EN |
| baseline | `silicon/guidance/rtl/native/kepler_prop.sv` | the **conventional** propagator, built fairly | the comparison side |

⛔ `silicon/guidance/rtl/native/` is **RETRACTED** (M36): `native_tick.sv` overflows in 12
ticks for want of normalisation. `zint/` is its working replacement.

## Measured, on the FPGA part (xck26-sfvc784-2LV-c, OOC, 0 DSP)

| build | CLB LUT | FF | CARRY8 | logic levels | fmax (synth) |
|---|---|---|---|---|---|
| `ztick8` (the tick alone) | **55** | 25 | 0 | — | — |
| `zorbit` tree, Ws=Wp=10 | **3,642** | 50 | 280 | — | — |
| `zorbit` registered (timed) | 4,449 | 338 | 535 | 16 | 227.7 MHz |
| + balanced-tree multiply | 3,643 | 221 | 498 | **12** | **257.3 MHz** |

⛔ fmax is **invariant to width and literal structure** (M82): 212–241 MHz across W=18..33.
⛔ **NO PAR, NO BITSTREAM, NO SILICON.** Synth→route derate on this project is **2.49×**.

## Physical accuracy — vs JPL Horizons / DE441, two independent epochs

`python3 silicon/guidance/horizons/validate_stack.py` — 3 gates, rc=0.

| epoch | body | Kepler alone | + variational | resid/a |
|---|---|---|---|---|
| 2020–2024 | Mercury | 33,304 km | **705 km** | 1.22e-05 |
| | Venus | 92,152 km | **2,148 km** | 1.99e-05 |
| | EMB | 73,163 km | **1,423 km** | 9.51e-06 |
| | Mars | 205,304 km | **11,965 km** | 5.25e-05 |
| 2010–2014 | Mercury | 24,133 km | **2,696 km** | 4.66e-05 |
| (held out) | Venus | 38,462 km | **2,146 km** | 1.98e-05 |
| | EMB | 85,096 km | **4,393 km** | 2.94e-05 |
| | Mars | 72,952 km | **15,636 km** | 6.86e-05 |

Corrected residual spans **9.51e-06 … 6.86e-05 of a** across all 8 body-epochs, spread 7.2×.
One Horizons state in; nothing else fitted.

## ⛔ THE RTL TARGET, and what disqualified the cheap version

The variational correction is **not yet in RTL**. A literal "perturbation top" form — secular +
harmonics of λ and λ_perturber — reaches **99.2–99.7% in sample** and then **fails cold**:
coefficients fitted on 2020–2024 applied to 2010–2014 give Mars **3,971,922 km, 54× worse than
no correction at all**. The phases are baked into the coefficients. **A fit is not a method**,
so the top form is only admissible with coefficients **derived** from the variational solution.

⇒ the RTL target is therefore the **variational form itself**, which needs runtime multiplies
and a `1/r³` divide — a different datapath from the tick's adds-and-shifts, and **not built**.

## Reproduce the guidance stack

```
python3 silicon/guidance/mars/mars_intercept.py        # Mars intercept, 16 gates
python3 silicon/guidance/mars/mercury_3body.py         # Mercury + GR + 3-body, 11 gates
python3 silicon/guidance/threebody/verify_3body.py     # the 3-body derivations, 21 gates
python3 silicon/guidance/horizons/validate_stack.py    # vs DE441, 2 epochs, 3 gates
python3 silicon/guidance/exact/density.py              # (pair)/2^s is dense, 4 gates
python3 silicon/guidance/audit/audit_native.py         # ring + quaternion audit
cd silicon/guidance/rtl/zint && python3 gen_zorbit.py  # emit the readout RTL
```

## ⛔ CORRECTION TO THE SECTION ABOVE — 090834Z NOV 26

The paragraph above says the variational form *"needs runtime multiplies and a `1/r³` divide."*
**The divide half is WRONG and is retracted.** `1/r^n` on this substrate is **exponent
arithmetic**, which is what `orbit_engine.sv` has always done with the radius
(`STEP = *phi`, `BACK = *phi^-1`, one add per step):

```
|d|²    exact in ℤ[φ]                           adds + literal mults
        → normalise: mantissa ∈ [1,φ), exponent 2m
|d|     exponent HALVED   — it arrives DOUBLED, so there is NO SQRT CIRCUIT
|d|⁻³   exponent × (−3)   — one add and one shift
mantissa⁻³  — a short polynomial on a band of only a factor of φ
```

**`rtl/zint/zinv3.sv`** (generated by `gen_zinv3.py`), verified in xsim against the host:
**0/64 mantissa mismatches, 0 exponent-path errors, planted fault fires 64/64.**
Synthesised: **4,267 CLB LUT · 454 CARRY8 · 0 DSP.**

| terms | max rel err on [1,φ) | vs a true 1/v³, 2000 random v |
|---|---|---|
| 6 | 6.43e-04 | 6.33e-04 |
| 8 | 1.71e-05 | 1.66e-05 |
| 10 | 4.01e-07 | 3.84e-07 |

A 1e-3 error here is **11 metres on Mars** against the 15,636 km first-order floor, so **6 terms
is already ~1000× more than the physics can use** (M56's rule).

⛔ **Still true, and not to be over-read:** the polynomial uses **runtime multiplies** (Horner
multiplies by the runtime mantissa), so this block is **not** adds-and-shifts like the tick. At
4,267 LUT it is **larger than the whole orbit readout (3,642)** — the most expensive block in
the stack. What was removed is the **divide**, and the operands stay narrow because φ-
normalisation confines the mantissa to a factor of φ. Two claims, only the first one earned.

---

## ⛔⛔⛔ CORRECTION TO BOTH SECTIONS ABOVE — 091004Z NOV 26 (M93)

**`zinv3.sv`'s coefficients are `np.polyfit` output.** The section above costs, verifies and
defends a block whose numbers are a **fit** — which work order item 1 forbids in one line
(*"DERIVE the short-period coefficients instead of FITTING them"*) and which M91 had already
caught in the perturbation tops. Everything measured about `zinv3` above remains true; what is
withdrawn is treating it as the answer.

### THERE WAS NEVER A GENERAL RECIPROCAL TO BUILD

The found form already carries it, read in the other anomaly:

```
r   = a(1 − e cos E)            z = A·C^k + B·C^-k − e, already in the machine
1/r = (1 + e cos ν)/(a(1−e²))   MEASURED 1.063e-15 · control (read in E) 4.012e+00
cos ν = Re(z)/|z|               a COMPONENT of the pair form, 1.166e-15
|z| = 1 − e cos E               falls out of the arms, NO SQRT, 2.220e-16
```

### `rtl/zint/zrad3.sv` — THE DERIVED REPLACEMENT

`x := 1 − |z| = e cos E` is **one subtract**, bounded by `e`, and
`|z|⁻³ = Σ C(n+2,2) xⁿ` — **triangular numbers from a two-term add recurrence**, nothing fitted.

| | accuracy (Mercury, e=0.2056) | CLB LUT | CARRY8 |
|---|---|---|---|
| `zinv3` unrolled — ⛔ fitted | 6.428e-04 | 4,267 | 454 |
| `zinv3_seq` folded — ⛔ fitted, 824/824 bit-exact | 6.428e-04 | **1,141** | 108 |
| `zcascade` folded — derived but **table-indexed** | — | 5,990 | 493 |
| `zcasc_u` unrolled — derived, 26-bit literals | — | **54,859** | 8,098 |
| **`zrad3` unrolled — ✅ derived, 7-bit literals** | **1.75e-07** | **2,768** | 250 |

**35% fewer LUT and 3,679× more accurate than the fit it replaces.** Control fires: planting
`10 → 11` in the recurrence degrades it to 1.52e-02 (87,000×). The datapath **tapers ~2.25 bits
per term**, self-truncating at n=14.

⛔ **`zrad3` HAS NO TESTBENCH.** Area measured; correctness NOT. Not working until a TB says so.
⛔ `zcasc_u` is the work order's own warning realised: *"0 DSP IS NOT A NATIVITY TEST. finder72
is 0 DSP and 42,437 LUT."* Mine is 0 DSP and 54,859.
⛔ My host "330 adds" for the cascade was a **mislabel** — each rung is a ℤ[φ] multiply by a
growing Fibonacci literal, not an add.

### ⚑ φ/2 IS THE CARRIER CONTRACTION, AND IT DERIVES THE REPRESENTATION

Field equations line 285: `ζ⁽ʳ⁾ = Σ (φ/2)^{rn}`, *"the default decay is the carrier contraction
φ/2."* **φ's embeddings are 1.618 / 0.618 — one grows**, so `φ^-k` limbs reach 514,229 at k=28
while its value shrinks (they track the conjugate at a flat **0.7236 = φ/√5**). **φ/2's are
0.809 / 0.309 — both shrink.** ⇒ this is *why* the state is `(ℤ[φ] pair)/2^s`: golden mantissa,
**binary** exponent. `(φ/2)·(2φ) = φ² = (1,1)`, **norm 1, a unit** — and `golden_norm.sv`'s
"all 8 lanes even ⇒ shift right" **is** that zoom, contracting only when nothing is lost
(one bit per limb, recoverable 3000/3000).

### ⛔ WITHDRAWN
- *"The ring forces a binary multiplier array."* I tested φ and 2, never **φ/2**.
- *"Summing perturbers drops a braid term."* **Left and right actions commute exactly, 120/120**;
  same-side generators differ 120/120 (control). Plane and apse are the two **commuting** sides of
  `su(2)_L ⊕ su(2)_R`. ⇒ **`perturb_unit`'s two accumulators are structurally correct.**

### ⚑ BENCHMARK vs CONVENTIONAL — Mars, 4 years, one state in, real DE441

| method | wall | residual |
|---|---|---|
| **native full stack** | **741 ms** | **15,636 km** |
| RK4 N-body, 64,000 steps | 44,720 ms | 65,622 km |

**At 60× the cost, RK4 is still 4.2× less accurate.** The native arc is **closed form — 36.1
µs/state regardless of horizon**; RK4's cost is linear in elapsed time. ⚠ Both Python+numpy, so
the **ratio is algorithmic, not an absolute speed claim**.

### `silicon/guidance/horizons/inv3_modes.py` — THE MANTISSA IS NOT OPTIONAL
Swapping only the inverse-cube evaluation inside the validated stack, 8 body-epochs: the **pure
golden ladder (mantissa forced to 1, zero multiplies) is 45–212× worse than exact and loses to
NO CORRECTION AT ALL on every body in both epochs.** The exponent lane carries the scaling for
free; the mantissa is earned.

### OPEN
The **separation modulus** is the one real blocker — `|z|²` is a perfect square `(1−e cos E)²`
because `A+B=1, AB=e²/4`; `|d|² = r₁²+r₂²−2r₁r₂cos ψ` has no `cos²ψ` term and cannot be. The
native variable `y = 1−|1−w|` beats Gegenbauer 7–18× (Gegenbauer's variable reaches **2.7989**,
outside its disc) but needs that modulus. Two bodies are two clocks; the relative element runs on
the **synodic** beat — whether that linearises the modulus is **NOT TESTED**.

---

## ⛔⛔⛔ CORRECTION + NEW BLOCK — 091034Z NOV 26 (M94)

**Three numbers in the M93 section above are wrong.** `zrad3` was synthesised and quoted from a
**broken netlist** (`$signed(p)*$signed(x)` in a self-determined 28-bit context overflowed before
the `>>> S`; every term vanished, 220/220 mismatches). Corrected: **9,932 CLB LUT** not 2,768,
**2.452e-05** not 1.75e-07 (that was the float series, not the fixed-point datapath), and
**2.3× MORE** LUT than the fit, not 35% fewer. `zrad3` is now fixed and verified 220/220, but it
is **correct and NOT native** — 12 runtime×runtime multiplies.

### THE POWER CHAIN IS HARMONICS OF THE CARRIER

```
x = e cos E                                  one subtract off the pair form
x^n = e^n cos^n E
cos^n E = 2^-(n-1) SUM_j C(n,j) cos((n-2j)E) multiple angles -- binomial, DERIVED
⇒ |z|^-3 = SUM_m B_m(e) cos(mE)
```
**`cos(mE)` is phase `m·k` of the tick — 0 LUT, the carrier already walks it**, so the runtime
power chain disappears. `B_m` depends only on `e` (fixed per body) and emits as a **literal**.
The carrier's 30 phases give Nyquist `m ≤ 15`, and **0.0000% of the |B| mass lies above it** —
the phase count is *sufficient*, not a compromise.

### `rtl/zint/zharm3.sv` — generated, verified, synthesised

```
./silicon/guidance/rtl/zint/run_zharm3.sh 0.0167 0.0934 0.2056     # rc=0
```

| body | e | harmonics | sim vs host | control | CLB LUT | CARRY8 |
|---|---|---|---|---|---|---|
| Earth | 0.0167 | 5 | **0/200** | 200/200 | **1,825** | 260 |
| Mars | 0.0934 | 8 | **0/200** | 200/200 | **2,542** | 371 |
| Mercury | 0.2056 | 10 | **0/200** | 200/200 | **3,585** | 517 |

⚑ **Area scales with eccentricity** — a rounder orbit costs less silicon.
vs `zinv3` (the fit): **16% fewer LUT, 3,725× more accurate.** vs `zrad3`: **2.8× smaller,
142× more accurate.**

⛔ **Still not fully native:** 517 CARRY8 means `B_m · cos(mE)` are binary multiplier arrays.
The fit, the table and the power chain are gone; *"adds and shifts"* is **not** yet true of the
coefficients. ⛔ `zharm3` is **not wired into the force path** — it consumes `cos(mE)` as inputs.

---

## ⚑⚑⚑ THE DOT IS NINE VALUES, NOT A MULTIPLIER — 091216Z NOV 26 (M95)

`⟨q1,q2⟩ = Re(conj(q1)·q2)`, and the trace is conjugation-invariant, so **Re is a CLASS
FUNCTION**: the dot between carrier elements takes as many values as there are conjugacy
classes, not as many as there are pairs.

**MEASURED exhaustively, all 14,400 ordered pairs — EXACTLY NINE:**

| limbs | value | count | | limbs | value | count |
|---|---|---|---|---|---|---|
| (4,0) | +1 | 120 | | (2,−2) | −1/(2φ) | 1,440 |
| **(0,2)** | **+φ/2** | 1,440 | | (−2,0) | −1/2 | 2,400 |
| (2,0) | +1/2 | 2,400 | | (0,−2) | −φ/2 | 1,440 |
| **(−2,2)** | **+1/(2φ)** | 1,440 | | (−4,0) | −1 | 120 |
| (0,0) | 0 | 3,600 | | | | |

Determined by the relative element's label alone (**14,400/14,400**), Re constant within
each of the 9 classes (**120/120**). ⚑ Every value has limbs in **{0,±2,±4}** — **φ/2 IS
the pair (0,2)**. The lattice holds them; no arithmetic produces them. The carrier's limbs
are **3 bits**, so the whole dot is 4-bit work.

```
|d|² = s1² + s2² − 2·s1·s2·c      c one of nine literals, selected BY THE DATUM
```
On the exponent lane `s² = φ^(2m)` is a **SHIFT** (because `φ² = φ+1` folds the basis) and
`s1·s2 = φ^(m1+m2)` is an **ADD** — **zero integer multipliers for the whole norm.**

### `rtl/zint/zdot.sv` — 162 CLB LUT, **0 CARRY8**, 0 DSP
```
./silicon/guidance/rtl/zint/gen_zdot.py --selftest    # host gates, no Vivado
ZDOT_EXH   pairs=14400  off_lattice_faults=0
shells     120/1440/2400/1440/3600/1440/2400/1440/120   all ok
ZDOT_CTL   planted build left the 9 shells on 12,960 of 14,400
```

| | what it computes | CLB LUT | CARRY8 |
|---|---|---|---|
| `znbody` norm path | `\|d\|²` via general quaternions | ~31,800 | ~3,400 |
| **`zdot`** | the same geometry, structurally | **162** | **0** |

**196×.** The work order's test is *"did it stay in adds and shifts"* — `znbody` is 0 DSP
and **5,205 CARRY8**; `zdot` is 0 DSP and **zero**.

⛔ **`znbody.sv` (51,055 LUT) is CORRECT and the WRONG OBJECT** — a general-purpose
quaternion ALU on a machine whose point is not needing one. Verified (rel 0/150, norm
0/150, zero control 0/10) and kept as the measurement of what the general form costs.
Four real bugs found in it: `plate1.qmul`'s exact `>>>1` is **vertex-only**; the φ-limb
identity I stated as general **failed 0/2050** on general states; the **radial scale was
signed** and wrapped negative above 2²³; the **conjugate overflowed** on the most-negative
limb. I diagnosed "product width" three times before probing a value, and was wrong each time.

⛔ **`zdot` takes CARRIER ELEMENTS.** A real body is an amplitude-weighted combination, so
a full separation is these 9-valued dots **times amplitude products**. NOT BUILT.

---

## ⛔⛔⛔ THE φ-LADDER WAS A DEAD INSTANTIATION — 091239Z NOV 26 (M96)

**`orbit_engine.sv` has not elaborated since M20.** `Module <fib_lane_shift> not found`,
`XELAB_RC=1`. **`fib_lane_shift.sv` was never in git** — it was synthesised and *routed*
from `/dev/shm/orbrtl/` (**tmpfs**) on 7–8 Nov, so the source died with the reboot and
only its reports survived.

⛔ The top-stack table above lists `orbit_engine.sv` as "pre-existing, FORCE_EN", and its
line 5 — *"RADIUS = fib_lane_shift … STEP = ×φ, BACK = ×φ⁻¹, each a wire"* — was cited
through M93–M95 as evidence the radius walk is free. **That was a comment above a dead
instantiation.** Rebuilt now, and the substance holds — but it was asserted, not measured.

### `rtl/fib_lane_shift.sv` — rebuilt, then rebuilt again 27× smaller

`×φ = (a,b)→(b,a+b)` and `×φ⁻¹ = (a,b)→(b−a,a)` are **both exact integer maps**
(14,641/14,641 each way), so `BACK` never needed stored history and the 30 cells held
what one add regenerates.

| state form | CLB LUT | FF | CARRY8 |
|---|---|---|---|
| committed report (lost original) | 4,968 | 4,828 | 16 |
| first rebuild, stored ladder | 4,162 | **4,828** (exact match) | 6 |
| **head + seed + len** | **152** | **224** | 6 |

**I matched the original's FF count and took that as proof of shape. Matching a wasteful
original is not correctness.**

Verified against Fibonacci as oracle (`φᵏ = (F(k−1), F(k))`): seed ok, **29 steps 0
mismatches**, saturation freezes (0 moves, does not wrap), **BACK retraces 0 mismatches**,
`ovf` quiet. Width control: at W=12, `φᵏ` overflows at k=18 and the flag fires with
exactly 12 step mismatches — predicted crossing matches measured.

⚠ Trade recorded in the file: at W=20 stored and lean are identical; at W=12 the stored
form could pop uncorrupted history where the lean recomputes from wrapped limbs. Same
overflow event, same flag — stored history only recovers a number that was already wrong.

⛔ **`ring216_4` is still instantiated and undefined.**
