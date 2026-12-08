#!/usr/bin/env python3
"""Exact parameter equivalences before performing any closure search."""
from collections import Counter
from random import Random
from verify_h30_projective_closure import Mont,fields
from iam_prime_field_curve_probe_2026_12_08 import GF
from sympy import primerange

def parts(f,s):return (s,0) if f.root is not None else (s%f.p,s//f.p)
def t(f,s):return f.div(f.s(f.m(s,s),5%f.p),f.k(s,4))
def model(f,s):return Mont(f,*parts(f,s))
def check(f,s):
 E=model(f,s);u=t(f,s)
 for v,sign in ((f.n(s),-1),(f.div(f.n(5%f.p),s),1),(f.div(5%f.p,s),-1)):
  assert t(f,v)==f.k(u,sign);R=model(f,v)
  assert R.A==f.k(E.A,sign) and R.B==f.k(E.B,sign) and R.P[0]==f.k(E.P[0],sign)
  for n in (1,2,3,7,30):
   A,B=E.mul(n,E.P),R.mul(n,R.P)
   assert A is None and B is None or A is not None and B is not None and B==(f.k(A[0],sign),A[1])
 return 3
stats=Counter()
for p in primerange(7,100):
 for f in [GF(p,0)]+([GF(p)] if p<32 and pow(5,(p-1)//2,p)==p-1 else []):
  seen=set();valid=0
  for s in range(1,f.q):
   try:E=model(f,s)
   except (AssertionError,ValueError):continue
   valid+=1;stats['signed_inversion_pairs']+=check(f,s);u=t(f,s);ks=[u,f.n(u)]
   if f.root is None:
    v=f.conj(s);R=model(f,v);assert R.A==f.conj(E.A) and R.B==f.conj(E.B) and R.P[0]==f.conj(E.P[0]);ks.extend((f.conj(u),f.n(f.conj(u))))
    for n in (3,7,30):
     A,B=E.mul(n,E.P),R.mul(n,R.P);assert A is None and B is None or A is not None and B is not None and B==tuple(f.conj(x) for x in A)
    stats['inert_conjugate_pairs']+=1
   seen.add(min(ks))
  stats['valid_seed_parameters']+=valid;stats['canonical_classes']+=len(seen)
# Split embeddings exchange under conjugation, not independent golden lanes.
rng=Random(12812026)
for p in (101,109,191,1009,1000039):
 fs=fields(p,True)
 if len(fs)!=2:continue
 for _ in range(50):
  a,b=rng.randrange(p),rng.randrange(p)
  try:E=Mont(fs[0],(a+b)%p,-b%p);R=Mont(fs[1],a,b)
  except (AssertionError,ValueError):continue
  assert E.A==R.A and E.B==R.B and E.P==R.P
  stats['split_conjugate_pairs']+=1
print('PASS exact parameter orbit checks',dict(stats))
