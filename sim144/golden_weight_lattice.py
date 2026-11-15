#!/usr/bin/env python3
"""
golden_weight_lattice.py -- the cheap-weight set is a 2D LATTICE, not a power ladder.

⛔ WHY THIS SUPERSEDES golden_multiply_free.py section 3. There I quantized weights to
   +/- phi^k: a ONE-parameter ladder. But a machine word is an integer PAIR (a,b) meaning
   a + b*phi, so the representable set is the 2D lattice Z + Z*phi. The CO's point: both
   signs / both lineages are usable -- phi and psi = 1-phi = -1/phi are both units, and
   sigma (which the seam applies) maps one to the other. Restricting to phi^k discarded
   nearly every representable value.

COST MODEL, stated up front so the comparison is honest:
   w*x for w = a + b*phi  =  a*x  +  b*(phi*x)
     phi*x          : 1 add                    [(a,b)->(b,a+b), from golden_seam.sv's algebra]
     multiply by an integer n : CSD (canonical signed digit) shift-add, cost = nonzero digits
   so  cost(w) = csd(|a|) + csd(|b|) + (1 if b else 0)   adds.  NO multiplier, NO DSP.

Compared at EQUAL cost against:
   +/- 2^k   (ordinary shift-add nets)   cost 1
   +/- phi^k (what I measured before)    cost |k|
"""
import random, math, sys
from functools import lru_cache

PHI = (1 + 5 ** 0.5) / 2
PSI = 1 - PHI                      # = -1/phi, the conjugate root

@lru_cache(maxsize=None)
def csd_cost(n):
    """nonzero digits in canonical signed digit form = number of shift-adds."""
    n = abs(n); c = 0
    while n:
        if n & 1:
            c += 1
            n = n + 1 if (n & 2) else n - 1          # NAF: absorb runs of 1s
        n >>= 1
    return c

def wcost(a, b):
    return csd_cost(a) + csd_cost(b) + (1 if b else 0)

# ---------------------------------------------------------------- build the cheap-weight sets
def lattice_upto(maxcost, B=64):
    """all a+b*phi with cost <= maxcost"""
    out = {}
    for a in range(-B, B + 1):
        for b in range(-B, B + 1):
            if a == 0 and b == 0: continue
            c = wcost(a, b)
            if c <= maxcost:
                v = a + b * PHI
                if v != 0: out.setdefault(round(v, 12), c)
    return sorted(out.keys())

def powers(base, kmin=-30, kmax=30):
    s = set()
    for k in range(kmin, kmax + 1):
        v = base ** k
        s.add(v); s.add(-v)
    return sorted(s)

def quantize_rmse(vals, xs):
    vals = sorted(vals)
    import bisect
    num = den = 0.0
    for x in xs:
        i = bisect.bisect_left(vals, x)
        cands = vals[max(0, i-1): i+2]
        q = min(cands, key=lambda c: abs(c - x))
        num += (q - x) ** 2; den += x * x
    return (num / den) ** 0.5

rng = random.Random(0)
xs = [rng.gauss(0, 1) for _ in range(20000)]

print("=" * 86)
print("psi IS A UNIT TOO -- confirm both roots satisfy x^2 = x + 1 and are units in Z[phi]")
print("=" * 86)
for nm, v, pair in (("phi", PHI, (0,1)), ("psi = 1-phi", PSI, (1,-1)), ("phi^-1 = phi-1", PHI-1, (-1,1))):
    a, b = pair
    norm = a*a + a*b - b*b                   # N(a+b phi), multiplicative, +/-1 for units
    print(f"  {nm:16s} = {v:+.6f}   pair {str(pair):8s}  N = {norm:+d}  "
          f"{'UNIT' if abs(norm)==1 else 'not a unit'}   x^2-x-1 = {v*v-v-1:+.1e}")
print("  ⇒ phi, psi and phi^-1 are all units. sigma swaps phi <-> psi, and the seam APPLIES sigma.")
print("  ⇒ psi^k = (-1)^k phi^-k, so psi adds no new MAGNITUDES -- but it is reachable for free")
print("    via the seam, and the full lattice Z + Z*phi is what actually matters.")

print()
print("=" * 86)
print("ACCURACY AT EQUAL ZERO-MULTIPLIER COST")
print("=" * 86)
p2  = powers(2.0)
pph = powers(PHI)
e_p2  = quantize_rmse(p2,  xs)
e_pph = quantize_rmse(pph, xs)
print(f"  {'weight set':<42} {'levels':>8} {'adds':>6} {'rel RMS err':>12}")
print("  " + "-" * 72)
print(f"  {'+/- 2^k  (shift-add nets)':<42} {len(p2):>8} {1:>6} {e_p2:>12.4f}")
print(f"  {'+/- phi^k  (my earlier, 1-D ladder)':<42} {len(pph):>8} {'|k|':>6} {e_pph:>12.4f}")
for mc in (1, 2, 3, 4, 5):
    L = lattice_upto(mc)
    e = quantize_rmse(L, xs)
    print(f"  {'a + b*phi, cost <= %d add(s)' % mc:<42} {len(L):>8} {mc:>6} {e:>12.4f}")

print()
L3 = lattice_upto(3); L2 = lattice_upto(2)
print("=" * 86)
print("VERDICT")
print("=" * 86)
e3 = quantize_rmse(L3, xs); e2 = quantize_rmse(L2, xs)
print(f"  +/- 2^k            cost 1 add    rel RMS {e_p2:.4f}")
print(f"  a+b*phi, cost<=2   cost 2 adds   rel RMS {e2:.4f}   ({e_p2/e2:.1f}x better than 2^k)")
print(f"  a+b*phi, cost<=3   cost 3 adds   rel RMS {e3:.4f}   ({e_p2/e3:.1f}x better than 2^k)")
print(f"  my earlier +/-phi^k claim ({e_pph:.4f}) was {e_pph/e3:.1f}x WORSE than the lattice at cost 3,")
print(f"  and it needs |k| adds -- up to 30. The ladder was the wrong object.")
print()
print("  ⛔ LIMITS: this is representation error on i.i.d. N(0,1), NOT trained-network")
print("     accuracy. No layer was trained. Accumulation still costs golden_add per term.")
print("     And none of this is RTL -- golden_mul.sv still ships four integer multiplies.")
