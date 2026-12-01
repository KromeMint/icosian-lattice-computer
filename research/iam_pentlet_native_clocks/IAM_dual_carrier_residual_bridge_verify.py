#!/usr/bin/env python3
"""Geometry-defined readout from the collective planar diagnostic to H24 residual.
Requires collective response and H24 flux residual certificates.
Hinge readout is a candidate linear measurement, not a derived force law.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 import IAM_dual_carrier_collective_response_verify as c
 import IAM_H24_flux_residual_verify as h
import numpy as np
from fractions import Fraction
t=c.t
def trn(M):return tuple(x.T for x in M)
def intmat(M):return M,np.zeros_like(M)
def obj(M):return tuple(x.astype(object) for x in M)
def mm(*M):
 R=obj(M[0])
 for Z in M[1:]:R=c.mm(R,obj(Z))
 return R
def rank(M):return c.rankmod(np.array((M[0]%101+23*(M[1]%101))%101,dtype=np.int64))
D0=np.zeros((30,60),dtype=np.int64);D1=D0.copy()
for j,(g,G) in enumerate(h.ed):
 i,k=3*c.idx[g],3*c.idx[G]
 D0[j,i:i+3]=t.v[G][2::2];D1[j,i:i+3]=t.v[G][3::2]
 D0[j,k:k+3]=-np.array(t.v[g][2::2]);D1[j,k:k+3]=-np.array(t.v[g][3::2])
# D/24 = hinge readout after restriction to planar components.
D=c.mm((D0,D1),c.R)
C=c.mm(intmat(h.Q),D) # C/360 is normalized residual projector readout
P=c.mm(intmat(h.B),D) # P/24 is normalized flux readout
assert rank(D)==30 and rank(C)==8 and rank(P)==11
assert rank(c.stack(C,P))==19
assert c.eq(mm(P,trn(C)),intmat(np.zeros((12,30),dtype=int)))
print('40 planar components -> 30 hinge coordinates; residual rank 8, flux rank 11, joint rank 19; readouts orthogonal.')
Qp=(np.eye(30,dtype=int)+h.A0)@h.Q
Qm=(np.eye(30,dtype=int)-h.A0)@h.Q
Qplus,Qminus=intmat(Qp),intmat(Qm) # 30 times parity projectors
G=mm(C,trn(C))
assert c.eq(G,intmat(2160*Qp+720*Qm))
print('Normalized residual readout Gram: eigenvalue 1/2 on + parity rank 4, 1/6 on - parity rank 4.')
# Isometric covariance of readout under conjugation follows from dot product
# and ordered oriented edge convention. Verify signed inversion explicitly.
Z0=np.zeros((60,60),dtype=int)
for g in c.F:
 i,j=3*c.idx[g],3*c.idx[t.inv[g]]
 Z0[j:j+3,i:i+3]=-np.eye(3,dtype=int)
assert c.eq(mm(D,intmat(Z0)),mm(intmat(-h.A0),D))
print('Natural polar antipodal inversion exchanges parity convention: D J=-A0 D.')
# Canonical minimum-norm lift for C: C^T (CC^T)^-1.
# On residual G^-1=(Qp+3Qm)/1944000.
Gi=intmat(Qp+3*Qm)
assert c.eq(mm(G,Gi),intmat(1944000*h.Q//15))
W=trn(C)
for name,M in [('A',c.Ma),('B',c.Mb),('native',c.N),('shadow',c.S),('shadow reversal difference',c.D),('native-shadow difference',c.E)]:
 CM=mm(C,M,c.R)
 assert rank(c.stack(C,CM))==16
 assert rank(mm(P,M,W))==8
 assert rank(mm(C,M,W))==8
 print(name,': residual readout not closed; flux coupling and compressed residual ranks 8.')
# Compare projected native-shadow trace at each polynomial order.
# G^-1 correction gives honest compression in the non-orthonormal readout,
# instead of treating C^T as its inverse.
def trace_pair(M):
 return tuple(sum(M0[i,i] for i in range(M0.shape[0])) for M0 in M)
for name,L0 in [('total',Gi),('+',intmat(Qp)),('-',intmat(3*Qm))]:
 coef=[]
 for i,(N,S) in enumerate(zip(c.NP,c.SP)):
  E=c.sub(N,S)
  val=trace_pair(mm(C,E,W,L0))
  if val!=(0,0):coef.append((i,tuple(Fraction(int(x),1944000*24**i) for x in val)))
 print('compressed native-shadow trace coefficients',name,coef)
# Off-diagonal parity blocks. Rank at most four, lower bound exact.
for name,M in [('A',c.Ma),('B',c.Mb),('native',c.N),('shadow',c.S),('shadow reversal difference',c.D),('native-shadow difference',c.E)]:
 X=mm(C,M,W)
 print(name,'parity-mixing ranks +<- -, -<- +:',rank(mm(Qplus,X,Qminus)),rank(mm(Qminus,X,Qplus)))
# Repeated block response observation: only a lower-bound test unless rank hits
# the exact upper bound min(8*samples,40). Work modulo 101 to avoid growth.
def mod(M):return np.array((M[0]%101+23*(M[1]%101))%101,dtype=np.int64)
for name,M in [('native',c.N),('shadow',c.S)]:
 V=mod(C);U=mod(M);obs=[];rows=[]
 for i in range(8):
  rows.append(V);obs.append(c.rankmod(np.vstack(rows)@mod(c.R)%101));V=V@U%101
 print(name,'successive full-block planar observation rank lower bounds:',obs)
# Also test five individual selected phases, before and after each phase.
for name,word in [('native',(c.Ma,c.Mb,c.Ma,c.Mb,c.Ma)),('shadow',(c.Ma,c.Ma,c.Mb,c.Mb,c.Ma))]:
 U=np.eye(60,dtype=np.int64);samples=[mod(C)]
 for M in word:
  U=mod(M)@U%101;samples.append(mod(C)@U%101)
 for start in (0,1):
  ranks=[c.rankmod(np.vstack(samples[start:start+k])@mod(c.R)%101) for k in range(1,6)]
  print(name,'within-pentlet observation start',start,'planar rank lower bounds:',ranks)
print('PASS: exact hinge bridge, parity Gram, residual leakage and compressed response.')
