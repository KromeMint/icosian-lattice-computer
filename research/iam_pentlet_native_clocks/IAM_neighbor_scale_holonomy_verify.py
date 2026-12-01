#!/usr/bin/env python3
"""Neighboring golden-scale diamond lag and nested clock commutators.
Requires IAM_spatial_diamond_lag_verify.py (and dependencies).
Scale and signed/projective geometry are exact. Synchronized inner slices
are assumed; no physical dynamics, frustration magnitude/application law
or equivalence of commutator tower with a physical acceleration is asserted.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_spatial_diamond_lag_verify import *

def projorder(x):return next(k for k in range(1,11) if qpow(x,k) in (e,anti[e]))
def signedorder(x):return next(k for k in range(1,11) if qpow(x,k)==e)
def inner_at(p,d,k):
 return {scale(v[x]) for x in slice_at(p,d,k)}
def normalize_inner(S):return {lookup[phi(x)] for x in S}

spatial=Counter()
for p in range(120):
 for h in hs:
  a,b,c,f=[mul(p,qpow(h,k)) for k in range(1,5)]
  assert c in sha[p] and f in sha[a]
  X1=lerp(v[p],v[c],2,-1);X2=lerp(v[p],v[c],-1,1)
  Y1=lerp(v[a],v[f],2,-1);Y2=lerp(v[a],v[f],-1,1)
  assert X1==scale(v[a]) and X2==Y1==scale(v[b]) and Y2==scale(v[c])
  assert b in nat[a] and c in nat[b]
  for s0,Q,point in [(1,a,X1),(3,c,Y2)]:
   d=qpow(h,s0)
   assert lookup[phi(point)]==Q and Q==mul(p,d)
   for k in range(6):
    W,old=recover_pair(p,Q,slice_at(p,s0,k),normalize_inner(inner_at(Q,s0,k)))
    assert W==h5lift(p,mul(p,qpow(d,k)))
    assert old==h5lift(p,mul(p,qpow(d,(k-1)%10)))
    spatial[s0,k]+=1
assert spatial=={(s0,k):1440 for s0 in (1,3) for k in range(6)}
print('two consecutive outer shadow chords give inner edges s*p*h -> s*p*h^2 -> s*p*h^3')
print('17280 cross-scale signed slice-pair lag recoveries pass at all six slices')
# The two endpoints of each H6 bridge use their own local right H5 axis;
# both neighboring normalized sources must be on the reconstructed shell.
count=0
for p in range(120):
 for g,T0 in FACES.items():
  q=mul(p,g);U={mul(p,h) for h in T0}
  for stride0 in (1,3):
   for k in range(1,6):
    W={};old={}
    for z in (p,q):
     h=conj(inv[z],anti[g5]);Q=mul(z,qpow(h,stride0))
     W[z],old[z]=recover_pair(z,Q,slice_at(z,stride0,k),normalize_inner(inner_at(Q,stride0,k)))
    assert lagrank(U,W[p],W[q],old[p],old[q])==ranked(scores(U,power(rom['g5'],p,(stride0*k)%5 or 1),power(rom['g5'],q,(stride0*k)%5 or 1)))
    count+=1
assert count==24000
print('24000 bilateral lag selections use reconstructed scale-neighbor diamonds, no previous sample')

# Clock C_b(q)=g5*q*b and scale T_a(q)=phi^-1*q*a.
# Signed commutator C T C^-1 T^-1 is q -> q*a^-1*b^-1*a*b.
# Repeating commutation with C gives an ordered diagnostic tower without
# assuming any temporal/frustration law.
def K(a,b):return mul(inv[a],conj(inv[b],a))
for p in range(120):
 for h in hs:
  for s0 in (1,2,3):
   a=qpow(h,s0);b=g6
   # Start at shell 1, T^-1 grows, C^-1 rotates, T contracts, C rotates.
   z=mul(p,inv[a]);z=mul(mul(inv[g5],z),inv[b]);z=mul(z,a);z=mul(mul(g5,z),b)
   assert z==mul(p,K(a,b))
   assert scale(phi(v[z]))==v[z]
print('4320 exact signed clock/scale commutator compositions; radial factor cancels')
first=Counter();second=Counter();tower=Counter();term=Counter()
for b in allg6:
 Qs=set()
 for s0 in (1,2,3):
  Ts=Counter()
  for h in hs:
   a=qpow(h,s0);k=K(a,b);j=K(k,b)
   first[s0,projorder(k)]+=1
   second[s0,projorder(k),projorder(j)]+=1
   assert K(inv[a],b)==conj(a,inv[k])
   # Iterated exact commutation; not a claim of physical time evolution.
   x=a;walk=[]
   while x not in walk:
    walk.append(x);x=K(x,b)
   t=walk.index(x);cycle=frozenset(walk[t:])
   seq=tuple(projorder(z) for z in walk[:t])
   assert seq in ((5,5,3),(5,3)) and len(cycle)==3
   assert all(signedorder(z)==4 for z in cycle)
   Q=cycle|{anti[z] for z in cycle}|{e,anti[e]}
   assert len(Q)==8 and all(mul(x,y) in Q for x in Q for y in Q)
   assert {conj(b,x) for x in Q}==Q
   H=frozenset(mul(x,qpow(b,r)) for x in Q for r in range(6))
   assert len(H)==24 and all(mul(x,y) in H for x in H for y in H)
   Qs.add((Q,H));Ts[Q]+=1
   tower[s0,seq]+=1
  assert sorted(Ts.values())==[3,9]
  term[s0,tuple(sorted(Ts.values()))]+=1
 assert len(Qs)==2
 (_,A),(_,B)=tuple(Qs)
 assert A&B=={qpow(b,r) for r in range(6)}
assert first=={(s0,3):120 for s0 in (1,2,3)}|{(s0,5):120 for s0 in (1,2,3)}
assert second=={(s0,3,2):120 for s0 in (1,2,3)}|{(s0,5,3):120 for s0 in (1,2,3)}
print('all 720 scale direction/H6 arm combinations:',first)
print('second nested commutator projective order:',second)
print('commutator tower transients and terminal order-four triples:',tower,term)
print('each H6 axis normalizes two terminal Q8 carriers; each extends to H24; intersection is its H6')
print('reversing scale direction conjugates the inverse first commutator; projective order preserved')
print('PASS: cross-scale lag reconstruction and geometric commutator hierarchy, independent of epsilon.')
