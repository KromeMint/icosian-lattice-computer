#!/usr/bin/env python3
"""exact_plane.py -- THE INVARIANT PLANE BASIS, DERIVED EXACTLY. No eigensolver, no trig.

Closes NATIVENESS_AUDIT.md section 5: gen_zorbit.py got the plane from np.linalg.eig.
THE PROVENANCE CHAIN HERE IS:
  1. C as a 4x4 matrix over Z[t] built from plate1's own qmul            (exact)
  2. C orthogonal  =>  C^-1 = C^T,  so  S = C + C^T is symmetric         (verified, exact)
  3. S's eigenvalues are 2cos84 = p7(t) and 2cos204 = p17(t)             (exact ring elements)
  4. the A-plane = ker(S - p7 I), by exact Gaussian elimination over Q(t)
  5. an ORTHOGONAL pair in it: e1 = v,  e2 = C v - (p7/2) v
     (because v.Cv = |v|^2 cos84 = |v|^2 p7/2, so e2 . e1 = 0 EXACTLY in the ring)
  6. t itself to arbitrary precision by NEWTON ON Psi30 IN FRACTIONS -- no cos() call
  7. the two normalisations (the only square roots) by integer Newton at that precision
  8. round to Z[phi] fixed point for golden_mul_cp
⇒ steps 1-5 are exact ring algebra; 6-7 are arbitrary precision with a stated digit count;
  8 is the only approximation, and it is the one the hardware forces.
"""
import sys, os
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "plate1"))
import ring30 as R
from zphi import qmul, qconj, ZERO as ZZ, TWO
from plate import g5, g6

# ---------------------------------------------------------------------------- the matrix
def C_over_ring():
    """column j = C(e_j); entries are (a + b phi)/2 embedded in Z[t]."""
    M = [[None]*4 for _ in range(4)]
    for j in range(4):
        q = [ZZ, ZZ, ZZ, ZZ]
        q[j] = TWO                      # the basis quaternion with component value 1
        img = qmul(qmul(g5, tuple(q)), g6)
        for i in range(4):
            a, b = img[i]
            M[i][j] = R.smul(F(1, 2), R.from_zphi(a, b))
    return M

def mat_mul(A, B):
    n = len(A)
    return [[ _sum(R.mul(A[i][k], B[k][j]) for k in range(n)) for j in range(n)]
            for i in range(n)]
def _sum(it):
    s = R.ZERO
    for x in it: s = R.add(s, x)
    return s
def transpose(A): return [[A[j][i] for j in range(len(A))] for i in range(len(A))]
def mat_add(A, B): return [[R.add(A[i][j], B[i][j]) for j in range(len(A))] for i in range(len(A))]
def mat_sub(A, B): return [[R.sub(A[i][j], B[i][j]) for j in range(len(A))] for i in range(len(A))]
def ident(n, s=R.ONE):
    return [[s if i == j else R.ZERO for j in range(n)] for i in range(n)]
def mat_vec(A, v): return [_sum(R.mul(A[i][k], v[k]) for k in range(len(v))) for i in range(len(A))]
def dot(u, v): return _sum(R.mul(u[k], v[k]) for k in range(len(u)))

def kernel_basis(K):
    """exact Gaussian elimination over Q(t); returns a basis of ker K."""
    n = len(K)
    A = [row[:] for row in K]
    piv = []; row = 0
    for col in range(n):
        sel = None
        for r in range(row, n):
            if not R.is_zero(A[r][col]): sel = r; break
        if sel is None: continue
        A[row], A[sel] = A[sel], A[row]
        iv = R.inv(A[row][col])
        A[row] = [R.mul(iv, x) for x in A[row]]
        for r in range(n):
            if r != row and not R.is_zero(A[r][col]):
                f = A[r][col]
                A[r] = [R.sub(A[r][c], R.mul(f, A[row][c])) for c in range(n)]
        piv.append(col); row += 1
        if row == n: break
    free = [c for c in range(n) if c not in piv]
    out = []
    for fc in free:
        v = [R.ZERO]*n
        v[fc] = R.ONE
        for i, pc in enumerate(piv):
            v[pc] = R.neg(A[i][fc])
        out.append(v)
    return out

