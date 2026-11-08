# M57 — M55's CONCLUSION IS **REVERSED** AT THE RIGHT PRECISION. THE AMPLITUDE IS THE **TIMING** BOTTLENECK.

M56 left this explicitly open: *"the comparison should be redone at Ws=10 before anyone leans on
it. NOT DONE."* Done now, and **it flips.**

## 1. ⛔⛔⛔ THE REVERSAL
```
configuration                     CLB_LUT    REG    WNS@2.000ns
narrow tick LW=3                       55     25      +0.797
amplitude alone, Ws=10                336     57      -1.856
seeded tick LW=12 (MEASURED width)    263     97      -0.032

(a) SEPARATE  : narrow tick + on-chip amplitude     = 391 LUT,  82 FF
(b) SEEDED    : wide tick only, seed scaled at LOAD = 263 LUT,  97 FF
(c) SEEDED+HW : wide tick + on-chip seed scaler     = 599 LUT, 154 FF
```
**M55 said seeding was *"cost-neutral at best — 7% LUT for 2.6× FF and lost timing."***
**At the right precision it is 32.7% FEWER LUT for only +18.3% FF, and 58× better slack.**
⇒ **M55 was wrong for two compounding reasons, both mine:** it compared at an over-specified
`Ws=16`, and it used M53's mislabelled `410`. **Both errors pushed the same direction**, which is
why the wrong answer looked stable.
⚑ **A COMPARISON INHERITS EVERY MISLABEL IN ITS INPUTS, AND TWO ERRORS IN THE SAME DIRECTION DO
NOT ANNOUNCE THEMSELVES BY DISAGREEING.** Nothing in M55's own output was inconsistent. The only
thing that caught it was going back and fixing the **units** of its inputs.

## 2. ⚑⚑ THE WIDTH WAS SMALLER THAN I ESTIMATED — MEASURED, NOT BOUNDED
I estimated 13 bits for the seeded state; M56's helper printed 14, and that helper's own formula
`2*(|p|+2|q|)` is pessimistic (its print also had a precedence slip showing 23).
**Walked all 120 scaled seeds through a full revolution:**
```
s = (867, 97) at Ws=10
MEASURED scaled-state limb range over 120 seeds x 30 ticks : [-1734, 1734]  -> 12 bits
```
`1734 = 2 × 867` **exactly** — the max state limb (2) times `p`, not `2(|p|+2|q|)`.
⇒ **An estimate is not a measurement, and this one cost a whole bit of width.**

## 3. ⚑⚑⚑ NEW: THE AMPLITUDE IS THE **TIMING** BOTTLENECK
**WNS −1.856 ns** against the tick's **+0.797**. The amplitude path needs 3.856 ns, capping the
design near **259 MHz**. The long pole is the **2W-bit `ovf` comparison** inside `golden_mul_cp` —
a full-width carry chain.
⇒ **M53/M54/M55/M56 all reported AREA ONLY. Area was never the binding constraint.** Four
milestones optimising the wrong axis.
⛔ **No fmax quoted** — 2.49× synth→route derate on this project. Slack vs a 2.000 ns target,
comparative only.

## 4. ⛔ THE DECISION IS NOT MINE
(b) wins **only if** the seed scaling `A·q₀` happens at load time — defensible, since `e` is an
external orbital parameter in exactly the class the work order assigns to the body (`GM`, `J2`,
`RE`, F17's consistency layer).
**If the engine must retarget autonomously on-chip, (c) at 599 LUT is WORSE than (a) at 391** and
the separate arm wins. ⇒ **Whether the engine retargets itself is an architectural fact, not a
measurement. Stated, not decided.**

## 5. ⛔⛔ AN INTEGRATION BLOCKER, FOUND BY A FAILED RUN
`ztick8.sv`'s `` `default_nettype none `` **leaks forward across `read_verilog`** and breaks the
pre-existing `golden_mul_cp.sv` (bare `input logic`):
```
ERROR: [Synth 8-6735] net type must be explicitly specified for 'x' ... golden_mul_cp.sv:6
```
M53/M56 never hit it because they read the multipliers **first**. ⇒ **The tick and the golden
multipliers cannot currently be read into one Vivado compilation unit** — which is precisely what
integration requires.
⚑ **The pre-existing module is NOT at fault and was NOT edited** — my directive leaks. Measured in
a separate session. The fix is one line, and I am **not** making it to verified code unprompted.

## 6. SCOPE
Synthesis only, OOC, `xck26-sfvc784-2LV-c`, `-max_dsp 0`, `top=`/generic control printed every run.
**No place-and-route, no bitstream, NO SILICON.** Reports: `silicon/guidance/results/e_*.rpt`,
`e_*.t`.
