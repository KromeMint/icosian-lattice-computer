# M95 — THE DOT IS NINE VALUES, NOT A MULTIPLIER

`091216Z NOV 26` · head at start `6e28688` (M94)

---

## ⛔⛔⛔ THE FINDING AGAINST ME, FIRST

**I built 116 integer multipliers to compute two things the 600-cell already holds.**

The CO, after watching me resize and re-cast the same block three times:
*"you HAVE to stop building integer multipliers and start using the damn structural
holonomic and topographical 600 cell math."*

He was right, and the measurement is brutal:

| | what it computes | CLB LUT | CARRY8 |
|---|---|---|---|
| `znbody` norm path | `\|d\|²` via general quaternions | **~31,800** | ~3,400 |
| **`zdot`** | the same geometry, structurally | **162** | **0** |

**196×, and the carry chains are gone entirely.** The work order's test is explicit —
*"0 DSP IS NOT A NATIVITY TEST… ASK WHETHER IT STAYED IN ADDS AND SHIFTS."* `znbody` is
0 DSP and **5,205 CARRY8**. `zdot` is 0 DSP and **0**.

## ⚑⚑⚑ THE STRUCTURE: Re IS A CLASS FUNCTION

`⟨q₁,q₂⟩ = Re(conj(q₁)·q₂)`, and the trace is conjugation-invariant. So the dot takes as
many values as there are **conjugacy classes**, not as many as there are pairs.

**MEASURED, exhaustively, over all 14,400 ordered carrier pairs:**

| limbs | value | count |
|---|---|---|
| (4,0) | +1 | 120 |
| **(0,2)** | **+φ/2** | 1,440 |
| (2,0) | +1/2 | 2,400 |
| **(−2,2)** | **+1/(2φ)** | 1,440 |
| (0,0) | 0 | **3,600** |
| (2,−2) | −1/(2φ) | 1,440 |
| (−2,0) | −1/2 | 2,400 |
| (0,−2) | −φ/2 | 1,440 |
| (−4,0) | −1 | 120 |

- **Exactly 9 distinct values.**
- **Determined by the relative element's label alone: 14,400/14,400 consistent.**
- **Re constant within each of the 9 conjugacy classes: 120/120.**
- ⚑ **Every value has limbs in {0,±2,±4}. φ/2 is LITERALLY the pair (0,2).** No arithmetic
  produces these — the lattice holds them.
- ⚑ **The carrier's limbs are 3 bits** (max |limb| = 2), so the whole dot is 4-bit work.

## HOW THE NORM USES IT — ZERO INTEGER MULTIPLIERS
```
|d|² = s1² + s2² − 2·s1·s2·c          c one of nine literals, selected BY THE DATUM
```
On the exponent lane `s = φ^m` gives `s² = φ^(2m)` — a **SHIFT**, because `φ² = φ+1` folds
the basis — and `s1·s2 = φ^(m1+m2)`, an **ADD**. The CO: *"in phi, 4 squares isn't the same
as squaring. phi^2 = phi + 1."* Verified: `(a+bφ)² = (a²+b²) + (2ab+b²)φ` over 3,721
elements; `4φ+4 = (2φ)²` exactly, limbs (4,4); `×φ` is `(a,b)→(b,a+b)`, ONE ADD, so every
power of φ is free; `(φᵐ)² = φ^(2m)` 25/25.
⛔ But the fold saves the **basis** multiply, not the coefficient ones: a general `(a,b)`
pair still costs `a²`, `b²`, `ab`. **The zero-multiply square needs the magnitude ON the
exponent lane.** Carrying `d` as expanded limbs forfeits it — which is what `znbody` does.

## VERIFICATION — `zdot`, exhaustive
```
./silicon/guidance/rtl/zint/gen_zdot.py --selftest     # host, no Vivado: PASS, 0 failures
ZDOT_EXH   pairs=14400   off_lattice_faults=0
shells     120/1440/2400/1440/3600/1440/2400/1440/120   all ok
ZDOT_CTL   planted build left the 9 shells on 12,960 of 14,400
ZDOT_SYNTH CLBLUT=162 CARRY8=0 DSP48E2=0
```
The default-case fault flag **never fires** on a real carrier pair — the datum always
selects itself, no address decode. The planted `+1` drives 12,960/14,400 off the lattice;
the 1,440 it misses are where the b-limb is zero and +1 still lands on a valid shell.

