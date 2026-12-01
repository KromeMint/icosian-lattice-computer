#!/usr/bin/env python3
"""Native Z3 hinge curvature, flux translations and antipodal sectors.
Requires IAM_H6_network_holonomy_verify.py (and dependencies), NumPy.
Perturbing a hinge is a candidate native algebraic transport change, not
an established frustration or physical force law. Continuous equal-phase
forcing is treated separately from the finite connection.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_H6_network_holonomy_verify import *
import numpy as np
def rank3(A):
 A=np.array(A,dtype=np.int64)%3;r=0
 for j in range(A.shape[1]):
  p=next((i for i in range(r,A.shape[0]) if A[i,j]),None)
  if p is None:continue
  A[[p,r]]=A[[r,p]];A[r]=A[r]*A[r,j]%3
  for i in range(A.shape[0]):
   if i!=r:A[i]=(A[i]-A[i,j]*A[r])%3
  r+=1
 return r
def signedorder(x):return next(k for k in range(1,11) if qpow(x,k)==e)
vertices=sorted(FACES);ed=sorted(tuple(sorted(k)) for k in edge_cells);cells=sorted(hs)
vi={g:i for i,g in enumerate(vertices)};ei={xy:i for i,xy in enumerate(ed)};ci={h:i for i,h in enumerate(cells)}
B=np.zeros((12,30),dtype=np.int64);D0=np.zeros((30,20),dtype=np.int64)
R={}
for j,(g,G) in enumerate(ed):
 r=E[g,G][0];R[g,G]=r;R[G,g]=inv[r]
 D0[j,vi[g]]=-1;D0[j,vi[G]]=1
 for h in edge_cells[frozenset((g,G))]:
  B[ci[h],j]=1 if (g,G) in boundaries[h] else -1
assert np.all(B.sum(axis=0)==0) and np.all(B@D0==0)
assert rank3(B)==11 and rank3(D0)==19
# Edge alterations in native 2I; compute actual loop product, not just
# abstract incidence. Base signed representative is inverse-compatible.
def flux(R):
 F=[]
 for h in cells:
  ring=rings[h];w=e
  for a,b in oriented_edges(ring):w=mul(R[a,b],w)
  F.append(exponent(w,ring[0])%3)
 return np.array(F)
F0=flux(R);assert np.all(F0==2)
for j,(g,G) in enumerate(ed):
 for d in (1,-1):
  r=mul(qpow(G,d%6),R[g,G]);R1=dict(R);R1[g,G]=r;R1[G,g]=inv[r]
  assert conj(r,g)==G
  assert np.array_equal((flux(R1)-F0)%3,d*B[:,j]%3)
# Symmetric lift representatives are used only for this signed order census.
orders=Counter()
for (g,G),(r,a0) in E.items():
 orders[tuple(signedorder(mul(qpow(G,d%6),r)) for d in (0,1,-1))]+=1
 # Equal phase action in opposite directions is distinct from an inverse-
 # compatible connection. Transport there/back returns g^(2d).
 for d in (1,-1):
  f=mul(qpow(G,d%6),r);back=mul(qpow(g,d%6),inv[r])
  assert mul(back,f)==qpow(g,(2*d)%6)
assert orders=={(4,5,10):60}
print('60 native hinge modifications: exactly one +1 and one -1 cell flux change')
print('Z3 edge rank 11, gauge rank 19, B*D0=0; 3^11=177147 allowed flux configurations')
print('all 60 directed symmetric hinge lifts: signed orders 4,5,10 for shifts 0,+1,-1')
print('equal directed phase shifts out/back give g^(2d), not identity')

# Cell graph is the native direction icosahedron.
A=np.zeros((12,12),dtype=np.int64)
quotient=Counter()
for xy,F in edge_cells.items():
 h,j=tuple(F);A[ci[h],ci[j]]=A[ci[j],ci[h]]=1
 quotient[frozenset((axis[h],axis[j]))]+=1
assert len(quotient)==15 and set(quotient.values())=={2}
assert np.array_equal(B@B.T,5*np.eye(12,dtype=np.int64)-A)
# Even and odd antipodal amplitudes in six oriented axis coordinates.
Hplus=np.zeros((12,6),dtype=np.int64);Hminus=Hplus.copy()
for i,h in enumerate(hs):
 a=axis[h];Hplus[ci[h],a]=1
 Hminus[ci[h],a]=1 if h<inv[h] else -1
L=B@B.T;I6=np.eye(6,dtype=np.int64);J6=np.ones((6,6),dtype=np.int64)
LP=6*I6-J6
assert np.array_equal(L@Hplus,Hplus@LP)
LA=Hminus.T@A@Hminus//2
assert np.array_equal(A@Hminus,Hminus@LA) and np.array_equal(LA@LA,5*I6)
assert np.trace(LA)==0
# The three native imaginary coordinate columns are the +sqrt5 sector.
# Conjugating their golden limbs gives the -sqrt5 sector.
for h in cells:
 X=v[h][2:]
 NS=tuple(sum(v[k][j] for k in cells if k in nat[h]) for j in range(2,8))
 assert NS==sub(times(phi(X),2),X)

# Pair each native edge with its antipodal lift. Match root sign through
# actual cell orientation, then form even/odd paired flux translations.
even=[];odd=[]
for j,(g,G) in enumerate(ed):
 h,k=tuple(edge_cells[frozenset((g,G))]);j2=ei[tuple(sorted((inv[g],inv[G])))]
 assert edge_cells[frozenset(ed[j2])]==frozenset((inv[h],inv[k]))
 P=np.array([B[ci[inv[z]],j] for z in cells])
 assert np.array_equal(P,B[:,j2]) or np.array_equal(P,-B[:,j2])
 even.append(B[:,j]+P);odd.append(B[:,j]-P)
assert rank3(np.stack(even,axis=1))==5
assert rank3(np.stack(odd,axis=1))==6
assert rank3(L)==7
assert rank3(L@np.stack(even,axis=1))==0
assert rank3(L@np.stack(odd,axis=1))==6
print('antipodal quotient K6: 15 axis links, each has two native lifts')
print('paired flux translations: even rank 5, odd rank 6 over F3')
print('real even Laplacian: 6I-J (constant + five contrast modes)')
print('real odd adjacency square = 5I; odd Laplacian eigenvalues 5 +/- sqrt(5), each multiplicity 3')
print('native imaginary coordinates give +sqrt(5) adjacency eigenspace; golden conjugate coordinates give -sqrt(5)')
print('mod 3 Laplacian rank 7; all conserved even translations annihilated, odd translations invertible')
# Native global conjugation permutes oriented cell and edge incidence.
for k in range(120):
 for h in cells:
  assert { (conj(k,a),conj(k,b)) for a,b in boundaries[h]}==boundaries[conj(k,h)]
 for g,G in ed:
  r=E[g,G][0]
  assert conj(k,r)==E[conj(k,g),conj(k,G)][0]
print('full 2I conjugation covariance of cell boundaries and hinge representatives')
print('PASS: native flux translation, gauge/charge structure and antipodal spectral decomposition.')
