"""Is the per-solve 'scaling exponent' a property of the PROBLEM or of float64?

CONTEXT. A float64 sweep measured CG-iters/solve ~ P^0.326 on a 1-hidden-layer MLP
and ~P^1.424 on a single-head attention block, and the attention runs stopped
converging entirely by P=228. But an independent measurement of the Gauss-Newton
Hessian spectrum showed the effective rank stays THIN on attention (eff/P falls
0.047 -> 0.020). A thin Hessian with a rising iteration count is the signature of
ARITHMETIC failure, not of the problem.

CG has a finite-termination THEOREM: in exact arithmetic it terminates in at most n
steps for an n-dimensional system, with zero residual, for ANY condition number. In
floating point the theorem fails -- rounding destroys conjugacy of the search
directions, so the iteration count becomes condition-number dependent. IAM_Optimization_On_RTL
(21 SEP) already reported this on the machine's own arithmetic: fixed-point CG took
4/5/18 iterations at kappa=1e2/1e3/1e4 while golden-exact took exactly 2 every time.

THIS SCRIPT tests that claim on the REAL Gauss-Newton systems of both models, not on
synthetic SPD matrices: form G = J^T J / m + lambda I at theta0, solve with (a) float64
CG and (b) EXACT rational CG, and count iterations.

Exact rationals (fractions.Fraction) stand in for the golden field: the finite-
termination theorem depends on EXACTNESS, not on which field. Z[phi] adds phi and a
dyadic normalize that bounds coefficient growth -- which is the part Fraction does NOT
model, and the honest cost caveat is stated in the output.
"""
from __future__ import annotations
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
import sys, time
import numpy as np
from fractions import Fraction as F
sys.path.insert(0, _os.path.join(_ROOT, "compiler"))
from transformer_block_exponent import make_mlp, make_attn

DEN = 10 ** 14          # rationalisation denominator for the exact path

def gn_system(pb, lam):
    """Explicit Gauss-Newton normal equations at theta0: (J^T J/m + lam I) d = g."""
    P = pb["P"]; t = pb["theta0"]; r = pb["resid"](t); m = len(r)
    J = np.zeros((m, P))
    for i in range(P):
        e = np.zeros(P); e[i] = 1.0
        J[:, i] = pb["Jv"](t, e)
    G = J.T @ J / m + lam * np.eye(P)
    g = pb["JTu"](t, r / m)
    return G, g

def cg_float(A, b, maxit, rtol=1e-12):
    x = np.zeros_like(b); r = b - A @ x; p = r.copy(); rs = r @ r
    b0 = np.sqrt(rs) or 1.0
    for k in range(1, maxit + 1):
        Ap = A @ p; den = p @ Ap
        if den == 0: return None, float(np.sqrt(rs) / b0)
        a = rs / den; x += a * p; r -= a * Ap; rs2 = r @ r
        if np.sqrt(rs2) <= rtol * b0: return k, float(np.sqrt(rs2) / b0)
        p = r + (rs2 / rs) * p; rs = rs2
    return None, float(np.sqrt(rs) / b0)

def cg_exact(A, b, maxit):
    n = len(b)
    Af = [[F(int(round(v * DEN)), DEN) for v in row] for row in A]
    bf = [F(int(round(v * DEN)), DEN) for v in b]
    mv = lambda v: [sum(Af[i][j] * v[j] for j in range(n)) for i in range(n)]
    dot = lambda u, v: sum(u[i] * v[i] for i in range(n))
    x = [F(0)] * n; r = list(bf); p = list(r); rs = dot(r, r)
    if rs == 0: return 0, True, 0
    maxbits = 0
    for k in range(1, maxit + 1):
        Ap = mv(p); den = dot(p, Ap)
        if den == 0: return None, False, maxbits
        a = rs / den
        x = [x[i] + a * p[i] for i in range(n)]
        r = [r[i] - a * Ap[i] for i in range(n)]
        rs2 = dot(r, r)
        maxbits = max(maxbits, max(xi.numerator.bit_length() for xi in x))
        if rs2 == 0: return k, True, maxbits
        p = [r[i] + (rs2 / rs) * p[i] for i in range(n)]; rs = rs2
    return None, False, maxbits

print("=" * 104)
print("EXACT vs FLOAT64 CG ON THE REAL GAUSS-NEWTON SYSTEMS")
print("=" * 104)
print("  theorem: exact CG terminates in <= n steps, residual exactly 0, independent of kappa")
print("  lambda is the LM damping; smaller lambda = worse conditioning = where float64 breaks")
print()
hdr = (f"{'model':<6} {'P':>5} {'lambda':>8} {'cond(G)':>10} "
       f"{'float iters':>12} {'float rel-res':>14} {'EXACT iters':>12} {'exact resid':>13} {'max bits':>9} {'s':>7}")
print(hdr); print("-" * len(hdr))

CASES = []
for H in [4, 8]:
    CASES.append(("MLP", lambda H=H: make_mlp(H, 0)))
for d in [2, 3]:
    CASES.append(("ATTN", lambda d=d: make_attn(d, d, 0)))

for tag, mk in CASES:
    pb = mk()
    for lam in [1e-3, 1e-6, 1e-9]:
        G, g = gn_system(pb, lam)
        P = pb["P"]
        cond = float(np.linalg.cond(G))
        t0 = time.time()
        kf, rf = cg_float(G, g, maxit=60 * P)
        ke, exact_zero, bits = cg_exact(G, g, maxit=P)
        dt = time.time() - t0
        print(f"{tag:<6} {P:>5} {lam:>8.0e} {cond:>10.2e} "
              f"{str(kf):>12} {rf:>14.2e} {str(ke):>12} "
              f"{('EXACTLY 0' if exact_zero else 'nonzero'):>13} {bits:>9} {dt:>7.1f}", flush=True)

print()
print("=" * 104)
print("READ")
print("=" * 104)
print("  If float iters RISE as lambda falls (conditioning worsens) while EXACT iters stay <= P")
print("  with residual exactly 0, then the measured 'scaling exponent' is a float64 artifact and")
print("  not a property of the model. That applies to BOTH P^0.326 (MLP) and P^1.424 (attention).")
print()
print("  HONEST COST CAVEAT: exact rationals pay coefficient growth -- the 'max bits' column is")
print("  the largest numerator bit-length reached. Z[phi] on the machine bounds this with the")
print("  golden representation + dyadic normalize (golden_opt.sv / cg_native.sv), which Fraction")
print("  does NOT model. So this script proves the ITERATION claim, not the per-iteration cost.")
