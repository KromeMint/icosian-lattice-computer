# Compiler on Silicon — Exact ℚ(√5) Ledger Solver

**Date:** 2026-09-10  **Part:** AMD Kria KV260 / xck26-sfvc784-2LV-c
**What:** the exact stage of the framework compiler, running on the proven golden ALU +
integer `isqrt` + the golden seam (the fold). Solves ledgers over the golden field
**exactly — no floating point, no numeric relaxation.**

## Result (simulation, verified)

Solves `x² = p·x + q` and reports roots as `X = 2x` (integer golden pairs; x = X/2):

```
x^2 = x+1    -> GOLDEN    x0 = phi          x1 = 1-phi       (on-chip verify PASS)
x^2 = 5x-6   -> RATIONAL  x0 = 2            x1 = 3           (verify PASS)
x^2 = 3x-1   -> GOLDEN    x0 = 1+phi        x1 = 2-phi       (verify PASS)
x^2 = 7x-12  -> RATIONAL  x0 = 3            x1 = 4           (verify PASS)
x^2 = 2      -> NO EXACT REP  (root lies in Q(sqrt2), a different field — reported honestly)
x^2 = -1     -> OPEN          (malformed ledger — no reconciling term)
```

It finds **φ exactly** on integer hardware, the **fold returns the second foot** (each X1 is the
Galois conjugate of X0), an **on-chip exact substitution** confirms every root (`valid`), and the
frontier is honest — roots outside ℚ(√5) are reported as such, never approximated.

## Method (no floats)

Working in `X = 2x` keeps every value an integer golden pair (the `/2` is a final relabel):
1. Discriminant `D = p² + 4q`.
2. Perfect-square field test: `D = m²` → rational roots `X = p ± m`; `D = 5k²` → golden roots
   `X = (p∓k, ±2k)`; `D < 0` → open; else → no exact representation.
3. The **fold** (Galois conjugate `(a+b,−b)`, the golden-seam intermediate) hands back the second
   root — no search, no re-solve.
4. **Exact verify:** `X² == 2p·X + 4q` in ℤ[φ], golden-mul semantics — accepted only on an exact zero.

The one new primitive is an exact integer `isqrt` + perfect-square test (the "is this root in the
ring?" oracle) — bounded, 0 DSP, no float. Everything else is `golden_mul`/`golden_add` + the seam.

## Fit (post-synth, out-of-context)

| Resource | Used | % of part |
|---|---|---|
| CLB LUT | 3,858 | 3.3% |
| DSP48E2 | 6 | 0.5% |
| Block RAM | 0 | 0% |
| FF | 0 (combinational) | 0% |

Dominated by the two 40-bit `isqrt` units (a shared/iterative isqrt shrinks this); the 6 DSPs are
the golden multiplies. It fits alongside the arithmetic and permutation engines with room to spare.

## Scope and frontier

- **In scope:** linear and quadratic ledgers with roots in ℚ(√5) — the framework's continuous /
  multi-balance domain. Multi-root via the conjugate pair (both feet).
- **Frontier (reported honestly, not faked):** roots in other fields (√2, transcendentals) → no
  exact representation; higher-degree / discrete search → the numeric-relaxation + search machine,
  a separate build.
- The ledger→(p,q) reduction is the host-side compiler front end; the silicon takes coefficients.

## Artifacts

`isqrt.sv`, `exact_solver.sv`, `isqrt_tb.sv`, `exact_solver_tb.sv`, `synth_solver.tcl`,
`util_solver_synth.rpt`, `SPEC_exact_solver.md`.
