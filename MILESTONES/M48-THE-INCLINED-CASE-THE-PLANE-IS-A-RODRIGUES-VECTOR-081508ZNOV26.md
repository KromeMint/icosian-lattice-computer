# M48 — THE INCLINED CASE. THE PLANE'S ORIENTATION IS A RODRIGUES VECTOR.

Item 1's scope limit (`i = 0`, radial-only J2, exactly planar) is **lifted**. Every written gate
passes, the reduction control is exact, and the strongest external agreement in this whole
derivation is here. **One new open item, in the reference rather than in the derivation, and it
is NOT explained.**

## 1. ⚑⚑⚑ THE SAME FIX TWICE — AND THAT IS THE STRUCTURAL POINT

M45 removed the ω pole by carrying eccentricity as a **vector** `ε = e e^(iω) = k + i h`, because
**ω is undefined at e = 0**. The inclination has the **identical** defect: **Ω is undefined at
i = 0.** So carry the plane's orientation as a vector too — the **Rodrigues (Gibbs) vector** of
the rotation that tilts the orbit plane:

```
g = tan(i/2) * nhat = (ix, iy, 0),   nhat = (cos Omega, sin Omega, 0) = the node line
M(g) = I + 2 (G + G^2) / (1 + |g|^2),   G = skew(g)
```

⇒⇒ **THE PLANE'S ORIENTATION AND THE ORBIT'S SHAPE ARE THE SAME KIND OF OBJECT: a vector that
degenerates to zero, not an angle that becomes undefined.** `ε` and `g` are the same move at two
different levels. **Ω never appears alone, exactly as ω never appears alone.**

**MEASURED:**
- `M` orthogonal with `det = +1`: **4.441e-16**
- `M(0,0) == I` to **0.000e+00** — *i = 0 is not a special case, it is the origin*
- `(ix,iy)` really encodes inclination about the node line: **5.551e-16 rad**

⚑ **AND IT MAKES THE VERIFIED PLANAR WORK REUSABLE WITHOUT RE-DERIVATION:**
`r = M·r_plane`, so `dr/d{a,k,h,λ} = M·[the planar partials]` and `dr/d{ix,iy} = (dM/d·)·r_plane`.
**The four planar directions are reused unchanged — including M46's velocity terms (`dn/da`,
`dρ/d·`), the bug that took three milestones to find. Only two directions are new.**

## 2. ⛔⛔ THE CONTROL THAT MATTERS: THE REDUCTION
```
     coefficient       6-D secular      4-D secular     ratio
     delta_a          2.453320e-09     2.453320e-09   1.00000
     delta_k          1.752159e-11     1.752159e-11   1.00000
     delta_h          1.453685e-08     1.453685e-08   1.00000
     delta_lam        2.951647e-06     2.951647e-06   1.00000
     worst deviation 2.998e-09 ; out-of-plane coefficients max 0.000e+00
```
**New code that cannot reproduce the old verified result in the limit is not an extension of
it.** The out-of-plane coefficients are **exactly zero** under in-plane forcing — a two-sided
control, since a nonzero value there would mean the new directions were leaking.
⚑ This is the gate I would have wanted in M43 and did not have.

## 3. THE FORCE IN CARTESIAN, SO NO ANGLE CONVENTION CAN BE WRONG
```
a_J2 = -(3 J2 MU RE^2 / 2 r^5) [ x(1-5z^2/r^2), y(1-5z^2/r^2), z(3-5z^2/r^2) ]
```
At `z = 0` it must reduce to the planar `f_r = -(3/2) J2 MU RE^2 / r^4` that M44–M47 validated.
**Gated, not asserted: 7.723e-16, and `a_z == 0`.**

## 4. ⚑⚑⚑ THE NODAL RATE — THE STRONGEST EXTERNAL AGREEMENT YET
```
 steps/rev    MINE dRAAN/dt   TRUTH dRAAN/dt    ratio
      4000    -9.029585e-07    -9.041565e-07   0.9987
      8000    -9.029558e-07    -9.041538e-07   0.9987
     16000    -9.029545e-07    -9.041525e-07   0.9987
 textbook -(3/2) n J2 (RE/p)^2 cos i = -9.029532e-07
```
**Resolution-independent to six digits; mine matches the closed form to 1.4e-06 and truth to
0.13%.** Three determinations, two of them mutually independent.
⚑ **A NONZERO quantity is the real test** — conservation zeros can be satisfied by a broken
derivation that outputs noise; a precession rate cannot.
⛔ The 0.13% gap is truth-side readout contamination, same signature as the apse case. **And the
textbook nodal formula is RIGHT here even though M45 measured my textbook APSE formula at 2× the
truth — which is exactly why neither a closed form nor a propagation gets to be the authority
alone.**

## 5. ⛔⛔ NEW OPEN ITEM, AND BOTH OF MY EXPLANATIONS ARE DISPROVED
My conservation zeros are clean floors; **truth's are not.** Fixed 4,000 steps/rev, varying span:
```
MINE  da/dt:  4.418e-08  1.325e-08  3.682e-09  9.747e-10        (~3.6x per doubling -> 0)
TRUTH da/dt:  6.148e-08  2.827e-08  1.706e-08  1.327e-08  1.164e-08   (-> ~1.1e-08 PLATEAU)
                ratios:       0.46       0.60       0.78       0.88
```
- ⛔ **NOT a long-period alias:** the apse/node precession period is **~1,194 revolutions**, so an
  alias would keep falling from 2 → 32 revs. **It stops falling.**
- ⛔ **NOT RK4 energy drift:** that is `O(h^4)` and would fall **16×** per step doubling.
  Measured 0.63–0.79.
⇒ **TRUTH's `da/dt` converges to ~1.1e-08 km/s (≈7 cm/rev) AND I HAVE NOT IDENTIFIED THE CAUSE.**
It is `1e-8` relative and physically negligible — **and calling it "small enough" would be exactly
M46's false pass again.** Reported as open. Same pattern in `di/dt` (plateau ~6e-13).
⚑ It does **not** undermine the inclined result: my own conservation zeros are clean, and the
test that counts (§4) is a nonzero quantity agreeing to 0.13%.

## 6. THE INCLINED EXTRACTION, i = 51.6°, Ω = 40.1°, e = 0.01
Solve residual **5.104e-14**, condition number **5.3110e+03** (vs M44's `9.2856e+05` at e=1e-3).
ZERO control at inclination: **all six coefficients exactly 0.**

## 7. SCOPE NOW
`i = 0 … 51.6°` tested, full 3-D J2 (`sin^2 i` terms and out-of-plane force included via the
Cartesian form). **Host floating point. NO integer datapath, NO RTL, NO silicon.** J2 only — no
higher zonals, no drag, no third body.
