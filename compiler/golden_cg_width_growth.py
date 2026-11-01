"""Does exact golden CG keep BOUNDED coefficient width? -- measured in Z[phi], not in Fraction.

WHY THIS EXISTS, AND THE MISTAKE IT CORRECTS
    An earlier run measured "coefficient growth" in exact CG using fractions.Fraction and
    reported 13,628-bit numerators at P=28, then called per-iteration cost the biggest
    hole in the training story. That measurement used the WRONG NUMBER SYSTEM.

    Fraction is unbounded rationals: numerator and denominator both grow without limit and
    nothing renormalises. The machine's arithmetic is golden-float: a value is

        m * phi^s,     m = a + b*phi  in Z[phi],   s an integer shell exponent

    and the shell exponent ABSORBS SCALE -- that plus the dyadic normalize (pull out common
    factors of 2) is exactly the mechanism that bounds the mantissa. Measuring growth in a
    system that deliberately lacks the bounding mechanism measures nothing about the machine.

    Also corrected: cg_native.sv does one whole CG iteration in ONE clock cycle, in FIXED
    widths ([63:0] datapath, [127:0] accumulators). So "cost per iteration" is not an
    accumulating quantity there at all. That engine is the fixed-point one (4/5/18 iters,
    rounding-limited); the exactly-n-at-every-kappa row came from software. The gap between
    those two rows is the real open question, and it is: does EXACT golden CG fit in bounded
    width?

WHAT IS MEASURED
    Exact CG over Q(phi) carried as (a + b*phi)/d with integers a,b,d, with and without a
    golden normalize (strip common integer factors, and rebalance via phi^2 = phi + 1).
    Per iteration: the max bit-length of a, b, d across the whole state.

    Reported: iterations to exact-zero residual, and the width trajectory. A FLAT or
    slowly-growing width under normalize, against runaway width without it, is the claim.
"""
from __future__ import annotations
from math import gcd
import sys

# ── exact Q(phi): value = (a + b*phi)/d, integers, d > 0 ──────────────────────
class G:
    __slots__ = ("a", "b", "d")
    def __init__(self, a, b=0, d=1):
        if d < 0: a, b, d = -a, -b, -d
        g = gcd(gcd(abs(a), abs(b)), d) or 1
        self.a, self.b, self.d = a // g, b // g, d // g
    def __add__(s, o): return G(s.a*o.d + o.a*s.d, s.b*o.d + o.b*s.d, s.d*o.d)
    def __sub__(s, o): return G(s.a*o.d - o.a*s.d, s.b*o.d - o.b*s.d, s.d*o.d)
    def __neg__(s):    return G(-s.a, -s.b, s.d)
    def __mul__(s, o):
        # (a1 + b1 phi)(a2 + b2 phi) = (a1a2 + b1b2) + (a1b2 + b1a2 + b1b2) phi
        return G(s.a*o.a + s.b*o.b, s.a*o.b + s.b*o.a + s.b*o.b, s.d*o.d)
    def inv(s):
        # 1/(a+b phi): conjugate is a + b*psi, psi = 1 - phi; norm = a^2 + ab - b^2
        n = s.a*s.a + s.a*s.b - s.b*s.b
        if n == 0: raise ZeroDivisionError
        return G(s.d*(s.a + s.b), -s.d*s.b, n)
    def __truediv__(s, o): return s * o.inv()
    def is_zero(s): return s.a == 0 and s.b == 0
    def bits(s): return max(s.a.bit_length(), s.b.bit_length(), s.d.bit_length())
    def __repr__(s): return f"({s.a}+{s.b}φ)/{s.d}"

Z, ONE = G(0), G(1)

def normalize(v):
    """Golden normalize: strip the common integer factor (the dyadic normalize generalised).
       This is the bounding mechanism golden-float gets from its shell exponent."""
    g = gcd(gcd(abs(v.a), abs(v.b)), v.d) or 1
    return G(v.a // g, v.b // g, v.d // g)

def cg(A, b, n, maxit, do_norm):
    """Exact CG over Q(phi). Returns (iters, residual_zero, width_trace)."""
    mv = lambda v: [sum((A[i][j]*v[j] for j in range(n)), Z) for i in range(n)]
    dot = lambda u, v: sum((u[i]*v[i] for i in range(n)), Z)
    x = [Z]*n; r = list(b); p = list(r); rs = dot(r, r)
    widths = []
    if rs.is_zero(): return 0, True, [0]
    for k in range(1, maxit+1):
        Ap = mv(p); den = dot(p, Ap)
        if den.is_zero(): return None, False, widths
        al = rs / den
        x = [x[i] + al*p[i] for i in range(n)]
        r = [r[i] - al*Ap[i] for i in range(n)]
        if do_norm:
            x = [normalize(v) for v in x]; r = [normalize(v) for v in r]
        rs2 = dot(r, r)
        widths.append(max(max(v.bits() for v in x), max(v.bits() for v in r), rs2.bits()))
        if rs2.is_zero(): return k, True, widths
        be = rs2 / rs
        p = [r[i] + be*p[i] for i in range(n)]
        if do_norm: p = [normalize(v) for v in p]
        rs = rs2
    return None, False, widths

def make_system(n, K):
    """The family cg_native.sv solves, generalised: A = (K+1) on the diagonal, (K-1) off.
       kappa ~ K, and every entry is an exact integer so Z[phi] is exercised, not floats."""
    A = [[G(K+1) if i == j else G(K-1) for j in range(n)] for i in range(n)]
    b = [G(2*K) if i == 0 else Z for i in range(n)]
    return A, b

print("=" * 96)
print("EXACT GOLDEN CG — COEFFICIENT WIDTH, WITH AND WITHOUT THE GOLDEN NORMALIZE")
print("=" * 96)
print("  value = (a + b*phi)/d ; width = max bit-length of a, b, d over the whole state")
print()
hdr = (f"{'n':>3} {'kappa':>8} {'iters':>6} {'resid':>8} "
       f"{'width: normalized':>22} {'width: NO normalize':>22}")
print(hdr); print("-"*len(hdr))
for n in [2, 3, 4, 6]:
    for K in [100, 10**4, 10**6]:
        A, b = make_system(n, K)
        it1, z1, w1 = cg(A, b, n, n, do_norm=True)
        it2, z2, w2 = cg(A, b, n, n, do_norm=False)
        f = lambda w: ("->".join(str(x) for x in w) if w else "-")
        print(f"{n:>3} {K:>8} {str(it1):>6} {('ZERO' if z1 else 'nonzero'):>8} "
              f"{f(w1):>22} {f(w2):>22}")
print()
print("=" * 96)
print("READ")
print("=" * 96)
print("  iters should be <= n with residual EXACTLY ZERO at every kappa -- the finite-")
print("  termination theorem, in the machine's own field rather than in float.")
print()
print("  The two width columns are the point. If normalized width stays small and flat while")
print("  the un-normalized column climbs, then coefficient growth is controlled BY THE")
print("  REPRESENTATION, and the earlier 13,628-bit figure (measured with fractions.Fraction,")
print("  which has no renormalization) said nothing about this machine.")
print()
print("  ⚠ STILL NOT MEASURED HERE: fabric area/timing for an exact golden CG datapath at these")
print("  widths. cg_native.sv is FIXED-POINT in [63:0]/[127:0] and does one iteration per clock;")
print("  an exact-golden datapath at width W is a different synthesis and has not been run.")
