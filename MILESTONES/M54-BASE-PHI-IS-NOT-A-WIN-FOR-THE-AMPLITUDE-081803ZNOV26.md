# M54 — BASE-φ IS **NOT** A WIN FOR THE AMPLITUDE. A CLOSED-OFF DIRECTION, AND WHY.

M53 found the amplitude is where "adds and shifts" ends: **410 LUT minimum** against the tick's
**55**. The mission says *"golden arithmetic string math"*, so the obvious next move is to ask
whether base-φ makes the amplitude cheap. **It does not, and this records that negative before
someone (me) spends a watch on it.**

## 1. ⚑ THE φ-SHIFT REALLY IS ONE ADD — that part is true
```
(a + b.phi) * phi    == (b, a+b)     ONE INTEGER ADD        169/169 small pairs
(a + b.phi) * phi^-1 == (b-a, a)     ONE INTEGER SUBTRACT   169/169
```
This is the bell's *"Fibonacci lane shift"*, and it is exact and free of multipliers.

## 2. ⛔ BUT THE EXPANSION IS LONG, AND THE LADDER GROWS
Signed-digit base-φ expansion of `s = √(1−e²)`, digits in `{0,±1}`:
```
      e  target acc  K depth  T terms  adds = K+T-1
  0.000       1e-07        0        1           0     <- ZERO CONTROL: exact and free
  0.001       1e-07       32        5          36
  0.100       1e-07       32       20          51
  0.100       1e-10       46       29          74
```
And the ladder's limbs are **Fibonacci**, so they grow — **measured, not assumed:**
```
 rung         a            b     bits
    0         1            0        2
   16      1597         -987       12
   32   3524578     -2178309       23
   46 2971215073  -1836311903      33
MEASURED growth = 0.6842 bits/rung   (log2(phi) = 0.6942)
```
⇒ **The 51 "adds" are NOT 3-bit adds.** They ramp 2 → ~25 bits, averaging ~14.
**51 adds × ~14 bits is the same order as base-2's MEASURED 410 LUT.** No win.
⛔ **LUT/FF for the φ-ladder is still NOT MEASURED** — I am calling this "no win", not "worse",
and I am not synthesising it on the strength of an arithmetic estimate that already says *same
order*. If the CO wants the exact number it is one synthesis run.

## 3. ⚑⚑⚑ THE STRUCTURAL REASON, WHICH IS THE PART WORTH KEEPING
**THE TICK IS CHEAP BECAUSE ITS GROWTH EXACTLY CANCELS.** The two-sided product multiplies the
norm by 4 and the exact `>>> 2` takes it straight back out, so the limbs sit in `[-2,2]`
**forever** (M51, measured over 120 nodes × 30 ticks).
**THE φ-LADDER HAS NO SUCH CANCELLATION.** Every rung adds `log2(φ)` bits of dynamic range and
nothing removes them — **because there the range growth IS the precision.** You cannot shift it
away without throwing away the answer.
⇒⇒ This is the same phenomenon that overflowed the **retracted** `native_tick.sv` (M36), except
there a shift fixed it and here there is nothing to shift.
⇒ **So "it is golden arithmetic" does not imply "it is free."** The tick is free for a *specific
structural reason* — an exact cancellation — and that reason does not generalise to every
operation expressed in ℤ[φ]. **The free operations are the ones whose growth cancels.**

## 4. ⚑ AN INCIDENTAL CONFIRMATION OF WHY THE ARCHITECTURE EXISTS
My own diagnostic printed the ladder's **value** as `0.000e+00` at rung 46, where the true value
is ~1e-10. Computing `a + b·φ` in float with limbs ~3×10⁹ **catastrophically cancels.**
⇒ That is precisely the defect the work order's *"hardware keeps limbs integral and never forms
`a + b·φ`, so it has no double floor"* exists to avoid — **and I hit it in a print statement
while measuring the thing it protects.** The limbs were exact the whole time; only my display was
wrong.

## 5. WHAT IS NOT CLAIMED
- Base-φ **"worse"** — not established. *Same order*, and the synthesis was not run.
- The `s` multiply remains at **M53's measured 410 LUT (literal, W=16, DSPs forbidden)** as the
  best known figure, with the literal/runtime trade priced there.
- Arithmetic measurement only. **No RTL for the ladder, no synthesis, no silicon.**
