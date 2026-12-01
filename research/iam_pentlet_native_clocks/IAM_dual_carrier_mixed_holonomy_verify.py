#!/usr/bin/env python3
"""Exact mixed-frame holonomy vs commuting transport.
Requires IAM_dual_carrier_grade_one_verify.py.
Coordinates are relative to a chosen H24 seed; no temporal arrow is assumed.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_dual_carrier_grade_one_verify import *
from collections import Counter
from itertools import product
def mult(x,y):
 # Coordinates times four; rawmul returns coordinates times eight.
 p=rawmul(x,y)
 assert all(a%2==0 for a in p)
 return tuple(a//2 for a in p)
def negq(x):return tuple(-a for a in x)
def bar(x):return x[:2]+negq(x[2:])
def dq(x,y):return pmsum(pm(x[i:i+2],y[i:i+2]) for i in range(0,8,2))
def unit(x):return dq(x,x)==(16,0)
L=L4;R=R4;S0=S4
A={exact4(x) for x in N-RP};B={exact4(x) for x in RP-N};K={exact4(x) for x in N&RP}
LR={mult(x,y) for x,y in product(L,R)}
RL={mult(y,x) for x,y in product(L,R)}
assert LR==S0 and RL=={bar(x) for x in S0}
assert LR&RL==L|R
print('LR, RL cardinalities, intersection:',len(LR),len(RL),len(LR&RL))
# Same-side bare group commutator (not commuting double-sided operator).
def fourprop(x,y):
 p8=rawmul(x,y);q8=rawmul(y,x)
 c32=rawmul(p8,bar(q8))
 return p8,q8,c32
S32={tuple(8*a for a in q) for q in S0}
dots=Counter();ends=Counter();rev=Counter()
for x,y in product(A,B):
 p8,q8,c32=fourprop(x,y)
 assert p8 in S8 and q8 not in S8 and c32 not in S32
 # Cross direction cannot be in the original section, even up to scale.
 w=(0,0)+p8[2:];assert dq(w,w)!=(0,0)
 assert all(pm(dq(w,z),dq(w,z))!=pm(dq(w,w),dq(z,z)) for z in A|B|K)
 dots[dq(x,y)]+=1
 ends[p8]+=1;rev[q8]+=1
print('576 mixed exclusive products: forward LR all in carrier, bare reversed RL and same-side commutators all outside.')
assert Counter(ends.values())=={2:216,6:24}
print('Mixed endpoint multiplicity:',sorted(Counter(ends.values()).items()),'unique:',len(ends))
print('Mixed dot limbs (divide by 16):',sorted(dots.items()))
# Global double-sided operators commute for every pair: certify on complete carrier.
# Product matrices on 8D residual give the same result, including the grade-one volume.
# The right quaternion V is represented in the seed-relative left frame by Rset.
for a,b in product(U,V):
 assert eq(prod(a,b),prod(b,a))
 assert eq(prod(prod(J0,a),prod(J0,b)),neg(prod(a,b)))
 assert eq(prod(prod(J0,b),prod(J0,a)),neg(prod(a,b)))
print('14400 mixed spin pairs commute; their two grade-one parity flips compose to -UV in either order.')
# Coset grid: all intersections are 24-element cells.
Lc={frozenset(mult(a,b) for b in R) for a in L}
Rc={frozenset(mult(a,b) for a in L) for b in R}
assert len(Lc)==len(Rc)==5
assert all(len(c)==120 for c in Lc|Rc)
assert all(len(a&b)==24 for a,b in product(Lc,Rc))
print('5 x 5 left/right orbit grid: each of 25 intersections contains 24 vertices.')
hits={tuple(a//2 for a in q):n for q,n in ends.items()}
assert len(hits)==240 and not (hits.keys()&RL)
print('Mixed endpoint counts per 24-vertex cell:',Counter(sum(q in hits for q in a&b) for a,b in product(Lc,Rc)))
print('Cell endpoint multiplicity profiles:',Counter(tuple(sorted(Counter(hits[q] for q in a&b if q in hits).items())) for a,b in product(Lc,Rc)))
print('Inverse-overlap counts per cell:',Counter(len(a&b&RL) for a,b in product(Lc,Rc)))
for partition,other in ((Lc,Rc),(Rc,Lc)):
 profile=Counter(tuple(sorted(sum(q in hits for q in a&b) for b in other)) for a in partition)
 print('Orbit row/column profiles:',profile)
 assert profile=={(0,0,0,0,0):1,(0,6,18,18,18):4}
print('The four six-endpoint cells form a matching across exclusive rows and columns.')
# Signed balanced pair: reversing both pure unit moves gives same endpoint,
# reversing just one gives the antipode. This tests signs, not a frustration law.
for a,b in product(A|K,B|K):
 p=mult(a,b)
 assert mult(negq(a),negq(b))==p
 assert mult(a,negq(b))==mult(negq(a),b)==negq(p)
print('900 mixed pure pairs: two sign inversions cancel; single inversion gives antipode.')
# Common direction does not make left/right transport identical away from seed.
print('Common axis left/right coincidence counts:',Counter(sum(mult(k,q)==mult(q,k) for q in S0) for k in K))
print('PASS: dual-carrier mixed-frame incidence and commuting transport.')
