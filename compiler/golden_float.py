#!/usr/bin/env python3
"""GOLDEN FLOAT — real-number ("floating point") calculation on the golden ring, exact.
A number is  x = m * phi^s  with golden mantissa m = a+b*phi (a,b rational, in Z[phi]) and shell exponent s.
Ops compose the EXISTING golden ALU (add/mul/recip) with shell hops (x phi = the g6 scale-link):
    mul: m1*m2, s1+s2      add: align shells then golden-add      div: m1*recip(m2), s1-s2
Verified EXACT vs the reduced Z[phi] oracle, and shown doing what IEEE-754 cannot (phi, 1/phi, sqrt5, 0.1+0.2).
'FP is a build away' -> here is the build."""
import sys, time, random
from pathlib import Path
from fractions import Fraction as Fr
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "machine"))
import PRIME_interpreter as PI
G = PI.Golden
PHI = G(0,1)          # phi
IPHI = G(-1,1)        # 1/phi = phi - 1

def phi_pow(k):       # phi^k in Z[phi], exact, via shell hops (x phi or x 1/phi)
    r = G(1)
    step = PHI if k >= 0 else IPHI
    for _ in range(abs(k)): r = r*step
    return r

class GF:             # golden float: m * phi^s
    __slots__=("m","s")
    def __init__(s_, m, e=0): s_.m = m if isinstance(m,G) else G(Fr(m)); s_.s = e
    def reduce(s_):   return s_.m * phi_pow(s_.s)                 # -> single Golden (the exact real value)
    def val(s_):      return s_.reduce().val()                    # float, for display only
    def mul(a,b):     return GF(a.m*b.m, a.s+b.s)
    def div(a,b):     return GF(a.m*b.m.recip(), a.s-b.s)
    def add(a,b):
        smin=min(a.s,b.s)
        ma=a.m*phi_pow(a.s-smin); mb=b.m*phi_pow(b.s-smin)        # align shells (g6 hops)
        return GF(ma+mb, smin)
    def sub(a,b):     return a.add(GF(-b.m, b.s))
    def normalize(s_):
        # pull phi factors so the mantissa sits in a canonical band |.|<phi^2 (the 'floating' step); stays exact
        if s_.m.is_zero(): return GF(G(0),0)
        m,e=s_.m,s_.s; PHI2=PHI*PHI
        while abs(m.val())>=PHI2.val(): m=m*IPHI; e+=1
        while abs(m.val())<1.0:         m=m*PHI;  e-=1
        return GF(m,e)

print("="*74); print("GOLDEN FLOAT  (real-number calc on the golden ring, exact)"); print("="*74)

# 1. exactness at scale: GF op == the same op on the reduced Z[phi] values (oracle)
random.seed(11)
def rgf(): return GF(G(Fr(random.randint(-40,40),random.randint(1,9)), Fr(random.randint(-9,9),random.randint(1,7))), random.randint(-6,6))
N=30000; err=0; t=time.time()
for _ in range(N):
    x,y=rgf(),rgf()
    if x.mul(y).reduce() != x.reduce()*y.reduce(): err+=1
    if x.add(y).reduce() != x.reduce()+y.reduce(): err+=1
    if not y.reduce().is_zero() and x.div(y).reduce() != x.reduce()*y.reduce().recip(): err+=1
    if x.normalize().reduce() != x.reduce(): err+=1                # normalize preserves value exactly
dt=time.time()-t
print(f"\n[1] {N*4} golden-float ops (mul/add/div/normalize)  errors={err}  ({'EXACT vs Z[phi] oracle' if err==0 else 'FAIL'})   {N*4/dt:.0f} ops/s (model)")

# 2. what IEEE-754 float CANNOT do — represented and computed EXACTLY here
print("\n[2] exact where binary FP rounds:")
half=GF(G(Fr(1,10))); fifth=GF(G(Fr(1,5)))
print(f"    0.1 + 0.2  golden-float = {half.add(GF(G(Fr(2,10)))).reduce()}  (exact 3/10)   |  IEEE float = {0.1+0.2!r}")
phi=GF(PHI); one=GF(G(1))
print(f"    (1/phi) + 1 = {GF(IPHI).add(one).reduce()}   == phi ? {GF(IPHI).add(one).reduce()==PHI}   (exact identity, no rounding)")
r5=GF(G(-1,2))  # sqrt5 = 2*phi - 1
print(f"    sqrt5 = 2phi-1 = {r5.reduce()} (val {r5.val():.6f});  sqrt5*sqrt5 = {r5.mul(r5).reduce()}  (exact 5)")
span=GF(G(1),50).mul(GF(G(1),-50))   # phi^50 * phi^-50
print(f"    phi^50 * phi^-50 = {span.reduce()}  (exact 1, spans 100 shells no error)")

# 3. tick cost per op (structural)
print("\n[3] structural cost per golden-float op:")
print("    mul = 1 golden-mul + 1 exponent-add           ~1-2 ticks")
print("    add = |dS| shell-hops (g6) + 1 golden-add      ~1+|dS| ticks")
print("    div = 1 golden-mul + 1 recip(conjugate/norm)  ~2-3 ticks")
print("    normalize = k shell-hops (k = magnitude in shells)")
print("    all EXACT (no rounding), base-phi, 0 float, 0 DSP in principle (mul via phi-fold)")

print("\n"+"="*74)
print(f"GOLDEN-FLOAT {'PASS — exact real arithmetic on the ring; FP is built, not pending' if err==0 else 'FAIL'}")
print("="*74)
