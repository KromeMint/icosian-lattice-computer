# M58 — 45% OF THE AMPLITUDE IS AN OVERFLOW CHECK THAT **CANNOT FIRE**.

M57 asserted *"the long pole is the 2W-bit `ovf` comparison inside `golden_mul_cp`"* **from
reading the module, not from a timing report.** That is an assertion where I owed evidence.
Verified, and the direction was right while the **magnitude was badly understated.**

## 1. ⚑⚑ THE CRITICAL PATH, AS REPORTED — NOT INFERRED
```
CRIT slack=-1.856  from=b0_reg[0]/C  to=ovf_reg/D   levels=15  CARRY8=7  delay 3.853ns
  b0_reg[0]/Q -> u/ovf0__0_carry_i_123/O -> CARRY8 -> yb[13]_i_* -> CARRY8 -> CARRY8
```
**The path terminates at `ovf_reg/D`.** The claim held — but it is not a side effect:
```
                    CLB_LUT   LUTcell   CARRY8    slack
amplitude, Ws=10        336       370       40   -1.856
same, ovf tied off      186       196       22   -0.632   (levels 15 -> 10)
```
⇒ **The overflow check is 150 CLB LUT — 45% of the module — and 1.224 ns of the critical path.**
⇒⇒ **THE HONEST AMPLITUDE FIGURE IS 186 CLB LUT, NOT 336.** Five milestones (M53–M57) quoted a
number of which nearly half was a diagnostic. **The amplitude is 3.4× the tick, not 6×.**

## 2. ⚑⚑⚑ AND THE CHECK **CANNOT FIRE** AT THIS WIDTH — ENUMERATED, WITH A PLANTED CONTROL
`golden_mul_cp` computes `pa = CA·x + CB·y`, `pb = CA·y + CB·x + CB·y`, and flags `ovf` if either
leaves `W` bits. Inputs are state limbs, measured range `[-2,2]`:
```
CA=867 CB=97  W=14  signed range [-8192, 8191]
over all 25 (x,y) in [-2,2]^2 : max|pa|=1928  max|pb|=2122
ovf fires on 0 of 25 pairs  ->  CANNOT fire, 3.86x headroom

PLANTED CONTROL, shrinking W so the test CAN fail:
  W=14  0/25    W=13  0/25    W=12  2/25    W=11  18/25    W=10  24/25
```
**At W ≥ 13 the check is provably unable to assert; at W ≤ 12 it genuinely can.**
⇒ **This is not "delete a safety check." It is dead logic at this instantiation** — and the
planted control is what makes that a measurement rather than an opinion.
⚑ `W=13` also suffices, **one bit narrower than the 14 I used.**

## 3. ⛔ THE FIX LIVES IN THE INSTANTIATION, NOT IN THE VERIFIED MODULE
`golden_mul_cp` is general-purpose and its check is **correct for general `W`** — I am **not**
editing it. The sound form is, at the call site:
- leave `ovf` unconnected so the cone prunes, **and**
- an **elaboration-time assertion** `if (W < 13) $error(...)`, so the width that makes the check
  dead is **enforced, not assumed in a comment.**
⛔ Without that assertion this is a latent bug: a future width change silently reintroduces an
overflow nobody is checking for. **An assumption that is only written in prose is not a
constraint.**

## 4. WHERE THINGS STAND
```
tick (LW=3)                   55 LUT,  25 FF, WNS +0.797
amplitude arithmetic, Ws=10  186 LUT,  56 FF, WNS -0.632   <- still the timing limiter
```
The amplitude remains the binding constraint on timing (−0.632 ⇒ ~380 MHz at this corner), but it
is **2.9× better than the −1.856 I reported last bell**, and 45% smaller.
⛔ **No fmax quoted** — 2.49× synth→route derate. Slack vs a 2.000 ns target, comparative only.

## 5. SCOPE
Synthesis only, OOC, `xck26-sfvc784-2LV-c`, `-max_dsp 0`, `top=` control every run. **No
place-and-route, no bitstream, NO SILICON.** The `ovf`-tied-off build is a **localisation
experiment**, not a shipped design. Reports: `silicon/guidance/results/crit.rpt`, `noovf.rpt`,
`noovf.t`.
