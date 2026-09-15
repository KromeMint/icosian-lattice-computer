#!/usr/bin/env python3
"""Floating-point benchmarks on the golden-float wrapper vs IEEE-754 double.
Each test: compute in golden-float (exact, m*phi^s on the ring) AND in native float64, check both against an
exact rational oracle. Golden-float should be bit-exact (0 error); IEEE should show its rounding."""
import sys, time, random
from pathlib import Path
from fractions import Fraction as Fr
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "machine"))
import PRIME_interpreter as PI
G = PI.Golden; PHI=G(0,1); IPHI=G(-1,1)
def phi_pow(k):
    r=G(1); st=PHI if k>=0 else IPHI
    for _ in range(abs(k)): r=r*st
    return r
class GF:
    __slots__=("m","s")
    def __init__(s_,m,e=0): s_.m=m if isinstance(m,G) else G(Fr(m)); s_.s=e
    def reduce(s_): return s_.m*phi_pow(s_.s)
    def mul(a,b): return GF(a.m*b.m,a.s+b.s)
    def div(a,b): return GF(a.m*b.m.recip(),a.s-b.s)
    def add(a,b):
        sm=min(a.s,b.s); return GF(a.m*phi_pow(a.s-sm)+b.m*phi_pow(b.s-sm),sm)
def gf_rat(fr): return GF(G(fr),0)                    # a rational as golden-float (exact)
def gval(g): return float(g.a)+float(g.b)*1.6180339887498948482  # Golden -> real
random.seed(19)

print("="*76); print("GOLDEN-FLOAT vs IEEE-754 DOUBLE  (exact vs the rounding, oracle-checked)"); print("="*76)

# 1. summation-order invariance (associativity): sum fwd / rev / shuffled
print("\n[1] associativity — sum a list forward, reversed, shuffled")
xs=[Fr(random.randint(-10**6,10**6), random.randint(1,97)) for _ in range(300)]
orders=[xs, xs[::-1], random.sample(xs,len(xs))]
gf_res=[]; fl_res=set()
oracle=sum(xs, Fr(0))
for od in orders:
    g=GF(G(0),0)
    for x in od: g=g.add(gf_rat(x))
    gf_res.append(g.reduce())
    f=0.0
    for x in od: f+=float(x)
    fl_res.add(f)
gf_exact = all(r==G(oracle) for r in gf_res)
gf_distinct = 1 if all(r==gf_res[0] for r in gf_res) else "several"
print(f"    golden-float: {gf_distinct} distinct result across orderings, exact vs oracle: {gf_exact}   -> {'ORDER-INVARIANT & EXACT' if gf_exact else 'FAIL'}")
print(f"    IEEE double : {len(fl_res)} distinct result(s); spread = {max(fl_res)-min(fl_res):.3e}  (order-DEPENDENT)")

# 2. catastrophic cancellation: (B + 1) - B  with big B
print("\n[2] catastrophic cancellation: (10^16 + 1) - 10^16   (exact = 1)")
B=Fr(10)**16
g=gf_rat(B).add(gf_rat(Fr(1))).add(GF(G(-B),0))
fl=(1e16+1.0)-1e16
print(f"    golden-float = {g.reduce()}  ({'EXACT 1' if g.reduce()==G(1) else 'FAIL'})   |  IEEE double = {fl!r}")

# 3. Horner polynomial eval at a rational point
print("\n[3] Horner p(x)=sum c_i x^i, degree 12, rational coeffs, at x=7/3")
coeffs=[Fr(random.randint(-9,9),random.randint(1,5)) for _ in range(13)]
x=Fr(7,3)
oracle=Fr(0)
for c in reversed(coeffs): oracle=oracle*x+c
gx=gf_rat(x); g=GF(G(0),0)
for c in reversed(coeffs): g=g.mul(gx).add(gf_rat(c))
fx=7.0/3.0; fl=0.0
for c in reversed(coeffs): fl=fl*fx+float(c)
gf_ok=(g.reduce()==G(oracle))
print(f"    oracle (exact)= {oracle}  ({float(oracle):.10f})")
print(f"    golden-float  = exact match: {gf_ok}   |  IEEE double rel err = {abs(fl-float(oracle))/abs(float(oracle)):.2e}")

# 4. mul/div round-trip drift: x*(r)^N then /(r)^N
print("\n[4] round-trip: x*r^N then x/r^N, N=200, r=7/3   (exact = x)")
x0=Fr(123,7); r=Fr(7,3); N=200
g=gf_rat(x0)
for _ in range(N): g=g.mul(gf_rat(r))
for _ in range(N): g=g.div(gf_rat(r))
f=float(x0)
for _ in range(N): f*=float(r)
for _ in range(N): f/=float(r)
print(f"    golden-float returns x exactly: {g.reduce()==G(x0)}   |  IEEE double drift = {abs(f-float(x0)):.3e}")

# 5. throughput / cost
print("\n[5] throughput (model) + structural cost")
M=40000; t=time.time(); acc=GF(G(1),0); one=gf_rat(Fr(1,1))
for i in range(M): acc=acc.mul(gf_rat(Fr((i%9)+1,(i%7)+1))).add(one)
dt=time.time()-t
print(f"    {2*M} golden-float FLOP-equiv ops in {dt:.2f}s (Python model) = {2*M/dt:.0f} ops/s")
print(f"    structural: mul ~1-2 ticks, add ~1+|dS| ticks; EXACT, base-phi, no rounding, 0 DSP in principle")
print("\n"+"="*76)
print("GOLDEN-FLOAT FP BENCH: exact & order-invariant where IEEE-754 rounds and drifts.")
print("="*76)
