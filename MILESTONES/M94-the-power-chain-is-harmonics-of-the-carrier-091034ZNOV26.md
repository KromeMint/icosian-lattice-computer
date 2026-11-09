# M94 — THE POWER CHAIN IS HARMONICS OF THE CARRIER

`091034Z NOV 26` · head at start `cad6838` (M93)

---

## ⛔⛔⛔ FIRST: THREE NUMBERS IN M93 ARE WRONG

M93 is pushed, so this corrects rather than amends.

| M93 said | truth | why |
|---|---|---|
| `zrad3` = **2,768 CLB LUT** | **9,932** | measured on a BROKEN netlist; synthesis had optimised away dead paths |
| `zrad3` = **1.75e-07** | **2.452e-05** | that was the FLOAT series; the fixed-point datapath is 112× worse |
| "**35% fewer LUT** than the fit" | **2.3× MORE** | follows from the first row |

⛔ **`zrad3` as shipped in M93 DID NOT WORK — 220/220 mismatches.** Cause: I wrote
`$signed(p)*$signed(x)` in a self-determined 28-bit context, so **the product overflowed before
the `>>> S`**; every term vanished and `acc == p0`. **`gen_zinv3.py` carries that exact warning,
in prose, in a file I wrote myself.** Prose is not a constraint.
⛔ And **xsim ran a STALE SNAPSHOT after the failed compile and returned byte-identical
results.** Only branching on `xvlog`'s return code caught it. *A failed measurement is not a
zero — that applies to the toolchain too.*

`zrad3` is now fixed and verified **220/220** (planted fault caught 176/220), at **9,932 CLB
LUT / 865 CARRY8**. Its 84-bit products are **over-sized by 37 bits** — only 47 are needed.
It is **correct but NOT native**: 12 runtime×runtime multiplies.

## ⚑⚑⚑ WHAT REPLACED IT: THE POWER CHAIN IS HARMONICS, AND HARMONICS ARE FREE

The CO: *"stay native."* The structure was already there.

```
x = e cos E                           ONE SUBTRACT off the pair form (|z| = 1 - e cos E)
x^n = e^n cos^n E
cos^n E = 2^-(n-1) SUM_j C(n,j) cos((n-2j)E)        MULTIPLE ANGLES, binomial, DERIVED
⇒  |z|^-3 = SUM_m B_m(e) cos(mE)
```

**`cos(mE)` IS PHASE `m·k` OF THE TICK — 0 LUT, the carrier already walks it.**
⇒ **the runtime power chain disappears entirely.** `B_m` depends only on `e`, which is fixed per
body, so it emits as a **source literal** (M53: *"a constant is free ONLY as a literal"*; M57:
load-time scaling is the winning side).

### ⚑ THE CARRIER'S 30 PHASES ARE SUFFICIENT, NOT A COMPROMISE
30 phases/rev ⇒ Nyquist `m ≤ 15`. **MEASURED: 0.0000% of the |B| mass lies above m=15** for
every `e ≤ 0.3`. At S=24 only `m ≤ 9` is nonzero at all. 15 harmonics reach **9.53e-14**.

### `zharm3.sv` — GENERATED, VERIFIED, SYNTHESISED, ACROSS THREE ECCENTRICITIES

```
./silicon/guidance/rtl/zint/run_zharm3.sh 0.0167 0.0934 0.2056     rc=0
```

| body | e | harmonics | sim vs host | control | CLB LUT | CARRY8 | DSP |
|---|---|---|---|---|---|---|---|
| Earth | 0.0167 | 5 | **0/200** | 200/200 | **1,825** | 260 | 0 |
| Mars | 0.0934 | 8 | **0/200** | 200/200 | **2,542** | 371 | 0 |
| Mercury | 0.2056 | 10 | **0/200** | 200/200 | **3,585** | 517 | 0 |

⚑ **AREA SCALES WITH ECCENTRICITY** — a rounder orbit costs less silicon, because fewer
harmonics are nonzero. That falls out of the structure, it was not designed in.

| block | derived? | verified | accuracy | CLB LUT |
|---|---|---|---|---|
| `zinv3` unrolled | ⛔ `np.polyfit` FIT | 0/64 | 6.43e-04 | 4,267 |
| `zinv3_seq` folded | ⛔ FIT | 824/824 | 6.43e-04 | 1,141 |
| `zrad3` | ✅ derived | 220/220 | 2.45e-05 | 9,932 |
| **`zharm3` (Mercury)** | ✅ **derived + harmonic** | **200/200** | **1.73e-07** | **3,585** |

vs the fit it replaces: **16% fewer LUT and 3,725× more accurate.**
vs `zrad3`: **2.8× smaller and 142× more accurate.**

## ⛔ WHAT IS STILL NOT NATIVE — DO NOT OVER-READ THIS

**517 CARRY8 says the coefficient multiplies are still binary multiplier arrays.** The FIT is
gone, the TABLE is gone, the POWER CHAIN is gone, and the harmonics are free — but *"adds and
shifts"* is **not** yet true of `B_m · cos(mE)`. The work order's test is explicit: *"0 DSP IS
NOT A NATIVITY TEST… ASK WHETHER IT STAYED IN ADDS AND SHIFTS."* It has not, yet.

## ⛔ THREE RUNNER BUGS, ALL CAUGHT BY RETURN CODES RATHER THAN BY ME READING OUTPUT

1. `set -u` kills Vivado's own `settings64.sh` (unbound `PYTHONPATH`).
2. The TB hardcoded `M=9`; at e=0.0167 (M=4) and e=0.0934 (M=7) elaboration failed on
   *"unpacked array widths do not match."* **The TB is now GENERATED** — M83's lesson in a new
   place.
3. ⛔⛔ **TWO unanchored greps matched Vivado ECHOING MY OWN TCL SOURCE**, reporting
   `ZH_QUERY_BROKEN` on a synthesis that had *completed successfully*. That is exactly the work
   order's named trap — *"`git show --stat | grep delete` matches the word 'deleted' in my own
   commit text"* — in a different tool. Both now anchored with `^`.

## THE REPRODUCIBLE

- `silicon/guidance/rtl/zint/gen_zharm3.py` — emits `zharm3.sv`, its vectors **and its TB** from
  the same literals, so the TB cannot drift from the DUT. `--selftest` runs host gates with no
  Vivado (Nyquist sufficiency, accuracy at three eccentricities, a planted-coefficient control,
  self-truncation).
- `silicon/guidance/rtl/zint/run_zharm3.sh` — generate → plant → analyse → elaborate → simulate →
  synthesise, **branching on every return code**, with a query positive control. `rc=0` iff every
  stage of every eccentricity passes. No `2>/dev/null` anywhere.

## OPEN

- **`zharm3` is not wired into the force path.** It consumes `cos(mE)` as inputs; the carrier
  supplies them, but the connection is not built.
- The coefficient multiplies are still binary arrays (517 CARRY8).
- `zrad3`'s products are 37 bits over-sized; not re-trimmed, since `zharm3` supersedes it.
- The **separation modulus** remains the real blocker for body-to-body terms (M93).
- The floor is still **first-order truncation in the variational derivation** (M66's J2²
  scaling) — none of this touches it.
- GR still a hypothesis; ephemeris error of the input state still **NEVER MEASURED**.
