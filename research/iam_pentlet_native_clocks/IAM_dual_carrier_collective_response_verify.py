#!/usr/bin/env python3
"""Simultaneous 20-face vector response under lag-completed phase words.
This lifts the previous diagnostic to a 60-dimensional space, not a derived
physical update law: (M_P x)_g = x_g + epsilon Q_g sum_{h:P(h)=g} x_h.
Uses integer Q(phi) limbs and exact finite-field rank certificates.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 import IAM_dual_carrier_pentlet_lag_verify as a
import numpy as np
from fractions import Fraction
from collections import Counter
t=a.t;n=a.n;F=sorted(a.F);idx={x:i for i,x in enumerate(F)}
AP,BP=[n.network[t.e,k][0] for k in (1,2)]
# All source charts are conjugates of the identity chart, simultaneously.
for p in range(120):
 for k,P in [(1,AP),(2,BP)]:
  assert all(n.network[p,k][0][t.conj(t.inv[p],g)]==t.conj(t.inv[p],G) for g,G in P.items())
print('All 120 source phase pairs conjugate simultaneously; spectrum and ranks chart-independent.')
def zz():return np.zeros((60,60),dtype=np.int64)
I=np.eye(60,dtype=np.int64);O=zz()
def T(P):
 X=zz();Y=zz()
 for g,G in P.items():
  i,j=idx[G]*3,idx[g]*3
  q=np.array(a.Qs[G])
  X[i:i+3,j:j+3]=q[:,:,0];Y[i:i+3,j:j+3]=q[:,:,1]
 return X,Y
def mm(a,b):return a[0]@b[0]+a[1]@b[1],a[0]@b[1]+a[1]@b[0]+a[1]@b[1]
def sub(a,b):return a[0]-b[0],a[1]-b[1]
def add(a,b):return a[0]+b[0],a[1]+b[1]
def muls(a,n):return a[0]*n,a[1]*n
def eq(a,b):return all(np.array_equal(x,y) for x,y in zip(a,b))
def stack(a,b):return np.vstack((a[0],b[0])),np.vstack((a[1],b[1]))
def tr(a):return int(np.trace(a[0])),int(np.trace(a[1]))
def rankmod(A,p=101):
 A=A.copy()%p;r=0
 for k in range(A.shape[1]):
  j=next((j for j in range(r,A.shape[0]) if A[j,k]),None)
  if j is None:continue
  A[[r,j]]=A[[j,r]]
  row=A[r]*pow(int(A[r,k]),-1,p)%p
  A=(A-A[:,k,None]*row)%p;A[r]=row;r+=1
 return r
# Map Z[phi] to F_101 via phi=23, a root of x^2-x-1.
# Rank there lower-bounds exact rank in Q(phi).
def ranklb(M):return rankmod((M[0]%101+23*(M[1]%101))%101)
A,B=T(AP),T(BP)
# Plane projector R = diag(2 Q_g) (numerator is Q_g*24, divide by 12).
X=zz();Y=zz()
for g in F:
 i=idx[g]*3;v=np.array(a.Qs[g]);X[i:i+3,i:i+3]=v[:,:,0];Y[i:i+3,i:i+3]=v[:,:,1]
R=(X,Y)
assert eq(mm(R,R),muls(R,12))
assert tr(R)==(480,0) # rank 40 exactly
for M in (A,B):
 assert eq(mm(R,M),muls(M,12))
 assert len(set((AP if M is A else BP).values()))==15
 assert ranklb(M)==30 # upper bound 15 output planes x 2
assert ranklb(stack(A,B))==60 # no nonzero common fixed vector for two phases
print('20 axial linear invariants, 40-dimensional response planes; each phase update rank 30; common phase fixed space zero.')
Ma=add((240*I,O),A);Mb=add((240*I,O),B)
def word(W):
 X=(I,O)
 for M in W:X=mm(M,X)
 return X
N=word([Ma,Mb,Ma,Mb,Ma]);S=word([Ma,Ma,Mb,Mb,Ma]);Sr=word([Ma,Mb,Mb,Ma,Ma])
NI=sub(N,(240**5*I,O));SI=sub(S,(240**5*I,O));D=sub(S,Sr);E=sub(N,S)
for name,M in [('native minus I',NI),('shadow minus I',SI),('shadow reversal difference',D),('native-shadow difference',E)]:
 assert eq(mm(R,M),muls(M,12))
 assert ranklb(M)==40
 assert ranklb(mm(M,R))==40
 print(name,': exact rank 40, also rank 40 on the response plane')
assert ranklb(stack(NI,SI))==60
print('Native and shadow each have a 20-dimensional fixed space complementary to response plane; their fixed spaces intersect only at zero.')
# Both phase maps are invertible at epsilon=1/10: each has rank 60 modulo 101.
assert ranklb(Ma)==ranklb(Mb)==60
# Multiplication here can overflow int64 only if larger than 5-factor word;
# promote to arbitrary precision for 6-factor relation.
def obj(a):return tuple(x.astype(object) for x in a)
assert eq(mm(obj(Ma),obj(S)),mm(obj(Sr),obj(Ma)))
print('Shadow reversed word is similar by conjugation with phase A; exact isospectrality.')
# Native and shadow spectrum distinction by trace (no floating point).
delta=tr(E)
assert delta!=(0,0)
print('Trace difference native minus shadow:',tuple(Fraction(x,240**5) for x in delta),'golden limbs')
# Trace polynomial coefficients, in alpha=epsilon/24.
def coeff(W):
 P=[(I,O)]
 for M in W:
  C=[(zz(),zz()) for _ in range(len(P)+1)]
  for i,Z in enumerate(P):
   C[i]=add(C[i],Z)
   C[i+1]=add(C[i+1],mm(M,Z))
  P=C
 return P
NP=coeff([A,B,A,B,A]);SP=coeff([A,A,B,B,A]);RP=coeff([A,B,B,A,A])
print('Trace difference coefficients in epsilon:',[(i,tuple(Fraction(x,24**i) for x in tr(sub(NP[i],SP[i])))) for i in range(6) if tr(sub(NP[i],SP[i]))!=(0,0)])
print('Reversal difference polynomial nonzero degrees:',[i for i in range(6) if not eq(SP[i],RP[i])])
# Approximate spectrum for illustration only, exact rank proof above.
for name,M in [('native',N),('shadow',S)]:
 X=(M[0]+(1+np.sqrt(5))/2*M[1])/240**5
 ev=np.linalg.eigvals(X);active=[z for z in ev if abs(z-1)>1e-7]
 print(name,'approximate active spectrum: count',len(active),'complex',sum(abs(z.imag)>1e-7 for z in active),'abs min/max',float(min(map(abs,active))),float(max(map(abs,active))))
print('PASS: simultaneous collective response and exact invariant-plane / spectral separation checks.')
