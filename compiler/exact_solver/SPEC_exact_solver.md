# Compiler-on-Silicon — Exact ℚ(√5) Ledger Solver

**What it is.** The exact half of the PRIME compiler, on the proven golden ALU + seam. It solves a
ledger over the golden field **without numeric relaxation and without floating point** — the class
the framework actually targets (linear and quadratic ledgers whose roots lie in ℚ(√5) = ℚ[φ]).
The transcendental / discrete-search cases are the honest frontier and are out of this scope.

## Why this is the right first target

`prime_exact.py` today does *numeric relax → float recovery → exact verify*. The float recovery
(`from_conjugate_pair`, `√5`, `limit_denominator`) is the only un-silicon step. The seam result removes
the need for it: the **fold is the seam** (`(a,b) ↦ (a, a−b)`, and its intermediate conjugate
`(a+b, −b)`), both exact and on silicon. So for ℚ(√5) roots we skip numeric iteration entirely and
solve in closed form on the ring.

## The exact algorithm (no floats)

Input: a ledger reduced to quadratic normal form **x² = p·x + q**, with p, q rational (the parse /
reduce is the host-side front end; the silicon solver takes coefficients).

1. **Discriminant** D = p² + 4q.  *(golden/integer mul + add)*
2. **Field decision by perfect-square tests** *(exact — no √ of a non-square is ever taken):*
   - if **D = m²** (perfect square): roots are **rational**, `x = (p ± m)/2` (b = 0).
   - elif **D = 5·k²**: roots are in **ℚ(√5)** — since √D = k√5 = k(2φ−1):
       `x = (p ∓ k)/2 + (±k)·φ`  →  `a = (p∓k)/2, b = ±k`.
   - else: **no exact representation** — reported honestly (the root lies in another field, e.g. √2).
3. **The second foot is free.** The other root is the Galois conjugate `(a+b, −b)` — the `golden_seam`
   "across" intermediate (conjugate before the φ² scale). No search, no re-solve; the fold returns it.
4. **Exact verify.** Substitute each root into the ledger; accept iff `imbalance.is_zero()` in ℤ[φ].
   Nothing is accepted on a tolerance. *(golden_mul/golden_add + zero-compare)*

Linear ledger `p·x = q` is the degenerate case: `x = q/p` (one rational), same verify.

## Primitives and where they live

| Need | Primitive | Status |
|---|---|---|
| p², 4q, ledger substitution | `golden_mul`, `golden_add` | ✅ silicon |
| the fold / second foot (conjugate `(a+b,−b)`) | `golden_seam` (across-intermediate) | ✅ silicon, 0 DSP |
| exact verify (is_zero) | ALU + compare | ✅ silicon |
| **discriminant root** — integer `isqrt` + perfect-square test on D and D/5 | **NEW: small exact integer unit** | to build |
| hold the `/2` (half-integers) and any rational | **representation choice** (below) | to decide |

**The one genuinely new block** is an exact integer `isqrt` + perfect-square test — bounded, iterative
(a few hundred LUT), **no DSP required** and **no float**. It is the "does this root live in the ring"
oracle; everything downstream is the golden ALU + the seam.

## The representation decision (the real design fork)

Exact golden values here are over **ℚ[φ]**, not ℤ[φ]: the `/2` in `(p∓k)/2` and linear's `q/p`
introduce denominators. Two options:

- **(A) power-of-2 scale** — carry each golden pair with a shared 2^s denominator; `/2` is a scale
  bump, comparisons clear to a common scale. Lean, integer-only, but only exact for dyadic
  denominators. Sufficient for `/2`; linear `q/p` needs more.
- **(B) num/den rationals** — each golden component a fraction, with a gcd-normalize step. Fully
  general, heavier (≈2× words + a gcd unit).

Recommendation: **(A) for the quadratic ℚ(√5) core** (only `/2` appears once the discriminant is a
clean square), and gate linear-with-nontrivial-denominator behind (B) or handle it host-side. This
keeps the silicon solver integer + power-of-2 and 0-divide.

## What it does NOT do (honest frontier)

- **Roots outside ℚ(√5)** (√2, transcendentals): reported "no exact representation," not faked.
- **Higher degree / discrete search:** needs the *numeric relaxation + search* machine — a separate
  build, and the framework's stated open frontier.

## Cost / fit

Dominated by `golden_mul` (a handful, modest DSP) + the small `isqrt` (LUT, 0 DSP) + control (tiny).
Co-resident with the arithmetic certifier and the permutation engine with room to spare — it is a
small addition to what is already on the part.

## Open items

1. **Representation:** (A) power-of-2 scale vs (B) num/den. Recommend (A) for the core.
2. **The seam-vs-B1 question** (`S = M∘L(g₀)` A4-dilation vs the seam): this concerns the **12-scale fabric
   roadmap**, NOT this solver. This solver uses the *bare Galois conjugate* `(a+b,−b)`, which is
   unambiguous and already silicon — so the B1 question does not gate it.

## Build order (proposed)

1. `isqrt` + perfect-square unit — write + exhaustively verify (bounded range).
2. `exact_solver` datapath: discriminant → field test → roots → conjugate (seam) → verify. Emulate
   against `prime_exact.py`'s exact cases (`3x=12`, `x²=1+x→φ`, `x²+6=5x→{2,3}`, `x²=2→no-rep`).
3. Synth for the measured fit; then co-resident with the ALU.
