#!/usr/bin/env python3
"""Four H6 centralizer families, native H30 action and cubic response.
Requires IAM_dual_carrier_factor_holonomy_verify.py.
Uses exact Q(phi) arithmetic; balanced projectors are a diagnostic.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_dual_carrier_factor_holonomy_verify import *
H6s=sorted((h for h in groups if len(h)==6),key=lambda h:sorted(h))
# Choose one of two coherent tetrahedral orientations.
gens=[min(x for x in h if x[:2]==(2,0)) for h in H6s]
def imag(x):return (0,0)+x[2:]
axes=[imag(x) for x in gens]
orient=next(s for s in product((1,-1),repeat=4)
 if s[0]==1 and all(scale2(dq(axes[i],axes[j]),s[i]*s[j])==(-4,0) for i,j in itertools.combinations(range(4),2)))
axes=[scale2(x,s) for x,s in zip(axes,orient)]
assert all(dq(x,x)==(12,0) for x in axes)
assert tuple(map(sum,zip(*axes)))==(0,)*8
assert cov(axes)==[[(16 if i==j else 0,0) for j in range(3)] for i in range(3)]
print('Coherently oriented H6 axes form a regular tetrahedron: squared norms 3/4, off-diagonal dot -1/4, sum zero.')
# Each numerator matrix Q_i = (12 I - x*x^T)/24 (x scaled by four).
Qm=[[[minus2((12 if i==j else 0,0),outpair(x,x)[i][j]) for j in range(3)] for i in range(3)] for x in axes]
def mm(a,b):
 return [[pmsum(pm(a[i][k],b[k][j]) for k in range(3)) for j in range(3)] for i in range(3)]
def mt(a):return pmsum(a[i][i] for i in range(3))
def md(a,b):return [[minus2(a[i][j],b[i][j]) for j in range(3)] for i in range(3)]
def fn(a):return pmsum(pm(t,t) for row in a for t in row)
assert all(pmsum(q[i][j] for q in Qm)==(32 if i==j else 0,0) for i,j in product(range(3),repeat=2))
for i,j in itertools.permutations(range(4),2):
 assert mt(mm(Qm[i],Qm[j]))==(160,0)
 assert fn(md(mm(Qm[i],Qm[j]),mm(Qm[j],Qm[i])))==(4096,0)
skew=Counter()
for i,j,k in itertools.permutations(range(4),3):
 a=mm(mm(Qm[i],Qm[j]),Qm[k]);b=mm(mm(Qm[k],Qm[j]),Qm[i])
 assert mt(a)==(640,0)
 assert a!=b
 skew[fn(md(a,b))]+=1
print('Four balanced H6 plane projectors sum to (4/3)I.')
print('Distinct pairs: trace(Qi Qj)=5/18; squared Frobenius commutator norm=1/81.')
print('Distinct triples: trace(Qi Qj Qk)=5/108; nonzero reversal-skew numerator norm census (denominator 24^6):',skew)
# Grade-three alternating product of response matrices.
def alt3(Gs):
 Z=zero
 for perm in itertools.permutations(range(3)):
  parity=(-1)**sum(perm[i]>perm[j] for i,j in itertools.combinations(range(3),2))
  Z=plus(Z,sc(prod(prod(Gs[perm[0]],Gs[perm[1]]),Gs[perm[2]]),parity))
 return sc(Z,1,0,6)
def gm(x):return gvec(tuple(a//2 for a in x))
for i,j,k in itertools.combinations(range(4),3):
 Z=alt3([gm(axes[t]) for t in (i,j,k)])
 assert eq(Z,sc(J0,1,0,2)) or eq(Z,sc(J0,-1,0,2))
print('Each distinct triple of oriented H6 axes has grade-three volume +/-J0/2.')
# Golden H10 triangular face maps attached to the eight H6 generators.
cubic=Counter()
for h in H6s:
 for x in h:
  if x[:2]!=(2,0):continue
  g=lookup[tuple(a//2 for a in x)]
  face=sorted(nat[e]&nat[g]);assert len(face)==3
  K0=alt3([gvec(v[t]) for t in face])
  K1=alt3([gvec(v[qpow(t,3)]) for t in face])
  assert not eq(K0,zero) and eq(K1,sc(K0,1,2)) # phi^3=1+2phi
  # Coefficient from K0*(-J0), which is scalar.
  a,b,d=prod(K0,neg(J0))
  assert np.array_equal(a,a[0,0]*I8) and np.array_equal(b,b[0,0]*I8)
  cubic[(int(a[0,0]),int(b[0,0]),d)]+=1
print('Eight H6 face triples: shadow/native grade-three volume ratio phi^3; signed native coefficient census:',cubic)
# Test actual ROM H30 permutation, not an assumed coordinate rotation.
hp=[]
for h in H6s:
 ids={lookup[tuple(a//2 for a in x)] for x in h}
 hp.append(frozenset(frozenset(mul(g,j) for j in ids) for g in range(120)))
for p in hp:assert len(p)==20
def step(p,k):return frozenset(frozenset(power(rom['tick'],x,k) for x in c) for c in p)
perm=[hp.index(step(p,1)) for p in hp]
fixed=[i for i,j in enumerate(perm) if i==j];assert len(fixed)==1
assert all(perm[perm[perm[i]]]==i for i in range(4))
for i,p in enumerate(hp):
 foot=Counter(tuple(sorted(Counter(member['tick'][x][0] for x in c).values())) for c in p)
 assert foot==({(6,):20} if i in fixed else {(2,2,2):20})
 if i not in fixed:
  assert Counter(tuple(sorted(set(range(4))-{member['tick'][x][0] for x in c})) for c in p)=={(j,):5 for j in range(4)}
 for k in range(30):
  j=i
  for t in range(k):j=perm[j]
  assert step(p,k)==hp[j]
print('Actual H30 tick acts on four H6 coset partitions by permutation:',perm,'fixed:',fixed)
print('One aligned family has 20 within-clock fibers; three cycling families each have 20 fibers with 2+2+2 footprint, omitting each clock five times.')
p=hp[fixed[0]]
assert all({power(rom['tick'],x,5) for x in c}==set(c) for c in p)
assert all(len({power(rom['tick'],x,5*k) for k in range(6)})==6 for c in p for x in c)
print('Tick^5 advances a six-cycle on each aligned H6 fiber; partition label return for nonaligned families is tick^3.')
print('PASS: tetrahedral H6 coupling, cubic response, and H30 incidence.')
