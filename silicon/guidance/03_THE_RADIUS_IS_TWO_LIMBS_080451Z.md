# ⛔ THE RADIAL AXIS IS **TWO** LIMBS — both my earlier figures were my own restriction

**`080451Z NOV 26`** · corrects `01_PROPAGATOR_080445Z` (`d8c50e3`) and
`02_CLOCK_USED_CORRECTLY_080448Z` (`3b1da98`). **Both stay intact as the record.**

CO: *"are you building this out or are you practicing what part you are choosing to stall on"*
— I had named this as an open question and described it instead of measuring it. Measured now.

## THE THREE VERSIONS, AND WHY THE FIRST TWO WERE WRONG

| version | radius model | radial err e=0.3 | |
|---|---|---|---|
| v1 | `2*phi^m` — **one** free integer | **26.96%** | my ladder, not the machine's |
| v2 | `2*phi^(m/6)` | **not a figure** | ⛔ **phi^(1/6) IS NOT IN Z[phi]** |
| **v3** | **`a + b*phi`** — **two** free integers, 8-bit limbs | **0.2398%** | the real reachable set |

**v3 is 112x better than v1. v2 priced a radius the field cannot represent.**

⇒⇒ **BOTH ERRORS ARE THE SAME ERROR: I treated the radius as a pure power — one free
integer — when Z[phi] gives two, and the set `{a+b*phi}` is DENSE in the reals because phi is
irrational. THE LADDER WAS MY RESTRICTION, NOT THE MACHINE'S.**

## MEASURED FACTS THAT SETTLE IT

* **The codebook has exactly ONE SHELL** — all 120 vertices at norm-squared `(4,0)`. **The
  radial axis is not in the vertex set at all**; it lives entirely in the magnitude limbs.
* **phi^(1/3) and phi^(1/6) are not in Z[phi].** phi generates a **degree-2** field;
  phi^(1/3) has degree 6. Closest `a+b*phi` with limbs <= 60 is `-15+10phi = 1.18034`
  against `phi^(1/3) = 1.17398`.
* **The phi-trit is phi^-1, phi^+1, phi^+2** — **three rungs on the integer ladder, not a
  subdivision.** So the x3 carry cannot be a third of an exponent, and my 4.07% had no basis.

## RADIAL RESOLUTION vs LIMB WIDTH — the actual mechanism

| limbs | abs limb bound | radii in [1,4] | max rel gap | orbit err e=0.3 |
|---|---|---|---|---|
| 2 | 1 | 3 | 61.80% | 23.31% |
| 3 | 3 | 13 | 23.61% | 7.82% |
| 4 | 7 | 29 | 11.80% | 4.65% |
| 5 | 15 | 59 | 6.52% | 2.22% |
| 6 | 31 | 118 | 3.44% | 1.04% |
| 7 | 63 | 237 | 2.06% | 0.53% |
| **8** | **127** | **473** | **0.81%** | **0.2398%** |

Monotonic, and **8-bit limbs give sub-1% range error at 180 angular steps.**

## ⛔ CONTROL — is it the second limb, or just more bits?

| limbs | two limbs | one limb (b=0) | ratio |
|---|---|---|---|
| 6-bit | 1.0442% | 30.0000% | **28.7x** |
| 8-bit | 0.2398% | 30.0000% | **125.1x** |

**Forcing `b=0` stalls at 30% no matter how many bits you add.** Integers alone cannot
subdivide; the density comes from phi being irrational. **It is the second limb, not the width.**

## THE CORRECTED VERDICT — third attempt, first built on the real reachable set

* **ANGULAR: exact and free.** 120/120 return after 30 ticks, `Re<q,Cq>` zero drift, 0 LUT.
* **RADIAL: set by LIMB WIDTH.** Not the clock, not a pure-power ladder. **Sub-1% at 8-bit
  magnitude limbs** — and the magnitude pair already synthesised carries exactly these two limbs.

## ⛔ STILL NOT MEASURED
* Nothing here ran on silicon. This is a host model of the reachable set.
* **No orbit has been propagated with the magnitude limbs ADVANCING through `mag_norm` /
  `weld_diff` on the fabric.** That is the RTL doing it, and it has not been done.

## ⛔ AND A PROCESS NOTE, because it bit me twice tonight
An **unquoted** heredoc executed the backticks in this very file the first time I wrote it.
The CO's standing note names that hazard for `git commit -m`; **it is equally true of `<<EOF`.**
Always `<<'EOF'`, or write the file from Python.
