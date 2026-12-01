#!/usr/bin/env python3
"""H5-selected H6 coupling network and lagged snapshot update.
Requires NumPy and IAM_H6_network_holonomy_verify.py (with dependencies).
Parallel old-slice read is a proposed interaction law, not a proof of
autonomous timing. All state values are geometric cyclic ranks relative to
observed edge-opposite vertices; matrix coordinates are verification only.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_H6_network_holonomy_verify import *
import numpy as np

order=sorted(FACES);ix={g:i for i,g in enumerate(order)}
I=np.eye(21,dtype=np.int64)
def selected(p,k):
 result={};Z={}
 for g,T0 in FACES.items():
  q=mul(p,g);U={mul(p,h) for h in T0}
  a=mul(inv[p],ranked(scores(U,power(rom['g5'],p,k),power(rom['g5'],q,k)))[-1])
  M=D[g,a];G=next(G for G in FACES if G!=g and FACES[G]<=M)
  assert E[g,G][1]==a
  result[g]=G;Z[g]=a
 return result,Z
def matrix(P,Z,base):
 A=I.copy()
 for g,G in P.items():
  k=next(k for k in range(3) if conj(qpow(g,k),base[g])==Z[g])
  A[ix[G],ix[g]]+=1;A[ix[G],20]-=k
 return A%3
def mpow(A,k):
 B=I.copy()
 while k:
  if k&1:B=B@A%3
  A=A@A%3;k//=2
 return B
def exactorder(A,n):
 assert np.array_equal(mpow(A,n),I)
 for p in (2,3,5,13):
  if n%p==0:assert not np.array_equal(mpow(A,n//p),I)
def paths(P):
 out={}
 for g in P:
  path=[];a=g
  while a not in path:path.append(a);a=P[a]
  out[g]=(path.index(a),frozenset(path[path.index(a):]))
 return out

def inverse_snapshot(P,X):
 # In selected-edge coordinates the update is y_g=x_g+sum incoming x.
 # Roots at depth 3 are known from their updated values. Unwind toward ring.
 incoming={g:[a for a in P if P[a]==g] for g in P}
 D0=paths(P);R=next(iter(D0.values()))[1];Y={}
 for k in (3,2,1):
  for g in P:
   if D0[g][0]==k:Y[g]=(X[g]-sum(Y[a] for a in incoming[g]))%3
 # Ring's 5 equations: z_i=x_i+x_{i-1}. An odd ring gives unique inverse.
 z={g:(X[g]-sum(Y[a] for a in incoming[g] if a not in R))%3 for g in R}
 for g in R:
  a=g;total=0
  for j in range(5):
   total+=(-1)**j*z[a]
   a=next(x for x in incoming[a] if x in R)
  assert a==g
  Y[g]=(2*total)%3
 return Y

stats=Counter();network={}
for p in range(120):
 P1,Z1=selected(p,1);P2,Z2=selected(p,2)
 assert selected(p,3)==(P1,Z1) and selected(p,4)==(P2,Z2)
 assert all(P1[g]!=P2[g] and Z1[g]!=Z2[g] for g in FACES)
 for k,P,Z in [(1,P1,Z1),(2,P2,Z2)]:
  D0=paths(P);rings={R for d,R in D0.values()}
  assert len(rings)==1
  R,=rings
  assert len(R)==5 and Counter(d for d,r in D0.values())=={0:5,1:5,2:5,3:5}
  incoming=Counter(P.values())
  assert Counter((d,incoming[g]) for g,(d,r) in D0.items())=={(0,2):5,(1,1):5,(2,1):5,(3,0):5}
  h,=frozenset.intersection(*(FACES[g] for g in R))
  assert h==conj(inv[p],anti[g5] if k==1 else anti[inv[g5]])
  assert all(P[g]==conj(h,g) for g in R)
  assert all(P[P[g]]!=g for g in P)
  # Verify entire inverse as linear operator on basis; all states follow.
  for x in order:
   V={g:int(g==x) for g in order}
   U={g:(V[g]+sum(V[a] for a in order if P[a]==g))%3 for g in order}
   assert inverse_snapshot(P,U)==V
  A=matrix(P,Z,Z)
  exactorder(A,120)
  network[p,k]=(P,Z)
  stats['phase networks']+=2 # 1=3, 2=4
  stats['inverse basis checks']+=20
 # Both native and shadow interior phase words, using one local coordinate
 # chart for comparison. Boundary 0/5 has no unique selector; hold assumed.
 AP=matrix(P1,Z1,Z1);AM=matrix(P2,Z2,Z1)
 B=AM@AP@AM@AP%3;BS=AM@AM@AP@AP%3
 assert not np.array_equal(B,BS)
 exactorder(B,26);exactorder(BS,26)
 stats['phase word comparisons']+=1
# Actual H30 transport covariant on all networks; in the moving chart
# a carried state update commutes with the relative frame relabelling.
for p in range(120):
 for k in (1,2):
  P,Z=network[p,k];PP,ZZ=network[C[p],k]
  assert all(PP[J(g)]==J(G) and ZZ[J(g)]==J(Z[g]) for g,G in P.items())
print('all 480 nonzero H5 phase networks: one 5-cycle plus five 3-node feeding chains')
print('odd/even H5 phases choose antipodal ring poles; orientation given by conjugation by ring direction')
print('no mutual two-cycle; incoming counts 0:5, 1:10, 2:5')
print('old-slice simultaneous update: invertible via chain unwind and 5-ring alternating sum')
print('fixed phase operator exact order 120 over F3')
print('native 1,2,3,4 and shadow 3,1,4,2 words: distinct affine maps, exact order 26 at every source')
print('phase boundaries give no unique mask; identity hold is an explicit provisional rule')
print('H30 covariance holds for all networks; no arbitrary serialization of isolated gates')
print('PASS:',stats)
