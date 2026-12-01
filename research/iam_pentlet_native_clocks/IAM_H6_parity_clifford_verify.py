#!/usr/bin/env python3
"""Native direction-weighted parity response and Clifford identity.
Requires IAM_H24_flux_residual_verify.py (and dependencies), NumPy/SymPy.
The edge weighting is an exact candidate response, NOT a proven physical
frustration law. Equal traversal sense and antipodal inversion differ.
A readout of flux-invisible connection variables is not gauge-invariant.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_H24_flux_residual_verify import *

def qmatrix(a,b):return sy.Matrix(a.tolist())+sy.Matrix(b.tolist())*(1+sy.sqrt(5))/2
def pairMM(U,V):
 a,b=U;c,d=V
 return a@c+b@d,a@d+b@c+b@d
def root5(V):
 a,b=V
 return 2*b-a,2*a+b # (2phi-1)*(a+bphi)
def edge_weights(g):
 L=[]
 for j in range(30):
  h,k=[cells[np.where(B[:,j]==s)[0][0]] for s in (-1,1)]
  # Dot limbs are four times the real inner product.
  # Re(g)=1/2, Re(h)=Re(k)=phi/2; subtract scalar contribution.
  L.append(sub(add(dot(g,h),dot(g,k)),(0,2)))
 return np.array(L,dtype=np.int64)

Ks={};Ws={};full_even=[];full_odd=[];stats=Counter()
for g in allg6:
 W=edge_weights(g);Ws[g]=W
 assert np.array_equal(W,-edge_weights(inv[g]))
 for a in (0,1):
  D=np.diag(W[:,a])
  assert np.array_equal(A0@D,-D@A0)
 # K = Pi8*D_g*Pi8, numerator 900*K (Q=15 Pi8; dot denom4).
 U=(Q@(W[:,0,None]*Q),Q@(W[:,1,None]*Q))
 Ks[g]=U
 for a in U:
  assert np.array_equal(a,a.T)
  assert np.array_equal(A0@a,-a@A0)
  assert np.array_equal(Q@a,15*a)
 # Rank and output selection of the flux readout B*D_g; denominator4 omitted.
 for s in (1,-1):
  X=basis[s]
  V=(B@(W[:,0,None]*X),B@(W[:,1,None]*X))
  Pc=np.zeros((12,12),dtype=np.int64)
  for h in cells:Pc[ci[inv[h]],ci[h]]=1
  assert all(np.array_equal(Pc@a,-s*a) for a in V)
  assert all(not np.any(a.sum(axis=0)) for a in V)
  assert qmatrix(*V).rank()==3
  if s==1:
   root=root5(V)
   assert all(np.array_equal(A@a,-b) for a,b in zip(V,root))
   # Conjugating golden coefficients exchanges the odd eigensector.
   Vsig=(V[0]+V[1],-V[1]);root=root5(Vsig)
   assert all(np.array_equal(A@a,b) for a,b in zip(Vsig,root))
   full_even.append(qmatrix(*V))
  else:
   assert all(np.array_equal(L@a,6*a) for a in V)
   full_odd.append(qmatrix(*V))
  stats['rank3 readouts']+=1
 # H6 fixes precisely two H24 lines; test their sum and difference.
 q,r=[q for q in Qs if g in H[q]]
 for s in (1,-1):
  addv=Vall[s][q]+Vall[s][r];subv=Vall[s][q]-Vall[s][r]
  bright,dark=(addv,subv) if s==1 else (subv,addv)
  for x,flag in ((bright,True),(dark,False)):
   V=[B@(W[:,a]*x) for a in (0,1)]
   assert any(np.any(v0) for v0 in V)==flag
  # The projected interaction pairs bright-to-bright and dark-to-dark.
  for x,z in ((bright,Vall[-s][q]-Vall[-s][r] if s==1 else Vall[-s][q]+Vall[-s][r]),
              (dark,Vall[-s][q]+Vall[-s][r] if s==1 else Vall[-s][q]-Vall[-s][r])):
   Uc=[Q@(W[:,a]*x) for a in (0,1)]
   assert any(np.any(u) for u in Uc)
   for u in Uc:assert np.array_equal(u*int(z@z),z*int(z@u))
  stats['H6 fixed pair selection']+=1
 # Native 3D imaginary direction span, rank-four coupling follows from K^2.
 S0,S1=pairMM(U,U)
 assert np.array_equal(S0,4500*Q) and not np.any(S1)
# Gamma(v)=3K_v, {Gamma(v),Gamma(w)}=2 <v,w> Pi8.
# K numerator 900; RHS numerator 3000*(dot_limb - scalar)*Q.
for g,h in itertools.product(allg6,repeat=2):
 U=pairMM(Ks[g],Ks[h]);V=pairMM(Ks[h],Ks[g])
 a,b=sub(dot(g,h),(1,0))
 assert np.array_equal(U[0]+V[0],3000*a*Q)
 assert np.array_equal(U[1]+V[1],3000*b*Q)
 stats['Clifford anticommutators']+=1
# Check actual 3D span of axes and global quintet readout.
assert qmatrix(np.array([v[g][2::2] for g in allg6]),np.array([v[g][3::2] for g in allg6])).rank()==3
assert sy.Matrix.hstack(*full_even).rank()==3
assert sy.Matrix.hstack(*full_odd).rank()==5
assert stats=={'rank3 readouts':40,'H6 fixed pair selection':40,'Clifford anticommutators':400}
print('direction weight even under edge reversal, odd under antipodal inversion')
print('K=Pi8 D Pi8: full-rank parity exchange; K^2=Pi8/12 for all 20 H6 axes')
print('Gamma=3K: exact Euclidean Clifford anticommutator, all 400 axis pairs')
print('B D: even W4 -> conjugate vector sector rank3; golden coefficient conjugate -> native vector sector')
print('B D: odd W4 -> quintet rank3 per H6 axis, global rank5')
print('H6 fixed pair sum/difference select bright/dark channels; K couples bright-bright and dark-dark')
print('PASS:',stats)
