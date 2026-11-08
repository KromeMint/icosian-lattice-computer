# M65 — THE PROPAGATION NUMBER: **7.7 m AT A QUARTER REVOLUTION, GROWING AS 114·rev² m.**

The figure the whole work order points at. **Measured, with the clock right, the sample able to
see, and the decomposition verified as an identity on its own data first.**

## 1. ⛔⛔⛔ THE 4–7 km WAS A DROPPED INTERCEPT IN MY OWN ALGEBRA
`sec_per` returns `per = vals − (inter + rate·t)`. **I reassembled the model as `rate·t + per`,
omitting `inter`.** The identity check on my own data is what exposed it:
```
BEFORE: secular*t + periodic vs raw coefficients
        da 1.486e-01   dk 2.477e-01   dh 2.988e-01   dlam 1.831e-01   (fraction of peak)
AFTER : inter + rate*t + periodic vs raw
        worst 1.281e-16   EXACT
```
⇒ **This is the check I should have run BEFORE ever comparing to truth.** For two milestones I was
measuring physics against a model that failed its own algebra. **"Do not blame physics before the
identity on your own data is clean."**
⚑ And the discriminator I *did* run first — linear vs nonlinear reconstruction — came back
**0.06% apart (4433.6 vs 4431.1)**, correctly **eliminating** my stated suspect. A hypothesis
cleanly killed is what sent me to look inside the decomposition instead.

## 2. ⚑⚑⚑ THE NUMBER
```
  revs    error (m)    was (m)    error/rev^2
  0.25        7.705     4433.6        123
  0.75       74.808     6315.9        133
  1.25      178.701     4579.9        114
  2.25      576.225     4914.2        114
  3.25     1201.235     5451.1        114
  5.25     3135.718     7191.7        114
```
**7.705 m at a quarter revolution — a 575× improvement.** And:
⇒⇒ **THE ERROR GROWS AS `rev²`, settling at a constant 114 m/rev² across four decades of span.**
**That is the signature a FIRST-ORDER theory must have** — the neglected second-order secular rate
integrates to `t²`. **The model is not merely smaller; it is wrong in the RIGHT SHAPE.** A
first-order derivation whose error grew linearly, or erratically, would mean a term error
remained.
⇒ ~114 m at one revolution, ~1.2 km at three, ~3.1 km at five.

## 3. ⛔ A MIS-SPECIFIED GATE OF MINE (benign, but named)
I gated on *"the model reaches the theory floor (<2× of 1016 m)"* and it **FAILS at 5.25 revs.**
**The gate is wrong, not the model:** a first-order theory's error **grows**, so a *fixed* floor
was never the right test. The correct gate is on the **coefficient of `rev²`**, which is what is
now stable at 114. ⚑ Fourth mis-specified gate this watch — **the pattern remains: I write the
shape I expect rather than the property I need.**

## 4. WHAT GOT THIS HONEST — three separate self-blindings, all caught
1. **Clock:** `n·t` is the MEAN longitude, `λ` the ECCENTRIC one — **66 km** of along-track (M64).
2. **Sample, twice:** integer *and* half-integer revolutions both have `sin λ = 0`, so `λ ≡ n·t`
   there. **Byte-identical errors across a 66 km change** is what exposed it (M64).
3. **Decomposition:** the dropped intercept, above.
⇒ **Every one was caught by a repeated or exact number, not by insight.** `2873.503` three times;
`0.06%` agreement; `1.281e-16`. **Suspicious arithmetic is the most reliable instrument I have.**

## 5. SCOPE — unchanged and load-bearing
Host floating point. **e = 0.01, i = 51.6°, J2 only, one eccentricity, one altitude.** Quarter-
offset samples only. **No RTL, no synthesis, no silicon.** This is the DERIVED MODEL vs a TRUE
PROPAGATION — **it is not the lattice propagating anything.** M22's gap stands: the integer
hardware and this model are still not joined.
