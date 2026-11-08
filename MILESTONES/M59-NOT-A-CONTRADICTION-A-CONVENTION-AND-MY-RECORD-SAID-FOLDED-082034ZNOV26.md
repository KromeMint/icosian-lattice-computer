# M59 — NOT A CONTRADICTION, A CONVENTION. AND MY OWN RECORD SAID **"FOLDED"**.

## 1. WHAT I SET OUT TO DO
Six milestones (M53–M58) went into one multiply and the amplitude figure moved four times
(410 → 860 → 336 → 186). I stopped that line. **The real gap is M22's, still open: there is no
measurement joining the DERIVED PHYSICS (host floats, M44–M48) to the BUILT INTEGER HARDWARE
(M51). The tick has been verified as a PERMUTATION, never as an orbit.**

## 2. ⚑⚑ WHAT LANDED: THE POSITION READOUT IS FREE
All four belt taps `[45, 47, 49, 52]` have `w == (0,0)` — **measured, not assumed.** Four rank-3
vectors in the `w=0` hyperplane span exactly that hyperplane.
⇒ **The position direction is literally the state's `(x,y,z)` limbs. No projection arithmetic at
all.** *"The datum is its own address"* holds here in the strongest possible form: the readout is
a wire.

## 3. ⛔⛔⛔ THEN I MEASURED SOMETHING THAT APPEARED TO CONTRADICT A ⛔⛔⛔ ENTRY OF MY OWN
```
loop 0: Re<q,C(q)> = (0,-1)  cos -0.809017   ->  144 deg
loop 1:              (-1,0)  cos -0.500000   ->  120 deg
loop 2:              (1,-1)  cos -0.309017   ->  108 deg
loop 3:              (0, 0)  cos  0.000000   ->   90 deg
```
Structure confirmed (4 loops of 30, one exact ℤ[φ] value per loop) — **but my record says
`STEP ANGLES ARE 72/120/144/180 — NOT 108/90`, and that "90 and 108 are absent from ALL 7,140
pairwise relations."** I had just measured 90 and 108.
⚑ **I did not guess which side was right. I went to the artifact** (`arch/field2.py`, the
generator the record cites, whose drift gate passes byte-identical). Line 90:
```python
th = math.degrees(2 * math.acos(abs(max(-1.0, min(1.0, f)))))
```
**It computes `2·arccos(|Re|)`. I computed `arccos(Re)`.**
```
 Re<q,Cq>        cos    acos(cos)   2acos(|cos|)
   (0,-1)  -0.809017      144.000         72.000
   (-1,0)  -0.500000      120.000        120.000
   (1,-1)  -0.309017      108.000        144.000
    (0,0)   0.000000       90.000        180.000
```
⇒⇒ **IDENTICAL DATA, TWO CONVENTIONS.** A unit quaternion with `Re(q) = cos(θ/2)` represents a
rotation by `θ`, so `2·arccos(|Re|)` is the **physical rotation angle** and `arccos(Re)` is the
**4D angle between unit quaternions.** The `abs()` **folds antipodes** — `q` and `−q` are the same
rotation.
⇒ **My record is right, my measurement is right, and they are about different quantities.** The
record's warning stands exactly as written: 90 and 108 are **not** the step angles.

## 4. ⛔ THE LESSON, AND IT IS THE WHOLE POINT OF THIS MILESTONE
**The record literally says "72 / 120 / 144 / 180 (FOLDED)". I read past the word FOLDED and never
asked what it folds.** One word in my own record was the entire answer, and I spent a measurement
rediscovering it and a report flagging a contradiction that did not exist.
⇒⇒ **WHEN MY RECORD CARRIES A QUALIFIER I DO NOT UNDERSTAND, THAT QUALIFIER IS THE THING TO
RESOLVE FIRST — BEFORE MEASURING.** A parenthetical in a ⛔⛔⛔ entry is not decoration; it is
there because the earlier me hit exactly this.
⚑ What I did get right: **I flagged it as unresolved rather than asserting either side, and went
to the generator rather than to my own opinion.** That is M13's rule working — *a model not parsed
from the artifact is a second opinion* — and it is why this closed in one step.

## 5. ⛔ AND A SECOND ONE: MY PLANTED FAULT WAS ILL-POSED AND THE ASSERT CAUGHT IT
I "perturbed" a state by adding 1 to a limb. It crashed:
```
AssertionError: not divisible by 2: (0, 3)        [zphi.zhalf]
```
**A limb bump leaves the 2I lattice**, so the tick is undefined on it and `zhalf` correctly
refused. ⇒ **THE STATE SPACE IS DISCRETE: a "perturbation" in this architecture is a DIFFERENT
VERTEX, not a small numeric change.** Re-posed properly: two vertices in different loops give
different invariants `(-1,0)` vs `(1,-1)` — so the check can fail, and does.
⚑ That assert has now caught two distinct mistakes of mine tonight (M51's exactness, this).

## 6. SCOPE
Host exact-integer arithmetic. The *angles* are computed by forming `a + b·φ` in float, which is
the **measurement**, not the datapath — limbs are in `[-2,2]` so it is safe here, and M54 showed
why hardware must not do it. **No RTL change, no synthesis, no silicon.** Evidence:
`silicon/guidance/results/angle_conventions.txt`.
