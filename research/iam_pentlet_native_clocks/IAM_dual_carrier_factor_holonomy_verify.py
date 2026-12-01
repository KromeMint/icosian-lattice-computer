#!/usr/bin/env python3
"""Exact endpoint factorization holonomy and balanced second moments.
Requires IAM_dual_carrier_mixed_holonomy_verify.py.
Equal weighting of antipodal factor paths is a diagnostic, not a prescribed
physical frustration law or a temporal traversal convention.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_dual_carrier_mixed_holonomy_verify import *
from collections import defaultdict
fac=defaultdict(list)
for a,b in product(A,B):fac[mult(a,b)].append((a,b))
assert Counter(map(len,fac.values()))=={2:216,6:24}
I=(4,0,0,0,0,0,0,0)
def power4(h,n):
 r=I
 for i in range(n):r=mult(r,h)
 return r
def scale2(x,n):return tuple(n*t for t in x)
def minus2(x,y):return tuple(a-b for a,b in zip(x,y))
def outpair(x,y):return [[pm(x[i:i+2],y[j:j+2]) for j in (2,4,6)] for i in (2,4,6)]
def cov(X):
 return [[pmsum(outpair(x,x)[i][j] for x in X) for j in range(3)] for i in range(3)]
def checkcov(X,w):
 m=len(X);q=cov(X);n=dq(w,w);ww=outpair(w,w)
 assert pmsum(q[i][i] for i in range(3))==(16*m,0)
 assert all(dq(x,w)==(0,0) for x in X)
 if m==2:
  assert X[0]==negq(X[1])
  assert q==[[scale2(t,2) for t in row] for row in outpair(X[0],X[0])]
 else:
  # 2*|w|^2 sum(x_i x_j) = 16*m*(|w|^2 delta_ij - w_i w_j)
  for i,j in product(range(3),repeat=2):
   assert scale2(pm(n,q[i][j]),2)==scale2(minus2(n if i==j else (0,0),ww[i][j]),16*m)
 return q
groups=defaultdict(set);signed=Counter()
for p,F0 in fac.items():
 m=len(F0);w=(0,0)+p[2:]
 assert w!=(0,)*8
 assert set(F0)=={(negq(a),negq(b)) for a,b in F0}
 a0,b0=F0[0];H0={mult(bar(a0),a) for a,b in F0}
 assert len(H0)==m and H0<=L&R
 assert all(mult(h,k) in H0 for h,k in product(H0,repeat=2))
 assert all(mult(h,p)==mult(p,h) for h in H0)
 assert set(F0)=={(mult(a0,h),mult(bar(h),b0)) for h in H0}
 if m==2:assert H0=={I,negq(I)}
 else:
  hs0={h for h in H0 if h[:2]==(2,0)}
  assert len(hs0)==2
  assert all({power4(h,k) for k in range(6)}==H0 for h in hs0)
 groups[frozenset(H0)].add(p)
 for (a,b),(c,d0) in product(F0,repeat=2):
  h=mult(bar(a),c)
  assert h==mult(b,bar(d0)) and h in H0
  signed[m,dq(a,c)]+=1
 # Balance both signs of both legs together (keeps endpoint).
 for X in ([a for a,b in F0],[b for a,b in F0]):
  assert tuple(map(sum,zip(*X)))==(0,)*8
  checkcov(X,w)
 # Same-side skew/dot are exactly endpoint determined, not lost on averaging.
 assert all(minus2(mult(a,b),mult(b,a))==scale2(w,2) for a,b in F0)
 assert all(dq(a,b)==scale2(negq(p[:2]),4) for a,b in F0)
 # Equal average over all ordered factorizations: antisymmetric cross correlation.
 D=[[pmsum(pm(a[2+2*i:4+2*i],b[2+2*j:4+2*j]) for a,b in F0) for j in range(3)] for i in range(3)]
 for i in range(3):
  j,k=(i+1)%3,(i+2)%3
  assert minus2(D[j][k],D[k][j])==scale2(w[2+2*i:4+2*i],4*m)
print('All 240 factor sets are free transitive orbits of relative subgroups in shared H24.')
print('216 endpoints have exact relative C2, 24 have cyclic H6.')
print('Distinct subgroup / endpoint counts:',Counter((len(h),len(ps)) for h,ps in groups.items()))
print('All relative subgroups centralize the associated endpoint.')
for H0,ps in groups.items():
 if len(H0)==6:
  p=next(iter(ps))
  assert ps=={mult(p,h) for h in H0}=={mult(h,p) for h in H0}
  assert sum((ps<=a&b) for a,b in product(Lc,Rc))==1
  assert all(len((a&b)&fac.keys())==6 for a,b in product(Lc,Rc) if ps<=a&b)
print('Each exceptional 6-endpoint cell is one H6 coset along its common centralizer axis.')
print('Four distinct H6 subgroups occur, six endpoints per subgroup.')
print('Relative factor inner products (divide by 16):',sorted(signed.items()))
print('Equal paired-sign averaging: all first moments zero.')
print('Twofold: each leg covariance rank 1, eigenvalues (1,0,0).')
print('Sixfold: each leg covariance exactly half the projector perpendicular to Im(endpoint), eigenvalues (1/2,1/2,0).')
print('Both cases: antisymmetric cross correlation survives, precisely the endpoint imaginary part.')
print('PASS: factorization holonomy and balanced response.')
