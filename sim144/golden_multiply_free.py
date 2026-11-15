#!/usr/bin/env python3
"""
golden_multiply_free.py -- is a MULTIPLY-FREE Z[phi] linear layer real?

⛔ WHY: I routed a 216 with NO golden arithmetic in it at all. The CO caught it. The
   shipped golden_mul.sv uses four integer `*` (-> DSP). But golden_seam.sv gives x phi^2
   for ONE ADD, and golden_add.sv is two adds. So the zero-multiplier operation set is:

       permute   free (the tick)
       sigma     (a,b) -> (a+b, -b)          1 add, 1 negate
       x phi^2   (a,b) -> (a+b, a+2b)        adds + one shift   [from golden_seam.sv]
       x phi^-2  (a,b) -> (2a-b, -a+b)       adds + one shift
       add       (a,b)+(c,d)                 2 adds

THREE THINGS CHECKED, all against exact Z[phi] (no floats in the algebra):
  1. do the seam formulas in golden_seam.sv actually equal sigma-then-x-phi^2? [read the RTL]
  2. can x phi^k for ANY integer k be built from those primitives, exactly, no multiply?
  3. what does restricting weights to +/- phi^k cost in representation error vs free reals?
     Control: the same restriction to +/- 2^k (ordinary shift-add nets).
"""
from fractions import Fraction as Fr
import math, sys
fails = []

# ---------------------------------------------------------------- exact Z[phi]: a + b*phi
def add(u, v):  return (u[0]+v[0], u[1]+v[1])
def neg(u):     return (-u[0], -u[1])
def sigma(u):   return (u[0]+u[1], -u[1])              # phi -> 1-phi ; matches golden_seam.sv
def mul(u, v):                                          # the thing we are NOT allowed to use
    a,b = u; c,d = v
    return (a*c + b*d, a*d + b*c + b*d)
PHI  = (0,1); ONE = (1,0); PHI2 = (1,1)                # phi^2 = phi + 1

# golden_seam.sv, verbatim:  ca=a+b ; cb=-b ; sa=ca+cb ; sb=ca+2cb
def seam_across_rtl(u):
    a,b = u
    ca, cb = a+b, -b
    return (ca+cb, ca+2*cb)
def seam_back_rtl(u):
    a,b = u                                            # ia=2a-b ; ib=-a+b ; ba=ia+ib ; bb=-ib
    ia, ib = 2*a-b, -a+b
    return (ia+ib, -ib)

print("="*78); print("1. DOES THE RTL SEAM EQUAL sigma THEN x phi^2?"); print("="*78)
bad = 0
for a in range(-6, 7):
    for b in range(-6, 7):
        u = (a,b)
        got  = seam_across_rtl(u)
        want = mul(sigma(u), PHI2)                     # sigma, then scale by phi^2
        if got != want:
            if bad < 4: print(f"  MISMATCH u={u}  rtl={got}  sigma*phi2={want}")
            bad += 1
print(f"  checked 169 inputs, mismatches: {bad}")
if bad: fails.append("RTL seam != sigma then x phi^2")
else:   print("  ⇒ CONFIRMED: golden_seam.sv across == mul(sigma(u), phi^2), exactly.")

# round trip
rt = sum(1 for a in range(-6,7) for b in range(-6,7) if seam_back_rtl(seam_across_rtl((a,b))) != (a,b))
print(f"  across->back round-trip failures: {rt}  (SPEC-0039 says mod-2^W self-consistent)")
if rt: fails.append("seam round-trip failed in exact arithmetic")

print(); print("="*78); print("2. x phi^k FROM PRIMITIVES ONLY -- no integer multiply"); print("="*78)
# phi^2 = phi+1 so (a,b)*phi^2 = (a+b, a+2b): all adds and one shift. phi^1 needs its own step:
def mul_phi(u):     a,b = u; return (b, a+b)           # (a+b*phi)*phi = a*phi + b*phi^2 = b + (a+b)phi
def mul_phi_inv(u):
    # ⛔ was (a+b,-a), which is wrong. phi^2=phi+1 => phi^-1 = phi-1 = (-1,1).
    #   Inverting (a,b)->(b,a+b): if (A,B)=(b,a+b) then b=A, a=B-A. So (a,b)->(b-a, a).
    a,b = u; return (b-a, a)                            # 1 subtract
