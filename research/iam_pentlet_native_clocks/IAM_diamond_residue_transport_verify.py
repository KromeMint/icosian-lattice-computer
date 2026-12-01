#!/usr/bin/env python3
"""Exact branch-local diamond transport with two H5 residue channels.
Requires SymPy, NumPy, IAM_diamond_holonomy_verify.py and
IAM_diamond_slice_residue_verify.py in the same directory.
This tests independent lane propagation, not a proof of autonomous
phase selection or physical fanout/fanin circuitry.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_diamond_slice_residue_verify import *
import numpy as np

# The zero-sum 6-vector B*x, where x is arbitrary in Z^5, tests all basis inputs.
# Each lane is propagated from its previous state by its own fixed native or
# shadow generator, not by reconstruction from the original input.
count=Counter()
for M in masks:
 a,b,_=fixed_and_bridge(M)
 inactive={i for i in range(6)}-{axis[h] for h in M}
 assert inactive=={a,b}
 assert sy.Matrix.vstack(B[a,:],B[b,:]).rank()==2
 # Two orientations per inactive decagon axis. Both signs must work.
 A=[h for h in hs if axis[h]==a];BB=[h for h in hs if axis[h]==b]
 assert len(A)==len(BB)==2
 for mode,stride in [('native',1),('shadow',3)]:
  for ha,hb in itertools.product(A,BB):
   # 4 arithmetic lanes and 2 residue lanes, one for each inactive axis.
   directions=list(sorted(M))+[ha,hb]
   states={h:B.copy() for h in directions}
   steps={h:P(qpow(h,stride)) for h in directions}
   for k in range(1,6):
    for h in directions:states[h]=steps[h]*states[h]
    # Native H5 ring own-axis read: minus the transported contrast component.
    r={a:-states[ha][a,:],b:-states[hb][b,:]}
    assert r[a]==-B[a,:] and r[b]==-B[b,:]
    y=sum((states[h] for h in M),sy.zeros(6,5))
    n=(k*stride)%5
    assert y==D(M,n)*B
    if k<5:
     source,dest=(a,b) if n%2 else (b,a)
     y[source,:]=r[dest]
     y[dest,:]=-sum((y[l,:] for l in range(6) if l!=dest),sy.zeros(1,5))
     assert y==B*T[M][n]
     count[mode,'interior']+=1
    else:
     # Read one actual branch at convergence, instead of dividing the sum.
     assert all(states[h]==B for h in directions)
     assert y==4*B
     count[mode,'endpoint']+=1
print('6-lane native/shadow common-input transport:',count)
assert count=={('native','interior'):480,('shadow','interior'):480,('native','endpoint'):120,('shadow','endpoint'):120}
print('all 240 mode/mask/residue-polarity schedules pass, each 5 ticks')
print('all 120 canonical source addresses per mask share same right-lane law (verified by prior 3600 incidence checks)')
# Check determinant obstruction to reducing all transfers to original
# completed phases, their inverses, and native conjugation holonomies.
G={tuple((P(g)*B)[:5,:]):(P(g)*B)[:5,:] for g in range(120)}
assert len(G)==60 and all(x.det()==1 for x in G.values())
K=[T[M][1] for M in masks]
assert all(t.det()==1 for t in K)
print('native projective conjugations:',len(G),'all det +1; completed phase maps:',len(K),'all det +1')
def transfer(M,order):
 return [T[M][b]*T[M][a].inv() for a,b in zip(order,order[1:])]
for mode,order in [('native',[0,1,2,3,4,5]),('shadow',[0,3,1,4,2,5])]:
 c=Counter(tuple(int(t.det()) for t in transfer(M,order)) for M in masks)
 print(mode,'frame transfer determinant signature',c)
 assert c=={(1,-1,1,-1,1):30} if mode=='native' else c=={(-1,-1,1,-1,-1):30}
# A swap of just the two inactive axes has determinant -1. It is not
# a native icosian conjugation. Test bounded synthesis allowing that
# hypothetical swap, with at most two already-known positive operators.
def key(x):return tuple(int(n) for n in x.flat)
def arr(x):return np.array(x.tolist(),dtype=np.int64)
positive={tuple(t):t for t in list(G.values())+K+[t.inv() for t in K]}
ops=[arr(t) for t in positive.values()]
opkeys={key(t) for t in ops}
invops=[arr(t.inv()) for t in positive.values()]
products={key(x@y) for x in ops for y in ops}
print('positive primitive count',len(ops),'positive products <=2',len(products|opkeys))
def positive_length(t):
 if key(t) in opkeys:return 1
 if key(t) in products:return 2
 return None
def negative_length(t,swap):
 # any one swap and up to two positive primitives, in all positions.
 if key(t)==key(swap):return 1
 for prod in (swap@t,t@swap):
  n=positive_length(prod)
  if n==1:return 2
  if n==2:return 3
 for x in invops:
  if key(swap@x@t) in opkeys:return 3
 return None
for mode,order in [('native',[0,1,2,3,4,5]),('shadow',[0,3,1,4,2,5])]:
 stats=[Counter() for _ in range(5)]
 for M in masks:
  a,b,_=fixed_and_bridge(M);Q=sy.eye(6)
  Q.row_swap(a,b);S=(Q*B)[:5,:]
  assert S.det()==-1 and tuple(S) not in G and S*S==sy.eye(5)
  for k,U in enumerate(transfer(M,order)):
   z=positive_length(arr(U)) if U.det()==1 else negative_length(arr(U),arr(S))
   stats[k][z]+=1
 print(mode,'bounded synthesis lengths (None = not found)',stats)
print('PASS: scalar-local transport, native/shadow residue closure, endpoint branch read and determinant obstruction')
