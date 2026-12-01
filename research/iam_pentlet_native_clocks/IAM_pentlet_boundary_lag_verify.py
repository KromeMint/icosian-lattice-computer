#!/usr/bin/env python3
"""Boundary completion using directed one-slice lag, exact golden arithmetic.
Requires IAM_H5_lag_parallel_network_verify.py and its dependencies.
The linear extrapolation 2*current-previous is a tested candidate law,
not uniquely derived physics. The preceding witness must be available and
expressible in the current frame; no autonomous initialization is claimed.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_H5_lag_parallel_network_verify import *
from math import lcm

def lagrank(U,W,Z,oldW,oldZ):
 # Inputs are actual observed normalized event vectors, with the old frame
 # transported to the current frame. No phase number or boundary condition.
 L=sub(times(v[W],2),v[oldW]);K=sub(times(v[Z],2),v[oldZ])
 V={u:add(rawdot(L,v[u]),rawdot(K,v[u])) for u in U}
 assert len(set(V.values()))==3
 return ranked(V)

stats=Counter();difference=Counter()
Cinv=[C.index(p) for p in range(120)]
for p in range(120):
 P1,Z1=network[p,1];P2,Z2=network[p,2]
 for stride0 in (1,3):
  for n in range(5):
   prior=(n-stride0)%5
   # The *test harness* enumerates actual phases; lagrank never sees them.
   W=power(rom['g5'],p,n)
   oldW=C[power(rom['g5'],Cinv[p],prior)]
   assert oldW==power(rom['g5'],p,prior)
   Q={};X={}
   for g in FACES:
    q=mul(p,g);U={mul(p,h) for h in FACES[g]}
    Z=power(rom['g5'],q,n)
    oldZ=C[power(rom['g5'],Cinv[q],prior)]
    assert oldZ==power(rom['g5'],q,prior)
    N=lagrank(U,W,Z,oldW,oldZ)
    expected=ranked(scores(U,power(rom['g5'],p,n or 1),power(rom['g5'],q,n or 1)))
    assert N==expected
    assert lagrank(U,Z,W,oldZ,oldW)==N
    assert lagrank({C[u] for u in U},C[W],C[Z],C[oldW],C[oldZ])==[C[u] for u in N]
    # Check that simple first difference alone is insufficient for shadow.
    B=scores(U,W,Z);A=scores(U,oldW,oldZ)
    V={u:sub(B[u],A[u]) for u in U}
    difference[stride0,n,ranked(V)==N]+=1
    a=mul(inv[p],N[-1]);M=D[g,a]
    G=next(G for G in FACES if G!=g and FACES[G]<=M)
    Q[g]=G;X[g]=a
    stats[stride0,n]+=1
   assert (Q,X)==((P1,Z1) if n in (0,1,3) else (P2,Z2))
assert stats=={(stride0,n):2400 for stride0 in (1,3) for n in range(5)}
assert difference=={(s,n,not(s==3 and n==1)):2400 for s in (1,3) for n in range(5)}
print('24000 exact lag comparisons: unique rank at all 5 phases, both stride orders, 120 sources x 20 faces')
print('endpoint-reversal and H30 covariance pass for every lag comparison')
print('difference-only fails 2400 shadow phase-1 cases; coefficient 2 passes all')
print('completed phase selector: phases 0,1,3 choose pole A; 2,4 choose pole B')
for p in range(120):
 P1,Z1=network[p,1];P2,Z2=network[p,2]
 AP=matrix(P1,Z1,Z1);AM=matrix(P2,Z2,Z1)
 # Actual phase order 1,2,3,4,0 or 3,1,4,2,0.
 N=AP@AM@AP@AM@AP%3
 S0=AP@AM@AM@AP@AP%3
 exactorder(N,520);exactorder(S0,120)
 assert not np.array_equal(N,S0)
 # Signed H30 chart returns every 6 five-tick blocks. Joint return
 # length is conditional on the carried state being updated in that chart.
 assert lcm(520,6)==1560 and lcm(120,6)==120
print('lag-completed native exact affine order 520 five-phase blocks; shadow order 120 blocks')
print('joint signed H30 chart / affine map conditional order 1560 or 120 blocks (7800 or 600 ticks)')
print('all 120 sources pass both exact operator orders; no fifth-phase hold')
print('PASS: directed lag completion conditional on available preceding event and parallel interaction law.')
