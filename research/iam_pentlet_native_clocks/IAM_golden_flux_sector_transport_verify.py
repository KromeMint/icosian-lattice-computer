#!/usr/bin/env python3
"""Golden-conjugate flux sector exchange and native two-route transport.
Requires IAM_native_flux_translation_verify.py (and dependencies), NumPy,
SymPy. The equal route split is a candidate algebraic transport operator,
not an established physical flux law or spontaneous split mechanism.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_native_flux_translation_verify import *
import sympy as sy

F={h:qpow(S[h],7) for h in hs}
assert set(F.values())==set(hs)
assert all(F[F[h]]==inv[h] for h in hs)
P=np.zeros((12,12),dtype=np.int64);Pa=P.copy()
for h in cells:
 P[ci[F[h]],ci[h]]=1;Pa[ci[inv[h]],ci[h]]=1
 assert v[F[h]][2:]==scale(v[S[h]][2:])
assert np.array_equal(P@P,Pa) and np.array_equal(Pa@Pa,np.eye(12,dtype=np.int64))
J12=np.ones((12,12),dtype=np.int64);I12=np.eye(12,dtype=np.int64)
assert np.array_equal(P@A@P.T,J12-I12-Pa-A)
assert np.array_equal((P@A@P.T)@Hminus,-A@Hminus)
assert np.array_equal((P@A@P.T)@Hplus,A@Hplus)
# The native odd eigenvectors, and their golden conjugates, are exchanged.
# A*X=+sqrt5 X and A*Xsigma=-sqrt5 X (proved in prior certificate).
assert np.array_equal((L@P+P@L)@Hminus,10*P@Hminus)
assert scale(scale((4,2)))==(6,-2) # phi^-2*(5+sqrt5)=5-sqrt5
for k in range(120):
 for h in hs:
  assert F[conj(k,h)]==conj(S[k],F[h])
print('golden-conjugate native lift F=sigma(h)^7: F^2=antipodal, F^4=identity')
print('F exchanges adjacency and nonantipodal nonadjacency; preserves even sector, swaps odd eigenvalues')
print('phi^-2*(5+sqrt5)=5-sqrt5; area scaling compensation is conditional, not a flux law')
print('F intertwines all 120 native conjugations with their golden-conjugate action')

def edgevec(a,b):
 i,j=ci[a],ci[b]
 k,=[k for k in range(30) if B[i,k]*B[j,k]==-1]
 col=np.zeros(30,dtype=np.int64);col[k]=B[j,k]
 return col
T2=np.zeros((30,30),dtype=np.int64);used=set()
for j in range(30):
 a,b=[cells[np.where(B[:,j]==s)[0][0]] for s in (-1,1)]
 x,y=F[a],F[b]
 assert y not in nat[x] and y!=inv[x]
 C0=nat[x]&nat[y]&set(hs)
 assert len(C0)==2
 c,d=C0;assert d in nat[c]
 mask=frozenset({x,y}|C0);assert mask in masks
 used.add(mask)
 paths=[edgevec(x,m)+edgevec(m,y) for m in C0]
 assert np.array_equal(B@paths[0],B@paths[1])
 assert np.array_equal(B@(paths[0]-paths[1]),np.zeros(12,dtype=np.int64))
 T2[:,j]=paths[0]+paths[1]
 assert np.count_nonzero(T2[:,j])==4
assert used==masks and len(used)==30
assert np.array_equal(B@T2,2*P@B)
I30=np.eye(30,dtype=np.int64)
assert sy.Matrix(T2.tolist()).det()==2**22
assert rank3(T2)==30
X=T2@T2;Y=X@X
assert not np.any((X-4*I30)@(X-I30)@(X+4*I30))
assert not np.any((Y-16*I30)@(Y-I30))
assert sy.Matrix((Y-16*I30).tolist()).rank()==8
assert not np.any(B@(Y-16*I30))
# M=T2/2 over R; in F3, M=2*T2. Repeated maps differ after 4.
M=2*T2%3
assert np.array_equal(B@M%3,P@B%3)
def mp(A,n):
 X=I30.copy()
 for _ in range(n):X=X@A%3
 return X
assert np.array_equal(mp(M,12),I30)
assert not np.array_equal(mp(M,6),I30) and not np.array_equal(mp(M,4),I30)
N=mp(M,4)-I30
assert rank3(N)==8 and not np.any(N@N%3) and not np.any(B@N%3)
print('30 native edges map bijectively to 30 opposite-vertex two-hop pentlet masks')
print('symmetric path transport M: B*M=P*B; det(2M)=2^22; rank 30 real and ternary')
print('real M^4 has eigenvalues 1 (22 modes), 1/16 (8 circulation modes); exact polynomial verified')
print('ternary M exact order 12; flux exact order 4; N=M^4-I rank 8, N^2=0 and B*N=0')
print('PASS: geometric sector exchange, reversible edge translation and flux-invisible residual.')
