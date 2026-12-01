#!/usr/bin/env python3
"""Exact hidden planar sector and perpendicular residual readout.
Requires IAM_dual_carrier_residual_bridge_verify.py. The maps are geometric
diagnostics on the existing phase response, not a physical update law.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 import IAM_dual_carrier_residual_bridge_verify as b
import numpy as np
import sympy as sy
from sympy.polys.matrices import DomainMatrix
c=b.c;t=b.t
J0=np.zeros((60,60),dtype=np.int64);J1=J0.copy()
for g in c.F:
 i=3*c.idx[g];x,y,z=t.v[g][2::2];u,v,w=t.v[g][3::2]
 J0[i:i+3,i:i+3]=[[0,-z,y],[z,0,-x],[-y,x,0]]
 J1[i:i+3,i:i+3]=[[0,-w,v],[w,0,-u],[-v,u,0]]
J=J0,J1
assert c.eq(c.muls(b.mm(J,J),4),c.muls(c.R,-1))
assert c.eq(b.trn(J),c.muls(J,-1))
Cp=b.mm(b.C,J)
# J acts as sqrt(3) times 90-degree rotation on each plane.
assert c.eq(b.mm(Cp,b.trn(Cp)),c.muls(b.G,3))
# K=C J C^T (CC^T)^-1 on the residual, with inverse denominator 1944000.
K=b.mm(Cp,b.trn(b.C),b.Gi)
assert c.eq(b.mm(K,b.C),c.muls(Cp,1944000))
assert c.eq(b.mm(K,K),c.muls(b.intmat(b.h.Q),-3*1944000**2//15))
print('Perpendicular readout C J is exactly a residual-space transformation K C; joint rank remains 8, K^2=-3I on residual.')
# Parity exchange, and metric-normalized map squares exactly -I.
A0=b.intmat(b.h.A0)
assert c.eq(b.mm(A0,K),c.muls(b.mm(K,A0),-1))
print('K exchanges the two rank-four residual parity sectors; K/sqrt(3) is a complex structure.')
# Exact invariant hidden sector: collect constraints for all words of length
# <=2 on the plane, using the unscaled phase increments A,B. Their words
# span the same observability rows as the phase maps I+epsilon*A/24.
ax=c.sub((12*c.I,c.O),c.R)
obs=[b.C]+[b.mm(b.C,M,c.R) for M in (c.A,c.B)]
obs += [b.mm(b.C,M,N,c.R) for M in (c.A,c.B) for N in (c.A,c.B)]
def stack(L):return tuple(np.vstack([Z[i] for Z in L]) for i in range(2))
Z=stack([ax]+obs)
# Select independent rows over F_101, then verify the entire kernel exactly.
def mod(M):return np.array((M[0]%101+23*(M[1]%101))%101,dtype=np.int64)
Zmod=mod(Z);basis=[];r=0
for i in range(Zmod.shape[0]):
 rr=c.rankmod(Zmod[basis+[i]])
 if rr>r:basis.append(i);r=rr
assert r==52
F=sy.QQ.algebraic_field((1+sy.sqrt(5))/2)
def dm(M):
 A,B=M
 return DomainMatrix([[F([sy.QQ(int(y)),sy.QQ(int(x))]) for x,y in zip(a,b)] for a,b in zip(A,B)],A.shape,F)
Bmat=dm(tuple(x[basis] for x in Z))
H=Bmat.nullspace().transpose()
assert H.shape==(60,8)
assert (dm(Z)*H).is_zero_matrix
assert (dm(ax)*H).is_zero_matrix
print('Exact golden-field kernel of length<=2 observations has dimension 8 in the 40-plane.')
# Verify invariant kernel by direct annihilation of both phase increments.
for M in (c.A,c.B):
 assert (dm(Z)*dm(M)*H).is_zero_matrix
print('Hidden kernel invariant under both phase increments, hence under arbitrary native/shadow phase words and all scalar weights.')
# Is hidden space invariant under J? and can other geometry measurements see it?
print('Local perpendicular rotation preserves hidden kernel:',(dm(Z)*dm(J)*H).is_zero_matrix)
for label,M in [('same residual',b.C),('perpendicular residual',Cp),('hinge readout',b.D),('perpendicular hinge',b.mm(b.D,J)),('flux',b.P),('perpendicular flux',b.mm(b.P,J))]:
 print(label,'exact hidden-sector readout rank:',(dm(M)*H).rank())
# Combined readings on the exact hidden sector.
for label,M in [('hinge',b.D),('flux',b.P)]:
 Mp=b.mm(M,J)
 print(label,'joint ordinary/perpendicular hidden-sector rank:',(dm(stack([M,Mp]))*H).rank())
 for name,U in [('A',c.Ma),('B',c.Mb)]:
  print(label,name,'two observations ordinary rank:',(dm(stack([M,b.mm(M,U)]))*H).rank(),
        'combined rank:',(dm(stack([M,Mp,b.mm(M,U),b.mm(Mp,U)]))*H).rank())
# Does signed polar antipodal map preserve the hidden sector?
polar=b.intmat(b.Z0)
if (dm(Z)*dm(polar)*H).is_zero_matrix:
 print('Hidden polar antipodal parity dimensions:',8-(dm(c.sub(polar,(c.I,c.O)))*H).rank(),8-(dm(c.add(polar,(c.I,c.O)))*H).rank())
else:print('Hidden sector not invariant under polar antipodal inversion in fixed phase chart.')
# One sample of a residual plus perpendicular residual cannot improve rank;
# one can use the hinge/flux channels to test recovery from hidden sector.
# For four successive observations, modular rank hits upper bound 32; exact
# hidden kernel proves rank can never exceed 32.
for name,word in [('native',(c.Ma,c.Mb,c.Ma,c.Mb,c.Ma)),('shadow',(c.Ma,c.Ma,c.Mb,c.Mb,c.Ma))]:
 U=np.eye(60,dtype=np.int64);rows=[];counts=[]
 for i in range(6):
  rows.append(mod(b.C)@U%101)
  counts.append(c.rankmod(np.vstack(rows)@mod(c.R)%101))
  U=mod(word[i%5])@U%101
 assert counts==[8,16,24,32,32,32]
 print(name,'exact within-pentlet residual observation ranks:',counts)
print('PASS: exact invariant hidden sector and perpendicular readout.')
