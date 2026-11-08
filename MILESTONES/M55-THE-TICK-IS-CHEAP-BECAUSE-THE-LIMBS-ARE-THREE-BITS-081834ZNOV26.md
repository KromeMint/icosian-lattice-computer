# M55 — THE TICK IS CHEAP BECAUSE THE LIMBS ARE **3 BITS**, NOT BECAUSE OF ITS STRUCTURE.

M54's rule — *the free operations are the ones whose growth cancels* — pointed at a concrete
test: the tick is **linear** (M49 extracted it as an 8×8 integer matrix), so scaling should
commute with it and the amplitude should be movable **out of the per-tick loop and into the
seed**. That is *"persistence is the tick"* applied to the amplitude.

## 1. ⚑⚑ THE LINEARITY HOLDS EXACTLY, AND IT IS A REAL ARCHITECTURAL FACT
```
C^k(c.q) == c.C^k(q)              9600/9600 (node, c, k) triples, integer c
C^k(s.q) == s.C^k(q)              6000/6000 triples, Z[phi] scalar s = (p,q)
the /4 stayed EXACT in both       0 inexact divisions
PLANTED FAULT (squaring, non-linear) DETECTED 10/10  -> the check CAN fail
```
⇒ **The amplitude can be applied ONCE AT RESET instead of every tick, and the per-tick loop
stays pure adds.** The exactness of the `>>> 2` survives arbitrary integer and ℤ[φ] scaling —
by linearity, if a sum is divisible by 4 for `q` it is for `c·q`.

## 2. ⛔⛔⛔ AND IT BUYS ALMOST NOTHING. MEASURED, NOT ESTIMATED.
```
LW       CLB_LUT    REG    DSP  CARRY8     WNS@2.000ns
3            55     25      0       0        +0.797
13          286    105      0      12        -0.025
15          331    121      0      12        -0.025
19          434    153      0      24        -0.075
```
At W=16 precision (⇒ LW=19):
| approach | CLB LUT | FF | 500 MHz |
|---|---|---|---|
| narrow tick + per-tick amplitude (M51+M53) | 55 + 410 = **465** | 25 + 33 = **58** | **met** (+0.797) |
| wide tick, amplitude in the SEED | **434** | **153** | **MISSED** (−0.075) |

**7% fewer LUTs for 2.6× the registers, and it misses the timing target the narrow tick met with
0.797 ns to spare.** ⇒ **Cost-neutral at best. The direction is closed.**

## 3. ⚑⚑⚑ THE REASON, WHICH IS THE PART THAT GENERALISES
**It is the SAME 18 ADDS at every width.** 55 LUT and **0 CARRY8** at LW=3; 434 LUT and **24
CARRY8** at LW=19. Nothing about the tick's *structure* changed — only the limb width.
⇒⇒ **THE TICK IS CHEAP BECAUSE THE LIMBS ARE 3 BITS. AND THE LIMBS ARE 3 BITS ONLY BECAUSE OF
THE EXACT `>>> 2` CANCELLATION.** So **anything that scales the state destroys the very property
that made it cheap** — including folding the amplitude in.
⇒ **The amplitude cannot be made FREE by moving it. It can only be MOVED.**
⚑ Note the regime change: at LW=3 the netlist has **no carry chain at all**; by LW=13 there are
12 CARRY8s. **Widening the state leaves the pure-adds regime**, which is M54's rule showing up a
second time on a different operation.

## 4. WHERE THE AMPLITUDE NOW STANDS, ACROSS THREE MILESTONES
- **M53:** per-tick multiply, **410 LUT** (literal, W=16, DSPs forbidden) — the best measured
  figure. Literal beats runtime 4.5–6.6×.
- **M54:** base-φ expansion — **no win**, 51 adds that ramp to 23-bit limbs, same order.
- **M55:** fold into the seed — **no win**, 7% LUT for 2.6× FF and lost timing.
⇒ **Three independent routes, all landing at the same order.** That is now evidence that ~400 LUT
is near the real cost of one amplitude at this precision, not an artifact of one implementation.
⛔ Still **not proven to be a lower bound** — three attempts is not a proof, and I am not claiming
one.

## 5. SCOPE
Synthesis only, out-of-context, `xck26-sfvc784-2LV-c`, `-max_dsp 0`. **No place-and-route, no
bitstream, NO SILICON** per standing order. **No fmax quoted** (2.49× derate); the WNS figures are
slack against a 2.000 ns target and are comparative only. Reports:
`silicon/guidance/results/w_*.rpt`.
