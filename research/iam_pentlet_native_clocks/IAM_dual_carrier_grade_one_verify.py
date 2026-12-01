#!/usr/bin/env python3
"""Exact grade-one/three carrier incidence and perpendicularity census.
Depends on IAM_H24_dual_carrier_verify.py and the earlier certificates.
All quaternion and matrix tests use exact golden limbs, not a projection.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_H24_dual_carrier_verify import *
from collections import Counter

def dp(x,y):
 return pmsum(pm(x[i:i+2],y[i:i+2]) for i in range(0,8,2))
def exact4(x):
 assert all((4*a).denominator==1 for a in x)
 return tuple(int(4*a) for a in x)

# The volume element intertwines both spin factors and exchanges all seed lines.
for A in U+V:
 assert eq(prod(J0,A),prod(A,J0))
ja,jb,jd=J0
for q,x in Vall[1].items():
 z=(G@X.T@x)//30
 w=(G@X.T@Vall[-1][q])//30
 assert np.array_equal(ja@z,-jd*w) and not np.any(jb@z)
print('J0 maps all five + H24 seeds to minus the corresponding - seeds; J0^2=-I.')

# Metric symmetry of the Clifford generators in their original edge Gram.
for a,b,d in Gamma:
 assert np.array_equal(G0@a,a.T@G0) and np.array_equal(G0@b,b.T@G0)
for g in range(120):
 assert eq(gvec(v[g]),prod(J0,sc(minus(U[g],U[inv[g]]),1,0,2)))
 assert eq(plus(U[g],U[inv[g]]),sc(one,v[g][0],v[g][1]))
pure=[g for g in range(120) if v[g][:2]==(0,0)]
assert len(pure)==30
for g in pure:
 assert eq(gvec(v[g]),prod(J0,U[g]))
 assert eq(prod(gvec(v[g]),gvec(v[g])),one)
print('All 120 grade-one maps are J0 times half the inverse-pair difference; 30 pure unit maps exchange full carriers.')

# Identify the complete perpendicular section relative to one vertex.
S=orbit_set(1)
assert S==orbit_set(-1)
N={tuple(Fr(a,2) for a in v[g]) for g in pure}
P={x for x in S if x[:2]==(0,0)}
assert len(P)==54 and N<=P
F=P-N
assert len(F)==24
assert all(dp(x,x)==(1,0) for x in P)
adj={x:{y for y in P if dp(x,y)==(0,0)} for x in P}
assert all(len(adj[x])==4 for x in P)
assert not any(adj[x]&F for x in N)
def components(A):
 todo=set(A);out=[]
 while todo:
  c={min(todo)};front=set(c)
  while front:
   front=set.union(*(adj[x] for x in front))-c
   c|=front
  todo-=c;out.append(c)
 return out
for A in (N,F):
 cc=components(A)
 assert len(cc)==len(A)//6 and all(len(c)==6 for c in cc)
 print('perpendicular graph component sizes',len(A),Counter(map(len,cc)))
 for c in cc:
  if len(c)==6:
   assert all(adj[x]==c-{x,tuple(-a for a in x)} for x in c)
# Global left multiplication criterion: local pure direction need not
# act as a permutation of the full 120-cell. Exact integer products.
S4={exact4(x) for x in S};S8={tuple(2*a for a in x) for x in S4}
for name,A in [('native',N),('extra',F)]:
 census=Counter(sum(rawmul(exact4(x),y) in S8 for y in S4) for x in A)
 print(name,'left multiplication intersections with full 600-vertex carrier',sorted(census.items()))
 if name=='native':assert census=={600:30}
# Resolve the second population: commuting right spin orbit.
def frame_coords(z,A):
 a,b,d=A
 E0=[(z,np.zeros(8,dtype=int),1)]+[(a1@z,b1@z,d1) for a1,b1,d1 in Lq]
 a2,b2=a@z,b@z;out=[]
 for a1,b1,d1 in E0:
  out.extend((Fr(int(a1@G0@a2+b1@G0@b2),24*d1*d),Fr(int(a1@G0@b2+b1@G0@a2+b1@G0@b2),24*d1*d)))
 return tuple(out)
z=(G@X.T@next(iter(Vall[1].values())))//30
Rset={frame_coords(z,A) for A in V}
Lset={tuple(Fr(a,2) for a in q) for q in v}
assert len(Rset)==120 and Rset<=S and Lset<=S
RP={x for x in Rset if x[:2]==(0,0)}
assert len(RP)==30 and RP-N==F and len(RP&N)==6
assert RP&N in components(N)
C=Lset&Rset
assert len(C)==24
R4={exact4(x) for x in Rset};L4={exact4(x) for x in Lset}
R8={tuple(2*a for a in x) for x in R4}
assert all(rawmul(x,y) in R8 for x,y in itertools.product(R4,repeat=2))
H={g for g in range(120) if tuple(Fr(a,2) for a in v[g]) in C}
assert len(H)==24
assert all(mul(g,h) in H for g,h in itertools.product(H,repeat=2))
assert Counter(v[g][:2] for g in H)=={(2,0):1,(-2,0):1,(0,0):6,(1,0):8,(-1,0):8}
for x in RP:
 assert all(rawmul(y,exact4(x)) in S8 for y in S4)
for x in F:
 assert {y for y in S4 if rawmul(exact4(x),y) in S8}==R4
for x in N-RP:
 assert {y for y in S4 if rawmul(y,exact4(x)) in S8}==L4
print('Left and right 120-point quaternion groups intersect in 24 (binary tetrahedral subgroup).')
print('Their pure direction sets intersect in one octahedron (6); union is all 54.')
print('Four left-only frames and four right-only frames; common frame global on both sides.')
print('Opposite-side multiplication for each exclusive direction preserves exactly its own 120-point group orbit.')
# Chord directions on golden shells, not unit endpoints.
for h in hs:
 assert eq(gvec(v[qpow(h,3)]),sc(gvec(v[h]),0,1))
 assert eq(gvec(v[qpow(h,2)]),sc(gvec(v[h]),0,1))
def normsq(g):
 a,b=pmsum(pm(v[g][i:i+2],v[g][i:i+2]) for i in (2,4,6))
 return Fr(a,4),Fr(b,4)
assert {normsq(g) for g in allg6}=={(Fr(3,4),0)}
assert {normsq(h) for h in hs}=={(Fr(3,4),Fr(-1,4))}
assert {normsq(qpow(h,3)) for h in hs}=={(Fr(2,4),Fr(1,4))}
print('H6: 20 half-chord directions, radius^2=3/4. H10: 12, radius^2=(3-phi)/4.')
print('H5 / shadow H10: 12, radius^2=(2+phi)/4; exactly phi times native H10 vectors.')
print('PASS: dual carrier grade-one/three and perpendicular incidence.')
