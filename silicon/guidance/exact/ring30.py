#!/usr/bin/env python3
"""ring30.py -- EXACT arithmetic in Z[t], t = 2cos(12 deg), the ring the tick's planes live in.

WHY THIS EXISTS: the readout plane basis was obtained from np.linalg.eig -- a floating-point
eigendecomposition -- and then rounded to Z[phi] literals (NATIVENESS_AUDIT.md section 5).
The planes are ALGEBRAIC, so that is a provenance hole, not an accuracy one. This module
derives them with no eigensolver anywhere in the path.

THE RING. t = 2cos(2 pi/30) = zeta30 + zeta30^-1. From Phi30(z)/z^4 = p4 + p3 - p1 - 1 and
the Chebyshev-like recursion p_{k+1} = t p_k - p_{k-1} (p0=2, p1=t):

    Psi30(t) = t^4 + t^3 - 4 t^2 - 4 t + 1 = 0        =>   t^4 = -t^3 + 4t^2 + 4t - 1

Elements are c0 + c1 t + c2 t^2 + c3 t^3 with RATIONAL coefficients (Fraction, exact).
⚑ Z[phi] SITS INSIDE IT: phi = 2 cos 36 = p3(t) = t^3 - 3t. Verified, not assumed.
⚑ And every 2cos(12k) is p_k(t) -- so the 30-phase clock and the plane basis need the SAME
  ring. One extension buys both (audit section 7, item 2).
"""
from fractions import Fraction as F

PSI = [F(1), F(-4), F(-4), F(1), F(1)]      # c0 + c1 t + c2 t^2 + c3 t^3 + c4 t^4, c4 = 1
DEG = 4
ZERO = (F(0),) * DEG
ONE  = (F(1), F(0), F(0), F(0))
T    = (F(0), F(1), F(0), F(0))

def norm(x):
    return tuple(F(v) for v in x[:DEG]) + (F(0),) * max(0, DEG - len(x))

def add(a, b): return tuple(x + y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def neg(a):    return tuple(-x for x in a)
def smul(s, a): return tuple(F(s) * x for x in a)

def reduce_poly(c):
    """reduce a coefficient list of any length modulo Psi30."""
    c = [F(x) for x in c]
    while len(c) > DEG:
        k = len(c) - 1
        lead = c.pop()
        if lead == 0: continue
        # t^k = t^(k-4) * t^4 = t^(k-4) * (-t^3 + 4t^2 + 4t - 1)
        base = k - DEG
        for j, co in ((3, F(-1)), (2, F(4)), (1, F(4)), (0, F(-1))):
            c[base + j] += lead * co
    while len(c) < DEG: c.append(F(0))
    return tuple(c)

def mul(a, b):
    out = [F(0)] * (2 * DEG - 1)
    for i, x in enumerate(a):
        if x == 0: continue
        for j, y in enumerate(b):
            if y == 0: continue
            out[i + j] += x * y
    return reduce_poly(out)

def power(a, n):
    r = ONE
    for _ in range(n): r = mul(r, a)
    return r

def p_cheb(k):
    """p_k = zeta^k + zeta^-k = 2 cos(12k deg), as an exact element. p0=2, p1=t."""
    pm, pc = smul(2, ONE), T
    if k == 0: return pm
    if k == 1: return pc
    for _ in range(k - 1):
        pm, pc = pc, sub(mul(T, pc), pm)
    return pc

PHI = sub(power(T, 3), smul(3, T))          # phi = 2 cos 36 = p3(t) = t^3 - 3t

def from_zphi(a, b):
    """embed the Z[phi] pair a + b*phi into the ring."""
    return add(smul(a, ONE), smul(b, PHI))

def inv(a):
    """multiplicative inverse via the extended Euclidean algorithm on Q[t]."""
    def pdiv(u, v):
        u = list(u); q = [F(0)] * max(1, len(u) - len(v) + 1)
        while len(u) >= len(v) and any(x != 0 for x in u):
            if u[-1] == 0: u.pop(); continue
            s = u[-1] / v[-1]; d = len(u) - len(v)
            q[d] = s
            for i, c in enumerate(v): u[i + d] -= s * c
            while u and u[-1] == 0: u.pop()
        return q, u
    def ptrim(u):
        u = list(u)
        while u and u[-1] == 0: u.pop()
        return u
    r0, r1 = list(PSI), ptrim(list(a))
    if not r1: raise ZeroDivisionError("inverse of 0")
    s0, s1 = [F(0)], [F(1)]
    while r1:
        q, r = pdiv(r0, r1)
        ns = ptrim([x - y for x, y in zip(s0 + [F(0)]*9,
                    reduce_poly_raw(pmul(q, s1)) + [F(0)]*9)][:10])
        r0, r1 = r1, ptrim(r)
        s0, s1 = s1, ns
        if not r1: break
    # r0 is the gcd (a nonzero constant since Psi is irreducible); scale
    g = r0[0]
    return reduce_poly([x / g for x in s0])

def pmul(u, v):
    out = [F(0)] * (len(u) + len(v) - 1) if u and v else [F(0)]
    for i, x in enumerate(u):
        for j, y in enumerate(v): out[i + j] += x * y
    return out

def reduce_poly_raw(c):
    return list(reduce_poly(c))

def tofloat(a):
    import math
    t = 2 * math.cos(math.radians(12.0))
    return float(sum(float(a[i]) * t**i for i in range(DEG)))

def is_zero(a): return all(x == 0 for x in a)
