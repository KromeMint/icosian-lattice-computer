# M56 — M53's AMPLITUDE WIDTHS WERE MISLABELLED. AND THE RIGHT PRECISION IS **Ws=10**.

## 1. ⛔⛔⛔ THE CORRECTION: M53 UNDERSTATED THE W=16 AMPLITUDE BY 2.1×

M53 reported *"410 CLB LUT at W=16 (literal, DSPs forbidden)"* and I carried that for three
milestones. **The `W` in that sweep was the DATAPATH width, while the constant stayed fixed at
`CA=147, CB=542` — and those limbs are the `Ws=10` representation of `s`.** So M53 measured a
16-bit datapath carrying a **10-bit-precision** amplitude, not a 16-bit-precision one.

**Swept properly, with the CONSTANT precision as the variable and the datapath sized to it:**
```
Ws  CLB_LUT  LUTcell  REG  CARRY8   pos err (m)   vs 1 km physics floor
 6       91      111   41      16     8.446e+02      1.2x   <- no margin
 8      303      339   53      43     4.879e+01       21x
10      336      370   57      40     3.406e+00      298x   <- THE DESIGN POINT
12      519      576   69      88     1.254e-01     8104x
14      550      722   81     127     2.249e-02    45190x
16      860     1088   85     169     5.424e-04      1.9Mx
```
⇒ **The true `Ws=16` cost is 860 CLB LUT, not 410.** M53's number was real but about a different
quantity, and **I propagated the mislabel into M54's and M55's comparisons.**
⛔ **WHAT THIS DOES AND DOES NOT INVALIDATE:**
  - **M54 (base-φ, no win) STANDS** — it compared term counts and limb growth, not that LUT figure.
  - **M55 (seeded, no win) STANDS as a comparison** — its 465 total used M53's 410, so the
    *separate* arm was understated; at the correct `Ws=16` the separate arm is worse, which makes
    the seeded option look *better*, not worse. **But both are over-specified anyway (see §2), so
    the comparison should be redone at `Ws=10` before anyone leans on it. NOT DONE.**

## 2. ⚑⚑⚑ THE QUESTION I HAD NOT ASKED FOR THREE MILESTONES: HOW MUCH PRECISION IS NEEDED?
All of M53/M54/M55 assumed `W=16` **without ever checking what the model can use.**
**The physics floor is already measured:** M44 put the first-order variational solution at
**8.556e-03 relative on a 118,774 m perturbation ⇒ ~1,016 m of THEORY error**; M48's nodal rate
agrees with truth to **0.13%**. ⇒ **Arithmetic below ~1 km is invisible to the model.**
⇒⇒ **`Ws=10` gives 3.4 m — already 298× under the floor — for 336 LUT.**
  - `Ws=8` saves only **10%** of the area for **14×** worse error. Bad trade.
  - `Ws=6` is **3.7× cheaper** but sits **at** the floor (1.2×). No margin. Reject.
  - `Ws=16` buys **1.9 million×** margin against a 1 km model error and costs **2.6×** the area.
⇒ **CARRYING PRECISION THE PHYSICS CANNOT USE IS THE SAME CLASS OF ERROR AS THE 92.9% ADDRESS
DECODE: paying silicon for something the architecture does not need.**
⚑ This is M49's *"a width must be CHOSEN, not rounded up"* with the choice finally made against a
**measured** physics floor rather than a default.

## 3. ZERO CONTROL
`e = 0 → s = 1`, representable **exactly at every width** — error `0.000e+00` at Ws = 6, 10, 16.
A circular orbit costs no amplitude precision at all.

## 4. WHERE THE AMPLITUDE STANDS NOW
**336 CLB LUT / 57 FF / 40 CARRY8 at Ws=10**, literal, DSPs forbidden — ~6× the whole tick
(55 LUT). **It remains the dominant cost of the pair form**, but it is now priced at the precision
the model can actually use instead of an arbitrary 16.
⛔ Still **not a proven lower bound.** And the `-max_dsp 0` constraint is a *choice* to stay in
adds-and-shifts; with DSPs allowed M53 measured 17 LUT + 4 DSP.

## 5. SCOPE
Synthesis only, OOC, `xck26-sfvc784-2LV-c`, `-max_dsp 0`, `top=`/precision control printed on
every run. **No place-and-route, no bitstream, NO SILICON.** No fmax quoted. The position-error
column is a HOST calculation of amplitude quantisation alone, with `ε` exact — it is **not** a
full model error. Reports: `silicon/guidance/results/p_*.rpt`.
