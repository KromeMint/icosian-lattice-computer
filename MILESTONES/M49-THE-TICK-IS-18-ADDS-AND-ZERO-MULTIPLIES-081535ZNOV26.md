# M49 — ITEM 3. THE TICK IS 18 ADDS AND **ZERO** MULTIPLIES. 128 → 0.

Work-order item 3: *"the integer datapath. Every width number is a HOST measurement… but it is
not built."* Everything in M44–M48 was host floating point. This is the first measurement of
**the arithmetic itself**, in exact integers.

## 1. ⚑⚑⚑ THE NATIVITY TEST, ANSWERED: 128 MULTIPLIES → 0

The bell forbids the easy answer: *"0 DSP IS NOT A NATIVITY TEST. finder72 is 0 DSP and 42,437
LUT. ASK WHETHER IT STAYED IN ADDS AND SHIFTS."*

`plate1/plate.py` already measured the **generic** cost, and it is not small:
```
one quaternion multiply : 64 int-mult, 72 int-add
one tick (2 qmul)       : 128 int-mult, 144 int-add
```
**But the tick multiplies by CONSTANTS.** `g5` and `g6` are fixed by the numbering, so all 128 are
multiplies **by a literal** — and every limb of both is in `{0, ±1}` (measured, `N1`).

**MEASURED, by extracting the 8×8 integer matrix from the real `qmul` and taking an entry census
— so the answer cannot be my opinion:**
```
entry census over all 64 entries : -4:2  -2:16  0:38  2:8
entries/4 census                 : -1:2  -0.5:16  0:38  0.5:8
26 of 64 entries nonzero
```
**Every entry is a power of two.**
```
⇒ ONE TICK = 18 integer add/subtract, 0 MULTIPLIES, plus one exact >>> 2
  vs the generic 128 int-mult, 144 int-add
```
**All 128 multiplies fold away, and the adds drop 144 → 18.** This is the case the work order
means by *"a constant is free ONLY as a literal in the source."*

## 2. ⛔ THE MATRIX IS AN ORACLE, NOT A SECOND OPINION
`Z1`: the matrix reproduces the real `qmul(qmul(g5,v),g6)` on **120/120 nodes**, and the raw
output divides by 4 **exactly** every time. M13's rule — *a model not parsed from the artifact is
a second opinion* — so the matrix is checked against the artifact rather than trusted.
⚑ Note the individual entries are `±2` and `±4` while the **sum** of each row is divisible by 4.
The exactness is a property of the combination, not of the terms, which is why it has to be
measured on real nodes and not inferred from the census.

## 3. ⛔ EXACTNESS, WITH A LIVE ASSERT AND A PLANTED VIOLATION
- **7,200 halvings** over 120 nodes × 30 ticks, **zero remainder anywhere** (`zphi.zhalf` asserts
  divisibility on every multiplication).
- **And the assert is not decoration: a planted `zhalf((3,0))` DOES raise.** Without that, "no
  assertion fired" would be indistinguishable from "the assert does nothing."

## 4. `a + b·φ` IS NEVER FORMED
`zphi.py` carries φ as a **symbol** with `φ² = φ+1`; `zmul` is `(ac+bd, ad+bc+bd)` — pure integer.
Checked: **no `math.sqrt`, no `float()`, no decimal literals in the whole module.** So there is no
double rounding, which is exactly the property item 3 claims for hardware.

## 5. ⚑⚑ THE WIDTH QUESTION HAS A NUMBER: **1.7297 BITS PER LIMB BIT**
Target `A = (1+√(1−e²))/2` at e = 0.01, exhaustive best `(p,q)` with `|p|,|q| ≤ 2^W`:
```
 W     best |err|     bits   bits/W          p          q
 4   2.500063e-05   15.288    3.822         16          0
 6   2.500063e-05   15.288    2.548         64          0
 8   6.759604e-06   17.175    2.147        167         55
10   2.201414e-08   25.437    2.544        147        542
12   2.201414e-08   25.437    2.120        588       2168
14   8.873937e-10   30.070    2.148      -6010      13840
16   2.585065e-11   35.171    2.198      40039      15757
18   1.094169e-11   36.411    2.023      85131     109396
20   4.016787e-13   41.179    2.059     929778      73405
SLOPE = 1.7297 bits of accuracy per limb bit
```
**ℤ[φ] genuinely beats a plain integer (1.0) without reaching the 2-D ideal (2.0).** This refines
the open question from the K=128 sweep, which had only established *"nearly one useful bit per
limb bit."*
**NO PRECISION WALL: W=20 is 54,805× better than W=12** — the trend is still running at the top of
the sweep.

### ⚑ AND A REAL ENGINEERING FINDING: THE USEFUL WIDTHS ARE NOT UNIFORMLY SPACED
**2 of 8 width steps bought NOTHING.** W=4→6 and W=10→12 return the *identical* error because the
optimum is the same value rescaled (`64/64 = 16/16`; `(588,2168) = 4×(147,542)`).
⇒ **A width must be CHOSEN, not rounded up.** W=10 is as good as W=12 and costs two bits less.

## 6. ⛔ ONE MIS-SPECIFIED GATE OF MINE, FIXED
My first version demanded **strictly** decreasing error and failed. That was wrong: the width-W
lattice **contains** the width-(W−2) one, so plateaus are correct behaviour, not a wall. Re-gated
on the claims that matter — non-increasing, slope > 1.2, and no saturation at the top.
⚑ Third mis-specified gate in this run (M45's `B == ε²` agreement test, M46's false-pass
denominator, this one). **The pattern: I write a gate that asserts the shape I expect instead of
the property I need.**

## 7. ⛔ WHAT IS **NOT** DONE
**This measures the arithmetic, exactly and in integers. IT IS NOT RTL.** No module, no synthesis,
no LUT/FF count, no timing. The "18 adds, 0 multiplies" is a count of the *mathematical*
operations in the folded linear map, not a placed-and-routed figure. **No silicon, per standing
order.** Items 4 and 5 remain open.