def mul_phi_pow(u, k):
    """x phi^k using ONLY add/negate/shift-style steps. No `*` on data."""
    v = u
    if k >= 0:
        for _ in range(k): v = mul_phi(v)
    else:
        for _ in range(-k): v = mul_phi_inv(v)
    return v

bad = 0
for k in range(-12, 13):
    # exact reference by repeated exact mul (allowed in the ORACLE, not in the primitive path)
    ref = ONE
    if k >= 0:
        for _ in range(k): ref = mul(ref, PHI)
    else:
        inv = (-1,1)                                   # ⛔ was (1,-1) = 1-phi. phi^-1 = phi-1 = (-1,1).
        for _ in range(-k): ref = mul(ref, inv)
    for u in [(1,0),(0,1),(3,-2),(-5,4)]:
        got  = mul_phi_pow(u, k)
        want = mul(u, ref)
        if got != want:
            if bad < 5: print(f"  MISMATCH k={k} u={u} got={got} want={want}")
            bad += 1
print(f"  k in -12..12, four test values each: {bad} mismatches")
if bad: fails.append("mul_phi_pow does not match exact multiplication")
else:
    print("  ⇒ CONFIRMED: x phi^k is EXACT with zero integer multiplies, for all k tested.")
    print("     mul_phi:     (a,b) -> (b, a+b)      1 add")
    print("     mul_phi_inv: (a,b) -> (b-a, a)      1 subtract")
    print("     ⇒ scaling by phi^k costs |k| ADDS. No DSP, no carry chain beyond the add.")

print(); print("="*78); print("3. WHAT DOES RESTRICTING WEIGHTS TO +/- phi^k COST?"); print("="*78)
PHI_F = (1+5**0.5)/2
def best_pow(x, base, kmin=-24, kmax=24):
    if x == 0: return 0.0
    s = 1.0 if x > 0 else -1.0
    ax = abs(x)
    k = round(math.log(ax, base))
    k = max(kmin, min(kmax, k))
    cands = [base**kk for kk in range(max(kmin,k-2), min(kmax,k+2)+1)]
    return s * min(cands, key=lambda c: abs(c-ax))

import random
rng = random.Random(0)
N = 20000
xs = [rng.gauss(0,1) for _ in range(N)]
def relerr(base):
    num = den = 0.0
    for x in xs:
        q = best_pow(x, base)
        num += (q-x)**2; den += x*x
    return (num/den)**0.5
e_phi = relerr(PHI_F)
e_two = relerr(2.0)
print(f"  20,000 N(0,1) weights, nearest representable value")
print(f"    weights in +/- phi^k   relative RMS error  {e_phi:.4f}")
print(f"    weights in +/- 2^k     relative RMS error  {e_two:.4f}   [CONTROL: shift-add nets]")
print(f"    ratio (phi vs 2)                           {e_phi/e_two:.3f}")
print()
if e_phi < e_two:
    print(f"  ⇒ phi^k is a FINER grid than 2^k: log(2)/log(phi) = {math.log(2)/math.log(PHI_F):.3f},")
    print(f"    so phi^k has ~{math.log(2)/math.log(PHI_F):.2f}x as many levels per octave.")
    print(f"    A golden-quantized layer is strictly more accurate than a shift-add layer")
    print(f"    AT THE SAME ZERO-MULTIPLIER COST. That is a real, checkable advantage.")
else:
    print("  ⇒ phi^k is NOT finer. Claim retracted.")
    fails.append("phi grid not finer than power-of-two")

print(); print("="*78)
print("⛔ WHAT THIS DOES *NOT* SHOW"); print("="*78)
print("""  - Nothing here is RTL or silicon. It is the exact algebra the RTL implements.
  - A phi^k weight costs |k| adds. Large |k| is EXPENSIVE: the cost is unary in the
    exponent, not constant. A real layer must bound |k| and that bound is unmeasured.
  - Accumulation across a dot product still needs golden_add per term. Free of DSP,
    not free of logic.
  - golden_mul.sv (4 integer multiplies) is still what the repo ships. The multiply-free
    path above is NOT the implemented multiplier. DERIVED, NOT ACHIEVED -- same gap my
    own notes already named.""")
if fails:
    print(); print(f"FAILURES ({len(fails)}):"); [print("  "+f) for f in fails]; sys.exit(1)
print(); print("ALL CHECKS PASS.")
