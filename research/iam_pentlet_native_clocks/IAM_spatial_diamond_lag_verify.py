#!/usr/bin/env python3
"""Recover a directed H5 predecessor from simultaneous neighboring diamonds.
Requires IAM_pentlet_boundary_lag_verify.py and dependencies.
Assumes two observed signed diamond slices and an oriented neighboring
source on their common decagon; no stored antecedent, current H5 witness,
or elapsed phase is needed.
An arbitrary unlabelled, unoriented neighborhood is NOT sufficient.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_pentlet_boundary_lag_verify import *

def project(x):return frozenset((x,anti[x]))
def h5lift(source,u):
 # Unique order-dividing-five signed lift of the relative projective event.
 a=mul(inv[source],u)
 if qpow(a,5)!=e:a=anti[a]
 assert qpow(a,5)==e
 return mul(source,a)
def slice_at(p,stride,k):
 return {mul(p,qpow(h,stride*k)) for h in hs}
def recover(source,neighbor,W,neighbor_slice):
 # The directed neighboring source is one native or shadow decagon step.
 # Select matching simultaneous event by projective geometric displacement.
 d=mul(inv[source],neighbor)
 assert d in nat[e] or d in sha[e]
 pred_candidates={u for u in neighbor_slice if project(u)==project(mul(W,d))}
 assert len(pred_candidates)==1
 Y,=pred_candidates
 V=h5lift(neighbor,Y)
 assert mul(inv[W],V)==d
 # Neighbor is one decagon step ahead; the H5 lift of that step is -d.
 # Reflect the forward H5 event (-V) through current W on the group circle.
 old=anti[mul(mul(W,inv[V]),W)]
 return old,Y

def recover_pair(source,neighbor,here,there):
 # The first directed edge uniquely selects an antipodal 5-hop lane.
 # Intersect it with each actual current slice; no phase labels or current
 # H5 witness are given. Signed slices are essential for this discrimination.
 d=mul(inv[source],neighbor)
 path={mul(source,qpow(d,j)) for j in range(6)}
 path2={mul(neighbor,qpow(d,j)) for j in range(6)}
 X,=here & path
 Y,=there & path2
 W=h5lift(source,X)
 old,Y2=recover(source,neighbor,W,there)
 assert Y2==Y
 return W,old

checks=Counter();ambiguity=Counter()
for p in range(120):
 for h in hs:
  G=mul(mul(p,anti[h]),inv[p]) # oriented left H5 generator
  assert qpow(G,5)==e
  for step in (1,3):
   d=qpow(h,step);Q=mul(p,d)
   for k in range(6):
    X=mul(p,qpow(d,k));W=h5lift(p,X)
    assert W==mul(qpow(G,(step*k)%5),p)
    cur=slice_at(p,step,k);other=slice_at(Q,step,k)
    assert X in cur and len(other)==(1 if k in (0,5) else 12)
    assert len(set(map(project,other)))==len(other)
    old,Y=recover(p,Q,W,other)
    expected=mul(qpow(G,(step*(k-1))%5),p)
    assert old==expected and Y==mul(X,d)
    assert recover_pair(p,Q,cur,other)==(W,old)
    # Control experiment: using the opposite neighbor reverses the
    # recovered direction; no directionless observation can select it.
    Qr=mul(p,inv[d])
    oldr,_=recover(p,Qr,W,slice_at(Qr,step,k))
    assert oldr!=old and oldr==mul(qpow(G,(step*(k+1))%5),p)
    # The same current slice at k and 5-k has identical projective support.
    assert set(map(project,cur))==set(map(project,slice_at(p,step,5-k)))
    # Actual H30 clock carries the complete incidence by its isometry.
    old2,Y2=recover(C[p],C[Q],C[W],{C[z] for z in other})
    assert old2==C[old] and Y2==C[Y]
    assert recover_pair(C[p],C[Q],{C[z] for z in cur},{C[z] for z in other})==(C[W],C[old])
    checks[step,k]+=1
    if k in (0,5):
     assert W==p
     ambiguity[step,k]+=1
assert checks=={(s,k):1440 for s in (1,3) for k in range(6)}
print('17280 simultaneous-neighbor predecessor checks (120 sources x 12 directions x 2 strides x 6 slices)')
print('all 17280 pairs also recover current H5 witness from two unlabelled signed slices and a directed source edge')
print('5760 start/arrival checks; current witness equals source but directed spatial neighbor recovers predecessor')
print('opposite directed neighbor recovers successor instead; sign/direction cannot be discarded')
print('projective slice k and 5-k supports coincide; phase cannot be read from unlabelled support alone')
print('all checks covariant under actual H30 frame transport')

# Apply recovery to both endpoints of every H6 face and reconstruct the
# lagged selector. Use the existing canonical left H5 witness across both
# sources, not arbitrary axis labels.
lagchecks=0
for p in range(120):
 for g,Fg in FACES.items():
  q=mul(p,g);U={mul(p,h) for h in Fg}
  for step in (1,3):
   H={z:conj(inv[z],anti[g5]) for z in (p,q)}
   D0={z:qpow(H[z],step) for z in (p,q)}
   for k in range(1,6):
    W={};old={}
    for z in (p,q):
     zz=mul(z,D0[z])
     W[z],old[z]=recover_pair(z,zz,slice_at(z,step,k),slice_at(zz,step,k))
     assert W[z]==power(rom['g5'],z,(step*k)%5)
     assert old[z]==power(rom['g5'],z,(step*(k-1))%5)
    N=lagrank(U,W[p],W[q],old[p],old[q])
    phase=step*k%5
    expected=ranked(scores(U,power(rom['g5'],p,phase or 1),power(rom['g5'],q,phase or 1)))
    assert N==expected
    lagchecks+=1
assert lagchecks==24000
print('24000 bilateral lag selections reconstructed from simultaneous spatial neighbors; all reproduce completed phase word')
print('PASS: no stored previous witness given simultaneous signed slices and an oriented one-step neighbor.')
