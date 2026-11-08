# M60 — THE ORBIT PLANE IS IN THE **PAIR**, NOT IN EITHER ARM.

Closing on M22's standing gap — *no measurement joins the derived physics to the built integer
hardware.* M59 established the readout is free (the state's `(x,y,z)` limbs **are** the direction).
This asks whether the integer tick, read that way, produces orbit-like geometry at all.

## 1. ⛔ FIRST I MEASURED ONE ARM AND DREW THE WRONG CONCLUSION
```
LOOP 0..3: 30 nodes each, projected rank 3, |xyz| varying
  -> "NOT planar, so this loop is not a planar clock in the (x,y,z) readout"
```
I was ready to report that the tick's 30 phases do not lie in an orbit plane, and that *"the tick
is the clock"* therefore needed the plane from somewhere else.
⇒ **That is my own ⛔⛔⛔ rule: I MEASURE THE NEAREST ELEMENT, NOT THE COMBINATION.** The pair form
is `A·C^k + B·C^-k` — a **sum of two arms.** Testing the up arm alone says nothing about the pair,
and I had the rule written down before I broke it.

## 2. ⚑⚑⚑ THE COMBINATION IS PLANAR. EVERY SEED, EVERY TIME.
```
 seed    arm  rank  |xyz| min  |xyz| max  planar?
    *     up     3    varies     varies       no      <- rank 3 on all six seeds
    0    sum     1   0.00000    1.00000      YES      <- POLE seed: degenerates to a LINE
    *    sum     2   0.36327    2.00000      YES
    *   diff     2   0.00000    1.90211      YES      <- rank 2 on all six seeds
summary:  up ranks {3}   ·   sum ranks {1,2}   ·   diff ranks {2}
```
⇒⇒ **`up` alone is NEVER planar. `sum = C^k + C^-k` and `diff = C^k − C^-k` are ALWAYS planar.**
**The orbit plane is inside the pair and never inside one arm.** That is the pair form's whole
claim, and it is now measured on the integer carrier rather than argued from the complex form.

## 3. ⚑⚑ AND THE RADIUS IS **CORRECTLY** NOT CONSTANT
Radius spreads 0.36 → 2.00 on the planar arms. **A constant radius would have been the WRONG
answer:** the pair form gives `|z| = 1 − e·cos E`, which varies by construction — *"the radius
falls out"*. **A planar curve with varying radius is an ellipse**, which is what an orbit is.
⚑ So the two things a Keplerian orbit needs — **a plane and a varying radius** — both come out of
the integer combination, with no projection arithmetic and no fitted constant.

## 4. ⚑ THE POLE SEED DEGENERATES, CONSISTENTLY WITH THE RECORD
Seed 0's `sum` is **rank 1** — a line, not a plane, with `|xyz|` reaching 0. Node 0 is a **pole**,
and `tg_belt_readout.py` already established that **the pole pair carries the SCALAR axis
(radius) while the belt carries the DIRECTION.** A pole seed having no direction plane is that
distinction appearing unasked.

## 5. ⛔ WHAT IS **NOT** CLAIMED
- **This is GEOMETRY, not an orbit matched to physics.** Planarity and a varying radius are
  necessary, not sufficient. **The radius law `|z| = 1 − e cos E` has NOT been checked against the
  readout**, nor has any position been compared to M44–M48's derived physics. **The M22 gap is
  narrowed, not closed.**
- Six seeds, not 120. **Not exhaustive.**
- The projection forms `a + b·φ` in float for the *measurement*; the datapath keeps limbs integral
  (M51), and M54 showed why hardware must not form it.
- **No RTL change, no synthesis, no silicon.**

## 6. ⚑ THE METHOD NOTE WORTH KEEPING
I stated **no prediction** for §1 because the previous bell showed I reason this geometry wrong —
and the measurement still caught me, via the *element vs combination* error rather than via a bad
prediction. ⇒ **Withholding a prediction protects against one failure mode and not the other.
"Which object am I measuring?" is a separate question from "what do I expect it to say?"**
