#!/usr/bin/env python3
"""Euclidean Clifford ledger for observable and hidden planar carriers.
Requires IAM_dual_carrier_perpendicular_readout_verify.py.
All relations exact over Q(phi), with sqrt(3) normalization explicitly noted.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 import IAM_dual_carrier_perpendicular_readout_verify as r
import numpy as np
from collections import Counter
b=r.b;c=r.c;t=r.t
H=r.H;dm=r.dm
P=b.intmat(b.Z0);J=r.J
I=(c.I,c.O)
# Plane metric, polar parity, and unnormalized quarter-turn.
assert c.eq(b.mm(P,P),I)
assert c.eq(b.trn(P),P)
assert c.eq(b.mm(P,J),c.muls(b.mm(J,P),-1))
JP=b.mm(J,P)
assert c.eq(b.trn(JP),JP)
assert c.eq(c.muls(b.mm(JP,JP),4),c.R)
assert c.eq(b.mm(P,JP),c.muls(b.mm(JP,P),-1))
for X in (P,J,JP):
 assert (dm(r.Z)*dm(X)*H).is_zero_matrix
print('Hidden: P and JP/sqrt(3) are symmetric Euclidean Clifford generators, square +I and anticommute on the plane; preserve hidden 8.')
print('Their product P JP/sqrt(3)=-J/sqrt(3) squares -I. Verified Cl(2,0), not an asserted third generator.')
# Compare residual induced quarter-turn K to earlier Cl(3,0) volume.
# K numerator scale 1944000 in original 30-dimensional edge coordinates.
K=r.K
Kr=t.coord(np.array(K[0],dtype=np.int64),np.array(K[1],dtype=np.int64),1944000)
P0=t.P0
Pp=t.sc(t.plus(t.one,P0),1,0,2)
Pm=t.sc(t.minus(t.one,P0),1,0,2)
hits=[]
for s in (1,-1):
 for a,d in ((1,3),(3,1)):
  if t.eq(Kr,t.sc(t.prod(t.J0,t.plus(t.sc(Pp,a),t.sc(Pm,d))),s)):
   hits.append((s,a,d))
print('Residual K vs prior J0 parity weighting (sign,+,-):',hits)
# Check previously certified 3-generator Euclidean Clifford identity.
for i in range(3):
 for j in range(3):
  assert t.eq(t.plus(t.prod(t.Gamma[i],t.Gamma[j]),t.prod(t.Gamma[j],t.Gamma[i])),t.sc(t.one,2 if i==j else 0))
assert t.eq(t.prod(t.prod(t.Gamma[0],t.Gamma[1]),t.Gamma[2]),t.J0)
assert t.eq(t.prod(t.J0,t.J0),t.neg(t.one))
print('Observed residual: previous Cl(3,0) Gamma basis and pseudoscalar J0 reverified.')
# Exact hidden symmetry subgroup. Conjugation action on directions and tangent
# vectors, numerator twice the actual orthogonal matrix.
def rot(g):
 X=np.zeros((60,60),dtype=int);Y=X.copy()
 L=np.array([t.v[t.conj(g,k)][2:] for k in t.qaxis]).T
 for h in c.F:
  i=3*c.idx[t.conj(g,h)];j=3*c.idx[h]
  X[i:i+3,j:j+3]=L[::2];Y[i:i+3,j:j+3]=L[1::2]
 return X,Y
# Modular annihilator identifies candidates; exact tests certify all matches.
Zmod=r.mod(r.Z)
def rr(A,p=101):
 A=A.copy()%p;k0=0;piv=[]
 for k in range(A.shape[1]):
  j=next((j for j in range(k0,A.shape[0]) if A[j,k]),None)
  if j is None:continue
  A[[k0,j]]=A[[j,k0]];row=A[k0]*pow(int(A[k0,k]),-1,p)%p
  A=(A-A[:,k,None]*row)%p;A[k0]=row;k0+=1;piv.append(k)
 return A[:k0],piv
Zred,piv=rr(Zmod);free=[i for i in range(60) if i not in piv]
Hm=np.zeros((60,8),dtype=np.int64);Hm[free]=np.eye(8,dtype=np.int64);Hm[piv]=-Zred[:,free]%101
assert not np.any(Zmod@Hm%101)
stab=[]
# For failing modular test, a nonzero entry proves failure over Q(phi);
# the exact rank/pivot certificates show modular Hm specializes the true kernel.
# Direct exact tests for all positive cases.
for g in range(120):
 M=rot(g)
 if not np.any(Zmod@r.mod(M)@Hm%101):
  assert (dm(r.Z)*dm(M)*H).is_zero_matrix
  stab.append(g)
assert len(stab)==20
h5={t.qpow(t.g5,k) for k in range(5)}
normalizer={g for g in range(120) if {t.conj(g,h) for h in h5}==h5}
assert set(stab)==normalizer
print('Hidden stabilizer exactly order 20, the native H5 normalizer (Dic5); six conjugate charts.')
# Six orbit subspaces, exact rank lower bounds and intersections (rank16 cap).
orbit=[]
for g in range(120):
 M=r.mod(rot(g));X=M@Hm%101
 if not any(c.rankmod(np.hstack((Y,X)))==8 for Y in orbit):orbit.append(X)
assert len(orbit)==6
print('Six hidden charts pairwise direct-sum rank census modulo 101:',Counter(c.rankmod(np.hstack((X,Y))) for i,X in enumerate(orbit) for Y in orbit[i+1:]))
print('Joint span of six hidden charts modulo 101:',c.rankmod(np.hstack(orbit)))
print('PASS: Euclidean Clifford ledger, residual comparison, and hidden chart stabilizer.')
