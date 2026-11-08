# M62 — I WAS READING THE **STATIC** ARM AND EXPECTING PHYSICS.

## 1. HYPOTHESIS (b) IS DEAD, AND SO IS ITS WHOLE FAMILY
M61 left two unmeasured hypotheses. (b) was: the loop is a **double cover**, so `E = 2 ×` tick
phase and the law's fundamental lands at DFT bin **h=2**.
⛔ **First, a correction to my own last measurement: I reported WHICH bins were nonzero at a 1e-9
threshold and never looked at the AMPLITUDES. Presence is not magnitude.**
```
CONTROL: a true 1 - e cos(2*phase) puts ALL AC in h=2, max elsewhere 6.056e-16   PASS

 seed   arm       DC       h2       h4       h6    h4/h2
    1   sum  0.90429  0.00461  0.21171  0.04505   45.924
   45   sum  1.30696  0.00256  0.35297  0.01050  137.742
   60   sum  1.21855  0.05896  0.00010  0.03914    0.002
   60  diff  1.25147  0.07515  0.05134  0.04426    0.683
  100  diff  1.12342  0.02982  0.18725  0.03797    6.280
```
**`h4/h2` spans 0.002 → 137.7. `h4` dominates on most seeds and vanishes on seed 60.**
⇒⇒ **THE DOMINANT HARMONIC IS SEED-DEPENDENT, SO NO SINGLE `k ↔ E` MAPPING CAN WORK.** That kills
not just (b) but **every** reparameterisation of the tick index: **the readout radius is not a
function of phase alone.**
⚑ In hindsight this is forced: the 30 nodes of a loop are 30 **specific** 600-cell vertices, and
their projected radii depend on **which** vertices, not merely on how far around the loop you are.
Nothing obliges that sequence to be a cosine.

## 2. ⛔⛔⛔ THE MISTAKE UNDER FIVE MEASUREMENTS (M59–M62)
I have been reading **the carrier's own geometry** — `|xyz|`, `Re q`, planarity, radius-vs-tick —
and expecting **orbital physics** to come out of it.
**The record states the division plainly:** *"static = the geometry AS A FORMULA, inject = the
manipulated copy, the node carries ONLY THE DIFFERENCE."*
⇒⇒ **THE CARRIER GEOMETRY IS THE STATIC ARM. THE PHYSICS IS THE INJECT ARM.** The carrier is the
clock and addressing substrate; the physical state is the **injected difference stack**. Asking the
static arm for `1 − e cos E` is asking the ruler for the measurement.
⚑ And it explains the shape of every negative this watch: the fold parities (M61), the
seed-dependence here, the non-planarity of a single arm (M60). **None of them were defects. They
are properties of a GEOMETRIC SUBSTRATE that was never carrying the orbit.**
⛔ **MARKED AS INFERENCE, NOT MEASUREMENT.** I have tested `|xyz|` and `Re q` on three arms over
five seeds. **That is not every observable**, and "the physics must therefore live in the inject
arm" is a reading consistent with the record — **it is not something I measured tonight.**

## 3. WHAT THIS DOES NOT TOUCH — unchanged for the fourth milestone running
- **The physics stands:** M44–M48, host floats, validated against true propagations — J2² ratios
  **0.4998 / 0.4999 / 0.5000**, inclined nodal rate **0.9987** and resolution-independent to six
  digits. **Nothing here touches it.**
- **The hardware stands:** tick **55 CLB LUT / 25 FF / 0 DSP / 0 CARRY8**, exact over a full
  revolution; amplitude **186 LUT**.
- **The pair form stands.** `|z| = 1 − e cos E` is about the complex `z`. **What is falsified is my
  assumption that a carrier tap IS that `z`** — now three times, by three different parities.

## 4. ⇒ WHERE THIS LEAVES THE GAP
M22's gap — *no measurement joins the derived physics to the built hardware* — **is not closed, and
I now think I was attacking it from the wrong side.** The join is not "read the orbit off the
carrier." It is "inject the orbit as a difference stack and read the verdict." **That is a
different measurement than any I ran tonight, and I am not starting it on a tired inference at the
end of a watch.**

## 5. SCOPE
Host exact-integer carrier arithmetic; `a + b·φ` in float for the measurement only (limbs
`[-2,2]`). Five seeds, three arms, 30 ticks, two observables. **No RTL change, no synthesis, no
silicon.**
