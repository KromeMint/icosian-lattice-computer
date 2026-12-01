#!/usr/bin/env python3
"""Clifford commutator algebra and factorization of the H24 frame action.
Requires IAM_H6_parity_clifford_verify.py (and dependencies).
Exact Q(phi) matrices on the eight-dimensional residual.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_H6_parity_clifford_verify import *
from math import gcd
from functools import reduce

X=np.column_stack((basis[1][:,:4],basis[-1][:,:4]))
I8=np.eye(8,dtype=np.int64);O8=np.zeros((8,8),dtype=np.int64)
G=np.zeros((8,8),dtype=np.int64)
G[:4,:4]=G[4:,4:]=np.eye(4,dtype=np.int64)+np.ones((4,4),dtype=np.int64)
assert np.array_equal(G@X.T@X,30*I8)
# Matrices (A+B phi)/d, reduced integer numerator limbs.
def norm(a,b,d=1):
 a=np.array(a,dtype=np.int64);b=np.array(b,dtype=np.int64)
 n=reduce(gcd,(int(x) for x in np.concatenate((a.ravel(),b.ravel()))),abs(d))
 return a//n,b//n,d//n
one=norm(I8,O8);zero=norm(O8,O8)
def plus(U,V):
 a,b,d=U;c,f,e0=V
 return norm(a*e0+c*d,b*e0+f*d,d*e0)
def neg(U):a,b,d=U;return -a,-b,d
def minus(U,V):return plus(U,neg(V))
def prod(U,V):
 a,b,d=U;c,f,e0=V
 return norm(a@c+b@f,a@f+b@c+b@f,d*e0)
def sc(U,a,b=0,d=1):
 x,y,e0=U
 return norm(a*x+b*y,b*x+(a+b)*y,e0*d)
def eq(U,V):
 a,b,d=U;c,f,e0=V
 return np.array_equal(a*e0,c*d) and np.array_equal(b*e0,f*d)
def tr(U):
 a,b,d=U;return int(np.trace(a)),int(np.trace(b)),d
def coord(a,b=None,d=1):
 if b is None:b=np.zeros_like(a)
 U=norm(G@X.T@a@X,G@X.T@b@X,30*d)
 x,y,e0=U
 assert np.array_equal((a@X)*e0,X@x*d)
 assert np.array_equal((b@X)*e0,X@y*d)
 return U
def gvec(x):
 # x is a unit quaternion's imaginary coordinates in doubled limbs.
 U=zero
 for j in range(3):U=plus(U,sc(Gamma[j],x[2+2*j],x[3+2*j],2))
 return U
# Coordinate Clifford generators from differences of actual H6 directions.
base=lookup[(1,0,1,0,1,0,1,0)]
Gamma=[]
for j in range(3):
 a=list(v[base]);a[2+2*j]=-1
 b=lookup[tuple(a)]
 U=Ks[base];V=Ks[b]
 Gamma.append(coord(U[0]-V[0],U[1]-V[1],300))
for i,j in itertools.product(range(3),repeat=2):
 assert eq(plus(prod(Gamma[i],Gamma[j]),prod(Gamma[j],Gamma[i])),sc(one,2 if i==j else 0))
for g in allg6:assert eq(gvec(v[g]),coord(*Ks[g],300))
# Euclidean Clifford grade 2: negative cyclic products represent quaternion units.
Lq=[neg(prod(Gamma[(j+1)%3],Gamma[(j+2)%3])) for j in range(3)]
J0=prod(prod(Gamma[0],Gamma[1]),Gamma[2])
P0=norm(np.diag([1]*4+[-1]*4),O8)
assert eq(prod(J0,J0),neg(one))
assert eq(plus(prod(J0,P0),prod(P0,J0)),zero)
for j in range(3):
 assert eq(prod(Lq[j],Lq[j]),neg(one))
 assert eq(prod(Lq[j],Lq[(j+1)%3]),Lq[(j+2)%3])
 assert eq(prod(Lq[j],P0),prod(P0,Lq[j]))
 assert eq(prod(J0,Gamma[j]),prod(Gamma[j],J0))
 assert eq(prod(J0,Gamma[j]),neg(Lq[j]))
print('grade-2 commutators form a quaternion triple on each parity; grade-3 volume squares -I and exchanges parity')
# All H6 commutators equal the cross product bivector, checked in Q(phi).
def pm(a,b):
 x,y=a;z,t=b
 return x*z+y*t,x*t+y*z+y*t
def cross(u,w):
 out=[]
 for j in range(3):
  a,b=(j+1)%3,(j+2)%3
  out+=list(sub(pm(u[2+2*a:4+2*a],w[2+2*b:4+2*b]),pm(u[2+2*b:4+2*b],w[2+2*a:4+2*a])))
 return out # divided by 4
for g,h in itertools.product(allg6,repeat=2):
 A,Bb=gvec(v[g]),gvec(v[h])
 V=zero;cross0=cross(v[g],v[h])
 for j in range(3):V=plus(V,sc(Lq[j],-cross0[2*j],-cross0[2*j+1],4))
 assert eq(minus(prod(A,Bb),prod(Bb,A)),sc(V,2))
print('all 400 commutator pairs equal 2*J0*Gamma(Im(g) cross Im(h))')
# Spin representation from bivectors. It is distinct from signed-trivial
# native conjugation on edge variables. Its commuting complement is tested.
def qrep(x,units,conjugate=False):
 U=zero
 for j,Y0 in enumerate([one]+units):
  a,b=x[2*j:2*j+2]
  if conjugate:a,b=a+b,-b
  U=plus(U,sc(Y0,a,b,2))
 return U
U=[qrep(x,Lq) for x in v]
E8=[coord(A) for A in EA]
V=[prod(U[inv[g]],E8[g]) for g in range(120)]
for g in range(120):
 assert eq(prod(U[g],V[g]),E8[g])
 for Z in Gamma:assert eq(prod(V[g],Z),prod(Z,V[g]))
 assert eq(U[anti[g]],neg(U[g])) and eq(V[anti[g]],neg(V[g]))
 assert eq(prod(U[g],U[inv[g]]),one) and eq(prod(V[g],V[inv[g]]),one)
# Verify commuting unit representation and exact golden-conjugate coefficients.
qaxis=[lookup[tuple(2 if k==2*(j+1) else 0 for k in range(8))] for j in range(3)]
Rq=[V[g] for g in qaxis]
for j in range(3):
 assert eq(prod(Rq[j],Rq[j]),neg(one))
 assert eq(prod(Rq[j],Rq[(j+1)%3]),Rq[(j+2)%3])
 assert all(eq(prod(Rq[j],Z),prod(Z,Rq[j])) for Z in Lq)
for g in range(120):
 assert eq(V[g],qrep(v[g],Rq,True))
for g,h in itertools.product(range(120),repeat=2):
 assert eq(prod(U[g],U[h]),U[mul(g,h)])
 assert eq(prod(V[g],V[h]),V[mul(g,h)])
print('left and commuting right quaternion triples give two exact signed 2I representations')
print('all 120 native frame actions factor E(g)=U(g)*V(g), with V using golden-conjugate coefficients')
print('both factors send central -1 to -I; combined frame action sends it to +I')
print('28800 group multiplication checks; all exact')
print('PASS: higher-order Clifford holonomy and native/conjugate spinor factorization.')