# ------------------------------------------------- t to arbitrary precision, NO cos() call
def t_exact(digits=60):
    """the root of Psi30 near 1.956, by Newton in exact rationals. No trig anywhere."""
    x = F(19563, 10000)
    tol = F(1, 10**(digits + 10))
    for _ in range(400):
        f  = x**4 + x**3 - 4*x*x - 4*x + 1
        fp = 4*x**3 + 3*x*x - 8*x - 4
        d = f / fp
        x = x - d
        if abs(d) < tol: break
    return x

def ev(a, tval):
    """evaluate a ring element at a rational t."""
    return sum(a[i] * tval**i for i in range(R.DEG))

def isqrt_frac(q, digits=60):
    """sqrt of a positive Fraction to `digits` places, as a Fraction. Integer Newton."""
    import math
    scale = 10**(2*digits)
    n = (q.numerator * scale) // q.denominator
    r = math.isqrt(n)
    return F(r, 10**digits)


# ---------------------------------------------------------------------------------------
# THE PUBLIC ENTRY POINT. Returns the orthonormal plane basis with NO eigensolver and NO
# trig call anywhere in the provenance chain.
# ---------------------------------------------------------------------------------------
def exact_basis(digits=60):
    """(u1, u2, t, phi) -- the 84-deg invariant plane's orthonormal basis as exact Fractions.

    Chain: qmul -> C over Z[t] -> S = C + C^T -> ker(S - p7 I) -> orthogonal pair ->
           t by Newton on Psi30 in Fractions -> integer-Newton square roots.
    Every step before the last two is EXACT RING ALGEBRA; the last two are arbitrary
    precision with `digits` stated. Asserts at each stage rather than trusting.
    """
    C = C_over_ring()
    CT = transpose(C)
    P = mat_mul(C, CT); I4 = ident(4)
    assert all(P[i][j] == I4[i][j] for i in range(4) for j in range(4)), \
        "C is not orthogonal in the ring -- the carrier or qmul changed"
    S = mat_add(C, CT)
    assert all(S[i][j] == S[j][i] for i in range(4) for j in range(4)), "S not symmetric"
    lamA, lamB = p_cheb_A(), p_cheb_B()
    Z = mat_mul(mat_sub(S, ident(4, lamA)), mat_sub(S, ident(4, lamB)))
    assert all(R.is_zero(Z[i][j]) for i in range(4) for j in range(4)), \
        "(S-lamA)(S-lamB) != 0 -- the eigenvalues are not p7 and p17"
    K = mat_sub(S, ident(4, lamA))
    B = kernel_basis(K)
    assert len(B) == 2, f"the A-plane kernel is dimension {len(B)}, must be 2"
    v = B[0]
    Cv = mat_vec(C, v)
    e1 = v
    e2 = [R.sub(Cv[k], R.mul(R.smul(F(1, 2), lamA), v[k])) for k in range(4)]
    assert R.is_zero(dot(e1, e2)), "the orthogonal pair is not orthogonal in the ring"
    tv = t_exact(digits)
    res = tv**4 + tv**3 - 4*tv*tv - 4*tv + 1
    assert abs(res) < F(1, 10**(digits - 5)), "Newton on Psi30 did not converge"
    E1 = [ev(x, tv) for x in e1]; E2 = [ev(x, tv) for x in e2]
    L1 = isqrt_frac(sum(x*x for x in E1), digits)
    L2 = isqrt_frac(sum(x*x for x in E2), digits)
    u1 = [x / L1 for x in E1]; u2 = [x / L2 for x in E2]
    phi = tv**3 - 3*tv
    one = F(1, 10**(digits - 10))
    assert abs(sum(x*x for x in u1) - 1) < one and abs(sum(x*x for x in u2) - 1) < one, \
        "normalisation failed"
    assert abs(sum(a*b for a, b in zip(u1, u2))) < one, "lost orthogonality in normalisation"
    return u1, u2, tv, phi

def p_cheb_A(): return R.p_cheb(7)      # 2 cos 84
def p_cheb_B(): return R.p_cheb(17)     # 2 cos 204

