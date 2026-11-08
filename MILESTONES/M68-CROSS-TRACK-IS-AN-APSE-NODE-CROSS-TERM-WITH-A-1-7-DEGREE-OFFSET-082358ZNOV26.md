# M68 — CROSS-TRACK IS AN **APSE–NODE CROSS TERM**, AND ITS ZERO IS **1.7° OFF** THE CRITICAL INCLINATION.

M67 left cross-track unidentified (`cos²i`, 1.5× spread). Pounded on it. **Mostly solved, with the
remainder now measured instead of hand-waved.**

## 1. THE PREDICTED FAMILY — no fitted exponents
A node error `δΩ` displaces cross-track by `a·δΩ·sin i`, and `δΩ` at second order goes as
`(dΩ/dt)² ∝ cos²i`. So the physics predicts `cos²i·sin i`. Tested against four siblings:
```
         candidate     spread over i = 20..80 deg
           cos^2 i                 5.415x
   cos^2 i * sin i                 4.309x
     cos i * sin i                 6.184x
 cos^2 i * sin^2 i                 6.274x
 (5c2-1)*cos i*sin i               1.499x   <- FLATTEST
```
**And over 20–51.6° the winner is flat to 1.127×** (6607 / 6541 / 6370 / 5863).
⇒ **Not a square of one rate — a CROSS TERM between the apse factor and the nodal factor.**

## 2. ⚑⚑⚑ THE SIGN FLIP PROVES THE APSE FACTOR IS IN IT
```
 i(deg):   20     28.5     40     51.6  |   70      80
 cross : +7252   +7850   +6067   +2652  | -1173   -1122     <- SIGN CHANGE
```
**`cos i` and `sin i` are both positive on 0–90°.** The *only* factor in the problem that changes
sign in that interval is `(5cos²i − 1)`, which vanishes at the **critical inclination 63.4349°**.
⇒ **The apse factor is in the cross-track term. Nothing else can produce that flip.**

## 3. ⛔ BUT THE ZERO IS DISPLACED — AND MY GATE CAUGHT IT
```
  i (deg)   5cos2i-1    cross (m)
  60.0000    0.25000      +362.90
  62.0000    0.10202       -67.36    <- crossing lies between these, ~61.7 deg
  63.4349    0.00000      -340.60    <- i_crit
  70.0000   -0.41511     -1172.60
```
A pure `(5cos²i−1)·cos i·sin i` **must** cross zero **at** 63.4349°. The measured crossing is
**~1.7° low**, and `|cross|` at `i_crit` is **340.6 m** against **67.4 m** at 62°.
⇒ **My "minimal at the critical inclination" gate FAILED, and failing is the useful outcome:
there is a SECOND contribution, and the 1.7° offset MEASURES it** rather than leaving it as "some
residual". **Cross-track is therefore NOT fully identified, and I am not claiming it.**
⚑ Contrast with the radial law, which needs no such caveat: `(5cos²i−1)²`, **1.055×** over the
same domain (M67).

## 4. WHERE THE ERROR BUDGET STANDS
| component | law | quality |
|---|---|---|
| **radial** | `(5cos²i − 1)²` | **IDENTIFIED** — 1.055× over 20–51.6° |
| **cross-track** | `(5cos²i − 1)·cos i·sin i` | **PARTIAL** — 1.127× on domain, zero off by 1.7° |
| along-track | — | **not examined**; consistently the smallest of the three |
⚑ Both surviving laws carry `(5cos²i − 1)` — **the apse factor is the common driver of the
second-order residual**, which is a single statement about the model rather than two coincidences.

## 5. SCOPE
Host floating point, J2 only, `a = 7000 km`, `e = 0.01`, `Ω = 40.1°`, 5.25 revolutions,
quarter-offset epoch. Inclinations 20–80°. **Derived model vs a true propagation — not the
lattice. No RTL, no synthesis, no silicon.**