⛔ **THE TESTBENCH ASSERTS THE STRUCTURE, NOT A VALUE DUMP.** My first cut stored three
14,400-entry expected arrays and **hung xelab 11+ minutes** before I killed it. The
structural claim — nine shells, exact census, default never fires — is lighter *and*
stronger than a value-by-value comparison.

## ⛔ `znbody` — CORRECT, AND THE WRONG OBJECT

Built and verified first (relative element 0/150, separation norm 0/150, zero control
0/10 against plate1's `qmul` as oracle), at **51,055 CLB LUT / 5,205 CARRY8**. It is a
general-purpose quaternion ALU, which is precisely what this machine exists not to need.
Kept as the measurement of what the general form costs.

**Four real bugs between "it passed" and "it's right", and only the last was what I kept
diagnosing:**
1. **`plate1.qmul` asserted** — the exact `>>>1` is **VERTEX-ONLY**. The numerators-over-2
   factor goes to the **exponent** (`s += 1`, always exact), never a shift. A `>>>1` there
   would silently truncate and lose physics.
2. **The φ-limb identity I'd stated as general is vertex-only** — passed 30,000/30,000 on
   vertices, **failed 0/2050 on general states.** My own self-test caught my
   over-generalisation. The full form keeps all three terms.
3. **The radial scale was declared SIGNED** — a magnitude that cannot be negative, wrapping
   above 2²³: `s1 = 14,042,510` read as **−2,734,706**, norm 7.4× wrong.
4. **The conjugate overflowed on the most-negative limb** — `−512` at WQ=10 negates to
   itself, so `conj` silently was not exact on 8 of 1,200 checks. Needs WQ+1 bits.

⛔⛔ **I diagnosed "product width" THREE TIMES before probing an actual value, and was
wrong each time. One probe found it.** *My instrument is the suspect* applies to my own
reasoning about my own RTL.

## ⛔ TWO WIDTH TRAPS, OPPOSITE DIRECTIONS, BOTH MINE
- **One `W=24` for two different physical quantities** — orientation state and radial
  scale — inflated everything downstream: 142,907 CLB LUT. Separating them: 51,055.
- ⛔⛔⛔ **AND THE CO CAUGHT ME ONE STEP FROM THE OPPOSITE ERROR.** Every carrier limb is in
  {−2..2}, so I was about to shrink the state to 3 bits. **That census is true of the 120
  VERTICES; a body sits at an amplitude-weighted combination** (the pair form), so 3 bits
  would have asserted every body is exactly on a vertex and **thrown away eccentricity and
  sub-tick position — while every area column I was tracking improved.** M55 said it:
  *"anything that SCALES THE STATE destroys the cheapness."* Over-applying a native fact
  outside its domain is the same failure as importing a conventional one.

## ⚑ ALSO MEASURED THIS WATCH
- **H30 IS the w=0 equator** — identical sets. Orthogonality is **one fixed set transported
  by the group**: `q ⟂ p ⟺ conj(q)·p ∈ H30`, **14,400/14,400**. Nothing per-vertex.
- **The separation's `cos ψ` cross term was an artifact of MY polar coordinates** —
  `|d|² = Σd_m²` is four squares, and both forms agree to 1.980e-14. Gegenbauer, the
  centred expansion and the y-form were all expansions of a term I introduced; the
  `u = 0.723` non-convergence was my coordinates, not Venus and Earth.
- **`1/(a+bφ) = gal(a,b)/N`** — Galois conjugate is ONE ADD AND A NEGATE (6560/6560), so a
  golden division collapses to an **ordinary integer** reciprocal of the norm. ζ⁽¹⁾ has
  N = 1 and is free outright.
- Independently reproduced the orthogonality study's claims on our own carrier: degree 30
  (min=max), tick invariance 0 violations/14,400, self-orthogonality {0,30} with 16
  displacements, H30 = indices 45..74.

## OPEN
- **`zdot` takes CARRIER ELEMENTS.** A real body is an amplitude-weighted combination, so a
  full separation is these 9-valued dots **times amplitude products** — geometry discrete
  and free, amplitudes carrying the continuum. **NOT BUILT.**
- `znbody`'s 51,055 LUT stands as the general-form measurement; it should be replaced by
  the (label, amplitude) decomposition, not resized again.
- `zharm3` still not wired into the force path.
- The floor is still **first-order truncation in the variational derivation** (M66's J2²
  scaling). None of this touches it.
- GR still a hypothesis; ephemeris error of the input state still **NEVER MEASURED**.
