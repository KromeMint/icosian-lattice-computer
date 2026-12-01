from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_Clifford_second_order_holonomy_verify import *
 from IAM_golden_H6_bridge_holonomy_verify import rawmul,rawbar
from fractions import Fraction as Fr
# Explicit exact verification only; no numerical matching used.
def center_set():
 tets=[]
 for a in range(120):
  for b in nat[a]:
   if b<=a:continue
   for c in nat[a]&nat[b]:
    if c<=b:continue
    for d in nat[a]&nat[b]&nat[c]:
     if d>c:tets.append((a,b,c,d))
 assert len(tets)==600
 centers=[tuple(sum(v[a][i] for a in t) for i in range(8)) for t in tets];c0=centers[0]
 def centerkey(c):
  w=rawmul(c,rawbar(c0));out=[]
  for a,b in zip(w[::2],w[1::2]):
   x,y=pm((a,b),(5,-3));out.extend((Fr(x,4),Fr(y,4)))
  return tuple(out)
 return {centerkey(c) for c in centers}
def orbit_set(s):
 G0=X.T@X;z=(G@X.T@next(iter(Vall[s].values())))//30
 E0=[(z,np.zeros(8,dtype=int),1)]+[(a@z,b@z,d) for a,b,d in Lq]
 S0=set()
 for x in Vall[s].values():
  q=(G@X.T@x)//30
  for a,b,d in U:
   V0=(a@q,b@q,d);out=[]
   for a1,b1,d1 in E0:
    a2,b2,d2=V0
    out.extend((Fr(int(a1@G0@a2+b1@G0@b2),24*d1*d2),Fr(int(a1@G0@b2+b1@G0@a2+b1@G0@b2),24*d1*d2)))
   S0.add(tuple(out))
 return S0

# The 3x3 rotation on imaginary coordinates (all entries divided by 2).
R=[[(1,0),(0,-1),(1,-1)],[(0,1),(-1,1),(1,0)],[(1,-1),(-1,0),(0,1)]]
def pairadd(u,v):return (u[0]+v[0],u[1]+v[1])
def pmsum(L):
 x=(0,0)
 for y in L:x=pairadd(x,y)
 return x
for i,j in itertools.product(range(3),repeat=2):
 assert pmsum(pm(R[k][i],R[k][j]) for k in range(3))==(4 if i==j else 0,0)
def rotate(x):
 out=list(x[:2])
 for row in R:
  a,b=pmsum(pm(r,x[2+2*i:4+2*i]) for i,r in enumerate(row))
  out.extend((a/2,b/2))
 return tuple(out)
C0=center_set()
for s in (1,-1):
 S0=orbit_set(s)
 assert len(S0)==600 and {rotate(x) for x in S0}==C0
print('600 normalized original tetrahedral centers = rotated residual orbit set in both parities, exact Q(phi)')
# Full signed action cardinality and orbit dot identities.
def key(U):
 a,b,d=U;return tuple(a.ravel()),tuple(b.ravel()),d
assert len({key(prod(a,b)) for a in U for b in V})==7200
G0=X.T@X
for s in (1,-1):
 for x in Vall[s].values():
  z=(G@X.T@x)//30
  assert np.array_equal(X@z,x)
  for g,(a,b,d) in enumerate(U):
   assert int(z@G0@(a@z))*2==d*24*v[g][0]
   assert int(z@G0@(b@z))*2==d*24*v[g][1]
   # U preserves the exact Gram, independent of seed.
   assert np.array_equal(a.T@G0@a+b.T@G0@b,d*d*G0)
   assert not np.any(a.T@G0@b+b.T@G0@a+b.T@G0@b)
print('7200 combined actions; each parity comprises 5 disjoint regular 600-cell orbits (600 total)')
print('PASS: exact dual 120-cell carrier reconstruction in both 4D parity residuals.')