def zfix_exact(x, W, phi):
    """best (a + b phi)/2^W for an exact Fraction x. phi is the EXACT rational p3(t)."""
    S_ = 2**W; best = None
    for b in range(-3*S_ - 2, 3*S_ + 3):
        a = round(x*S_ - b*phi)
        r = abs(x - F(a, S_) - F(b, S_)*phi)
        if best is None or r < best[0]: best = (r, a, b)
    return best[1], best[2]


# ---------------------------------------------------------------------------------------
# COST-OPTIMAL LITERALS, AND THE BASIS ROTATION AS A FREE KNOB. 090320Z.
# ⛔ The objective is MINIMUM COST SUBJECT TO AN ACCURACY MARGIN, not minimum residual.
#    Picking the closest literal buys precision the physics cannot use and pays LUTs for
#    it -- the M56 error class. And since ANY rotation inside the plane is a valid readout
#    basis (it only moves the phase origin, which the seed absorbs), C^k gives 30 exactly
#    derivable choices and the cheapest one is a free win.
# ---------------------------------------------------------------------------------------
def naf_weight(n):
    """non-adjacent-form weight: the number of adds a constant multiply costs."""
    n = abs(int(n)); w = 0
    while n:
        if n & 3 == 3: w += 1; n += 1
        elif n & 1:    w += 1; n -= 1
        n >>= 1
    return w

def cheapest_literal(x, W, tol, phi_f):
    """cheapest (a,b) with |x - (a+b phi)/2^W| <= tol. x and phi_f are floats here; the
       CHOICE is then re-verified exactly by the caller."""
    S = 2 ** W; best = None
    for b in range(-2 * S, 2 * S + 1):
        a = round(x * S - b * phi_f)
        r = abs(x - (a + b * phi_f) / S)
        if r > tol: continue
        key = (naf_weight(a) + naf_weight(b), abs(a) + abs(b))
        if best is None or key < best[0]: best = (key, a, b, r)
    if best is None:
        for b in range(-2 * S, 2 * S + 1):
            a = round(x * S - b * phi_f); r = abs(x - (a + b * phi_f) / S)
            if best is None or r < best[3]:
                best = ((naf_weight(a) + naf_weight(b), abs(a) + abs(b)), a, b, r)
    return best[1], best[2], best[3]

def rotated_bases(digits=40):
    """all 30 exactly-derivable rotations of the plane basis, as float 4-vectors.
       C is orthogonal so rotating in double is numerically stable; the SEED of the
       chain is still exact ring algebra."""
    import numpy as np
    u1, u2, tv, phi = exact_basis(digits)
    C = C_over_ring()
    Cn = np.array([[R.tofloat(C[i][j]) for j in range(4)] for i in range(4)])
    a1 = np.array([float(x) for x in u1]); a2 = np.array([float(x) for x in u2])
    out = []
    for k in range(30):
        out.append((k, a1.copy(), a2.copy()))
        a1, a2 = Cn @ a1, Cn @ a2
    return out, float(phi)


def exact_basis_B(digits=60):
    """the 204-deg plane, same derivation with lambda_B = p17(t). The tick rotates BOTH
       planes for free from the SAME registers, so this is a second readout channel at the
       cost of its projection literals only -- no extra tick, no extra state."""
    C = C_over_ring(); CT = transpose(C)
    S = mat_add(C, CT)
    lamB = p_cheb_B()
    K = mat_sub(S, ident(4, lamB))
    B = kernel_basis(K)
    assert len(B) == 2, f"the B-plane kernel is dimension {len(B)}, must be 2"
    v = B[0]; Cv = mat_vec(C, v)
    e1 = v
    e2 = [R.sub(Cv[k], R.mul(R.smul(F(1, 2), lamB), v[k])) for k in range(4)]
    assert R.is_zero(dot(e1, e2)), "B-plane pair not orthogonal in the ring"
    tv = t_exact(digits)
    E1 = [ev(x, tv) for x in e1]; E2 = [ev(x, tv) for x in e2]
    L1 = isqrt_frac(sum(x*x for x in E1), digits)
    L2 = isqrt_frac(sum(x*x for x in E2), digits)
    return [x/L1 for x in E1], [x/L2 for x in E2], tv, tv**3 - 3*tv
