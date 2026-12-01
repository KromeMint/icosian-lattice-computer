#!/usr/bin/env python3
"""Unlabelled six-lane diamond bundles and C4 paired-graph duality.
Requires IAM_diamond_holonomy_verify.py, pure Python 3.
Exact golden arithmetic. No autonomous choice of initial phase is assumed.
A second observed reflected bundle is a conditional geometric seed.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_diamond_holonomy_verify import *
# One direction per each of six decagon axes.
groups=[[h for h in hs if axis[h]==j] for j in range(6)]
bundles=[frozenset(L) for L in itertools.product(*groups)]
C={L:tuple(M for M in masks if M<=L) for L in bundles}
assert Counter(map(len,C.values()))=={0:32,3:20,5:12}
active={L for L in bundles if C[L]}
print('64 transversals:',Counter(map(len,C.values())))
assert all(sum(L>=M for L in bundles)==4 for M in masks)
assert all(sorted(len(C[L]) for L in bundles if L>=M)==[3,3,5,5] for M in masks)
def central(M):
 return next((h,k) for h,k in itertools.combinations(M,2) if k in nat[h] and frozenset({h,k}|(nat[h]&nat[k]&set(hs)))==M)
def ref(M):
 h,k=central(M)
 r=[g for g in range(120) if conj(g,h)==k and conj(g,k)==h]
 assert len(r)==2 and r[0]==anti[r[1]]
 return r[0]
def on(g,L):return frozenset(conj(g,h) for h in L)
def sign(pair):
 a,b=pair;z=2*a+b
 if z*b>=0:return (z>0)-(z<0) or (b>0)-(b<0)
 return ((z>0)-(z<0))*((z*z>5*b*b)-(z*z<5*b*b))
def align(L,g):
 A=B=0
 for h in L:
  for k in range(2,8,2):
   u,w=v[h][k:k+2];x,y=v[g][k:k+2]
   A+=u*x+w*y;B+=u*y+w*x+w*y
 return A,B
gen={};st=Counter();duty=Counter();alignment=Counter()
for L in active:
 typ=len(C[L]);G=[g for g in range(60) if on(g,L)==L]
 assert len(G)==typ
 assert {on(g,C[L][0]) for g in G}==set(C[L])
 assert not any(all(on(g,M)==M for g in G) for M in C[L])
 pts={h for h in L if all(conj(g,h)==h for g in G)}
 sizes=[];left=set(L)
 while left:
  h=next(iter(left));O={conj(g,h) for g in G};sizes.append(len(O));left-=O
 st[typ,len(G),tuple(sorted(sizes)),len(pts)]+=1
 duty[typ,tuple(sorted(sum(h not in M for M in C[L]) for h in L))]+=1
 # Symmetry gives cycle, not initial phase; oriented centroid selects sense.
 candidates=[g for g in range(120) if on(g,L)==L and dot(e,g)==((2,0) if typ==3 else (0,2))]
 assert len(candidates)==2
 alignment[typ,tuple(sorted(align(L,g) for g in candidates))]+=1
 positive=[g for g in candidates if sign(align(L,g))>0]
 assert len(positive)==1
 gen[L]=positive[0]
 assert len({on(qpow(gen[L],k),C[L][0]) for k in range(typ)})==typ
assert st=={(3,3,(3,3),0):20,(5,5,(1,5),1):12}
assert duty=={(3,(0,0,0,2,2,2)):20,(5,(0,2,2,2,2,2)):12}
assert all(gen[on(g,L)]==conj(g,gen[L]) for L in active for g in range(120))
print('stabilizer and direction orbit census',st)
print('residue duty counts per lane',duty)
print('centroid-aligned generator signs',alignment)
# Unlabelled interior slice pairing: use only carrier adjacency, not addresses
# or route tags. Endpoints are excluded because all six lanes meet there.
matches=Counter()
for mode,stride,rows in [('native',1,nat),('shadow',3,sha)]:
 for L in active:
  for p in range(120):
   for k in range(1,4):
    X={mul(p,qpow(h,k*stride)) for h in L};Y={mul(p,qpow(h,(k+1)*stride)) for h in L}
    assert len(X)==len(Y)==6
    assert all(len(rows[x]&Y)==1 for x in X) and all(len(rows[y]&X)==1 for y in Y)
    matches[mode]+=1
print('unlabelled unique six-lane matching for all sources',matches)
assert matches=={'native':11520,'shadow':11520}
# Reflection identifies the four common arithmetic directions and changes
# only the signs of the two unselected directed axes.
edges=defaultdict(set);labels={};cases=Counter()
for L in active:
 for M in C[L]:
  r=ref(M);R=L-M
  assert len(R)==2 and on(r,M)==M
  K=on(r,L)
  assert K==M|{inv[h] for h in R}
  assert L&K==M and K!=L and len(C[L])==len(C[K])
  assert tuple(N for N in masks if N<=L&K)==(M,)
  E=frozenset([L,K])
  assert E not in labels or labels[E]==M
  labels[E]=M;edges[L].add(K);cases[len(C[L])]+=1
assert len(labels)==60 and cases=={3:60,5:60}
print('C4-reflected paired bundle cases',cases,'unique edges',len(labels))
# Exact graph embedding: oriented stabilizer generators of H6 and H5 are
# the 20 dodecahedral and 12 icosahedral vertices respectively, in a
# constant-real-part slice of the 600-cell.
for typ in (3,5):
 V={L for L in active if len(C[L])==typ};assert len(V)==(20 if typ==3 else 12)
 scalar=(2,0) if typ==3 else (0,2)
 assert set(gen[L] for L in V)=={g for g in range(120) if dot(e,g)==scalar}
 assert len({gen[L] for L in V})==len(V)
 assert all(len(edges[L])==typ and edges[L]<=V for L in V)
 assert all((K in edges[L])==(dot(gen[L],gen[K])==(0,2)) for L in V for K in V if L!=K)
 profiles=Counter()
 for L in V:
  dist={L:0};Q=[L]
  for u in Q:
   for w in edges[u]:
    if w not in dist:dist[w]=dist[u]+1;Q.append(w)
  assert len(dist)==len(V)
  profiles[tuple(Counter(dist.values())[i] for i in range(max(dist.values())+1))]+=1
 assert profiles==({(1,3,6,6,3,1):20} if typ==3 else {(1,5,5,1):12})
 E={pair:M for pair,M in labels.items() if next(iter(pair)) in V}
 assert len(E)==30 and set(E.values())==masks
 print('H'+str(2*typ)+' bundle graph:',len(V),'vertices',len(E),'edges',profiles)
 for pair,M in E.items():
  L,K=tuple(pair);h,k=central(M)
  if typ==5:
   assert {gen[L],gen[K]}=={h,k}
  else:
   A={x for x in L if all(x in N for N in C[L])}
   B={x for x in K if all(x in N for N in C[K])}
   assert len(A)==len(B)==3 and A|B==M and A&B=={h,k}
   assert all(dot(x,y)==(0,2) for U in [A,B] for x,y in itertools.combinations(U,2))
print('Both graphs carry the same 30 masks: H5 graph edge is central icosahedral edge; H6 graph edge connects its two incident faces.')
print('PASS: unlabelled matching, single-bundle symmetry obstruction, C4-paired relational phase selection and exact dual polyhedral incidence.')
