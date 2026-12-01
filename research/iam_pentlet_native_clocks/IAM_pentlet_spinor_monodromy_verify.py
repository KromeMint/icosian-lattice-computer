#!/usr/bin/env python3
"""IAM pentlet spinor lift and exact clock monodromy audit, 2026-12-01.
Requires numpy and sympy. The exact canonical atlas limbs and ROM are embedded.
The oriented lexicographic reference rule is a proposed mathematical
phase selector, not a derived physical arrival-time or fifth-force law.
"""
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np, re
import sympy as sy
from sympy.polys.matrices import DomainMatrix
packed='ACCCCCCCCBBCDBCCCBBCBDCCCBDBCCBCCBDBCCDCCBCCBCDBCBCCBCBDCBCCDCDBCBCCDCBDCBBDCCBCCBBDCCDCCBDCDBCCCBDCBDCCBCCBCCDBBCCBCCBDBCBCBCBCBCBCBCDCBCBCDCBCBCBCDCDCBCDBCBCCBCDBCDCCBCCCDBCBBCCCDBCDBCCCBDCBBCCCBDCDBCBDCBCCBCBDCDCCBCDCBCBCBCDCBCDCBCDCDCBCBCDCDCDCBCCDCCDBBCCDCCBDDBCBBCCCDBCBDCCCDBBCCCCBDBBCCCCDDBCCCBBCDBCCCBDCDBCCCDBCDBCCCDDCDBDCCCCBDBDCCCCDDBCDBCCCDBCDDCCCCCACCCCCCCCBDBBCCCCBDBDCCCCBBDBCCCCBBDDCCCBCCBDBCCBCCBBDCCBCCDDBCCBCCDBDCCDBBCCBCCDBBCCDCCDBDCCBCCDBDCCDCCCCACCCCCCCCCACCCCCCCECCCCCECCCCCBDBCCBCCBDBCCDCCBDDCCBCCBDDCCDCCDCCBDBCCDCCBBDCCDCCDDBCCDCCDBDCCCDDBBCCCCDDBDCCCCDBDBCCCCDBDDCCCECCCCCBDCBBCCCBDCBDCCCBDBCCCCBBDBCCCCDBDCCCBBCBDCCCBDCBDCCCDBCBDCCCDDCBDDCCCCBBDDCCCCDBDCDBCCCBDCDDCCCDCCBCCDBDCCBCCBDDCBCBCBCDCBCBCDCDCBCDCBCDCBCDCDCDCDBCBCCDCDBCDCCDCCCDBCBDCCCDBCDDCCCBDCBDCCCBDCDDCBDCBCCDCBDCDCCDCDCBCBCDCDCBCDCDCDCDCBCDCDCDCDCDCCDCCDBDCCDCCBDCDBCDBCCCDBCBDCCCDDBCCBCCDDBCCDCCDCCBCDBCDCCBCBDCDCCDCDBCDCCDCBDCDBDCCBCCDBDCCDCCDDCDBCCCDDCBDCCECCCCCCC'
v=np.array([ord(c)-67 for c in packed]).reshape(120,4,2)
u,w=v[:,:,0],v[:,:,1]; a=u@u.T+w@w.T;b=u@w.T+w@u.T+w@w.T
A=((a==0)&(b==2)).astype(np.int64);O=((a==0)&(b==0)).astype(np.int64);I=np.eye(120,dtype=np.int64)
Q=O@(O+10*I)@(30*I-O);assert np.array_equal(Q@Q,2304*Q) and np.trace(Q)==25*2304
lookup={tuple(x.flatten()):i for i,x in enumerate(v)};e=lookup[(2,0,0,0,0,0,0,0)]
def mul(p,q):
 r=np.zeros((4,2),dtype=int)
 ix=[[0,1,2,3],[1,0,3,2],[2,3,0,1],[3,2,1,0]]
 sg=[[1,1,1,1],[1,-1,1,-1],[1,-1,-1,1],[1,1,-1,-1]]
 for i in range(4):
  for j in range(4):
   x,y=p[i];z,t=q[j];r[ix[i][j]]+=sg[i][j]*np.array([x*z+y*t,x*t+y*z+y*t])
 assert not np.any(r%2);return r//2
hs=list(np.flatnonzero(A[e]))
native=[]
for h in hs:
 p=[lookup[tuple(mul(x,v[h]).flatten())] for x in v];M=I[:,p];assert np.array_equal(M@Q,Q@M);native.append(M)
assert np.array_equal(sum(native),A) and not np.any(A@Q)
subs=set()
for M in native:subs.add(frozenset(np.argmax(np.linalg.matrix_power(M,k)[:,e]) for k in range(10)))
subs=sorted(subs,key=lambda x:sorted(x));assert len(subs)==6
orient=[]
for h in hs:
 hc=v[h].copy();hc[1:]*=-1;hi=lookup[tuple(hc.flatten())]
 def conj(x):return lookup[tuple(mul(mul(v[h],v[x]),v[hi]).flatten())]
 p=[subs.index(frozenset(conj(x) for x in H)) for H in subs]
 orient.append(np.eye(6,dtype=np.int64)[:,p].T)
B=np.vstack([np.eye(5,dtype=np.int64),-np.ones((1,5),dtype=np.int64)])
D=np.array([(M@B)[:5,:] for M in orient]);assert not np.any(D.sum(axis=0))
# RREF exact rational canonical row space, then integer basis.
def space(M):
 r,p=sy.Matrix(M.tolist()).rref()
 return tuple(tuple(x for x in row) for row in r.tolist() if any(row))
E=[np.zeros((5,5),dtype=np.int64)]
for mask in range(1,4096):
 bit=mask&-mask;E.append(E[mask^bit]+D[bit.bit_length()-1])
from functools import cmp_to_key
import json
rom=json.loads('{"g5": [118, 86, 105, 106, 103, 104, 100, 117, 115, 116, 113, 114, 119, 74, 72, 73, 68, 85, 83, 69, 101, 84, 81, 102, 97, 82, 111, 98, 94, 112, 109, 110, 108, 44, 70, 71, 64, 65, 61, 99, 95, 96, 91, 92, 107, 31, 32, 29, 43, 41, 30, 26, 66, 62, 42, 39, 67, 59, 40, 63, 56, 79, 60, 52, 80, 77, 57, 53, 93, 89, 78, 76, 90, 87, 88, 12, 27, 28, 23, 24, 20, 58, 54, 55, 48, 49, 75, 11, 9, 10, 7, 25, 21, 8, 37, 22, 17, 38, 35, 18, 50, 36, 34, 51, 46, 47, 45, 0, 5, 6, 3, 4, 2, 19, 15, 16, 13, 14, 33, 1], "g6": [32, 10, 12, 11, 30, 28, 42, 31, 44, 43, 73, 71, 74, 0, 8, 6, 24, 9, 26, 22, 29, 25, 65, 27, 69, 63, 72, 67, 84, 70, 86, 85, 106, 4, 7, 5, 40, 38, 60, 41, 68, 66, 104, 102, 105, 2, 1, 18, 3, 20, 16, 36, 23, 39, 19, 57, 21, 61, 55, 37, 82, 64, 58, 98, 62, 100, 80, 96, 83, 103, 99, 116, 101, 118, 117, 14, 17, 15, 53, 51, 78, 59, 81, 79, 114, 112, 115, 13, 34, 33, 49, 35, 52, 47, 56, 50, 92, 54, 94, 90, 97, 93, 110, 95, 113, 111, 119, 45, 48, 46, 76, 75, 88, 77, 91, 89, 108, 107, 109, 87], "tick": [108, 114, 113, 119, 94, 110, 92, 109, 91, 107, 76, 88, 87, 118, 100, 116, 82, 115, 81, 98, 97, 112, 53, 111, 52, 78, 77, 90, 49, 89, 48, 75, 45, 104, 103, 117, 61, 96, 57, 95, 56, 93, 34, 47, 46, 86, 106, 69, 105, 68, 84, 65, 83, 64, 102, 40, 101, 39, 60, 99, 20, 59, 80, 18, 79, 17, 55, 36, 54, 35, 51, 14, 50, 13, 33, 73, 72, 85, 26, 63, 24, 62, 23, 58, 2, 16, 15, 74, 44, 71, 30, 70, 29, 42, 41, 67, 8, 66, 7, 22, 21, 38, 4, 37, 3, 19, 1, 32, 31, 43, 12, 28, 10, 27, 9, 25, 0, 6, 5, 11]}')
def qmul(i,j):return lookup[tuple(mul(v[i],v[j]).flatten())]
def inv(i):
 x=v[i].copy();x[1:]*=-1;return lookup[tuple(x.flatten())]
g5,g6=rom['g5'][e],rom['g6'][e]
print('identity',e+1,'g5',g5+1,'g6',g6+1)
for key,g in [('g5',g5),('g6',g6)]:print(key,'left',all(qmul(g,i)==rom[key][i] for i in range(120)),'right',all(qmul(i,g)==rom[key][i] for i in range(120)))
print('C equals g5 q g6?',all(qmul(qmul(g5,i),g6)==rom['tick'][i] for i in range(120)))
def conj(h,i):return qmul(qmul(h,i),inv(h))
def orbits(h):
 unseen=set(hs);out=[]
 while unseen:
  i=min(unseen);o=[i];j=conj(h,i)
  while j!=i:o.append(j);j=conj(h,j)
  unseen-=set(o);out.append(o)
 return out
print('g5 direction orbits',[[int(x)+1 for x in o] for o in orbits(g5)])
print('g6 inverse direction orbits',[[int(x)+1 for x in o] for o in orbits(inv(g6))])
def mask(nodes):return sum(1<<hs.index(h) for h in nodes)
def det_int(M):return int(sy.Matrix(M.tolist()).det())
def rank(M):return len(space(M))
def metrics(ms):
 g=[E[m] for m in ms];ranks=tuple(rank(X) for X in g);joint=rank(np.vstack(g));z=sy.Symbol('z')
 if max(ranks)==5:regular=True
 else:regular=any(det_int(g[0]-t*g[2]) for t in (1,2,3))
 return ranks,joint,regular
# 5-cycle stabilizer: 2 poles + 5+5 orientation rings
five=orbits(g5);pol=[o[0] for o in five if len(o)==1];rings=[o for o in five if len(o)==5]
for groups in [(pol,*rings),(rings[0],pol,rings[1]),(rings[0],rings[1],pol)]:
 ms=list(map(mask,groups));print('5-axis schedule',[[int(i)+1 for i in o] for o in groups],metrics(ms))
# exact sign on golden pair a+b phi
def signpair(a,b):
 x=2*int(a)+int(b);y=int(b)
 if x==0:return (y>0)-(y<0)
 if y==0:return (x>0)-(x<0)
 if x*y>0:return (x>0)-(x<0)
 return ((x>0)-(x<0))*((x*x>5*y*y)-(x*x<5*y*y))
def cmpdot(h,i,j):return signpair(a[h,i]-a[h,j],b[h,i]-b[h,j])
def max_seed(h,o):
 maxima=[i for i in o if all(cmpdot(h,i,j)>=0 for j in o)]
 return maxima[0] if len(maxima)==1 else None
def phases(h,anchor):
 os=orbits(h);seeds=[max_seed(anchor,o) for o in os]
 if any(i is None for i in seeds):return None
 return [seeds,[conj(h,i) for i in seeds],[conj(h,conj(h,i)) for i in seeds]]
G=phases(inv(g6),g5);print('actual H30 relative direction phase schedule via g5 anchor',None if G is None else [[int(i)+1 for i in o] for o in G],None if G is None else metrics(list(map(mask,G))))
# all 3^4 transversal choices for each g6 axis, compare all anchor-based schedules.
import itertools
os=orbits(inv(g6));counts=Counter()
for seeds in itertools.product(*os):
 groups=[seeds,[conj(inv(g6),i) for i in seeds],[conj(inv(g6),conj(inv(g6),i)) for i in seeds]]
 counts[metrics(list(map(mask,groups)))]+=1
print('actual g6 all 81 equivariant phase assignments',counts)
# all g5/g6 compatible orders, no phase anchors external
h5=list(np.flatnonzero((a[e]==0)&(b[e]==-2)));h6=list(np.flatnonzero((a[e]==2)&(b[e]==0)))
counts=Counter();bydot=Counter();ex={}
for x,y in itertools.product(h5,h6):
 G=phases(inv(y),x)
 k=(int(a[x,y]),int(b[x,y]))
 if G is None:counts['tied']+=1;bydot[(k,'tied')]+=1;continue
 t=metrics(list(map(mask,G)));counts[t]+=1;bydot[(k,t)]+=1;ex.setdefault(t,(x+1,y+1,[[int(i)+1 for i in o] for o in G]))
print('all H5/H6 anchor choices',len(h5)*len(h6),counts)
print('by arm dot',bydot,'examples',ex)
def cmpword(anchor,h,i,j):
 for _ in range(3):
  c=cmpdot(anchor,i,j)
  if c:return c
  i=conj(h,i);j=conj(h,j)
 return 0
def anchored(h,anchor):
 os=orbits(h);seeds=[]
 for o in os:
  choices=sorted(o,key=cmp_to_key(lambda i,j:cmpword(anchor,h,i,j)),reverse=True)
  if cmpword(anchor,h,choices[0],choices[1])==0:return None
  seeds.append(choices[0])
 return [seeds,[conj(h,i) for i in seeds],[conj(h,conj(h,i)) for i in seeds]]
G=anchored(inv(g6),g5);print('\nlex oriented g5/g6 schedule',[[int(i)+1 for i in o] for o in G],metrics(list(map(mask,G))))
print('dot orbits',[[ (int(a[g5,i]),int(b[g5,i])) for i in o] for o in orbits(inv(g6))])
counts=Counter();bydot=Counter()
for x,y in itertools.product(h5,h6):
 G=anchored(inv(y),x)
 k=(int(a[x,y]),int(b[x,y]))
 if G is None:counts['tied']+=1;continue
 t=metrics(list(map(mask,G)));counts[t]+=1;bydot[(k,t)]+=1
print('all 240 oriented anchor schedules',counts,'by dot',bydot)
# Determine direction group movement under actual C; C(qh)=C(q)*g6^-1 h g6
for i in range(120):
 for h in hs:assert rom['tick'][qmul(i,h)]==qmul(rom['tick'][i],conj(inv(g6),h))
print('actual clock direction covariance checked all 1440 directed edges')
print('\nANCHORED OPERATOR EXACT CERTIFICATES')
G=anchored(inv(g6),g5);ms=list(map(mask,G));z=sy.Symbol('z')
print('phase matrices determinants', [det_int(E[m]) for m in ms])
print('phase matrix characteristic polynomials',[sy.factor(sy.Matrix(E[m].tolist()).charpoly().as_expr()) for m in ms])
print('phase pencil determinant',sy.factor((sy.Matrix(E[ms[0]].tolist())-z*sy.Matrix(E[ms[2]].tolist())).det()))
# actual 120 address verification rank and inverse via char poly
for m in ms:
 X=sum((native[i] for i in range(12) if m>>i&1),np.zeros_like(I))
 assert DomainMatrix.from_Matrix(sy.Matrix((X@Q).tolist())).rank()==25
 cs=[int(x) for x in sy.Matrix(E[m].tolist()).charpoly().all_coeffs()]
 J=I.copy()
 for c in cs[1:-1]:J=X@J+c*I
 assert np.array_equal(X@J@Q,-cs[-1]*Q)
 print('full 120 inverse numerator coeffs',cs[:-1],'denominator',-cs[-1])
counts=Counter();detset=Counter()
for x,y in itertools.product(h5,h6):
 G=anchored(inv(y),x);ms=list(map(mask,G))
 detset[tuple(det_int(E[m]) for m in ms)]+=1
print('all 240 det sets',detset)
print('5-arm pole/ring charpoly',[sy.factor(sy.Matrix(E[mask(o)].tolist()).charpoly().as_expr()) for o in [pol,*rings]])
# compare reversal-invariant assignments
os=orbits(inv(g6))
for seeds in itertools.product(*os):
 groups=[list(seeds),[conj(inv(g6),i) for i in seeds],[conj(inv(g6),conj(inv(g6),i)) for i in seeds]]
 if all(set(inv(i) for i in group)==set(group) for group in groups):
  counts[metrics(list(map(mask,groups)))]+=1
print('inversion-symmetric transversal schedules',counts)
P=[E[m] for m in ms] # ms overwritten above; reset actual
ms=list(map(mask,anchored(inv(g6),g5)));P=[E[m] for m in ms]
print('E0-E2 rank (5D)',rank(P[0]-P[2]))
for i in range(3):
 for j in range(i+1,3): print('phase commutator rank',i,j,rank(P[i]@P[j]-P[j]@P[i]))
print('phase 3-step word charpoly',sy.factor(sy.Matrix((P[2]@P[1]@P[0]).tolist()).charpoly().as_expr()))
print('phase inverse-order word charpoly',sy.factor(sy.Matrix((P[0]@P[1]@P[2]).tolist()).charpoly().as_expr()))
print('all 240 actual 3-phase rule commutator profile')
from sympy.matrices.normalforms import smith_normal_form
p=sy.Matrix(P[0].tolist())-z*sy.Matrix(P[2].tolist())
print('matrix pencil Smith normal form',smith_normal_form(p,domain=sy.QQ.poly_ring(z)))
# Verify the same inverse polynomial across all anchored schedules.
for x,y in itertools.product(h5,h6):
 P=[E[mask(o)] for o in anchored(inv(y),x)]
 for X in P:
  ident=np.eye(5,dtype=np.int64)
  X2=X@X
  assert np.array_equal(X@(X2@X2+5*X2-8*X+9*ident),4*ident)
print('PASS same inverse polynomial across all 720 phase operators')
P=[E[mask(o)] for o in anchored(inv(g6),g5)]
print('forward/reverse three-phase word difference rank',rank(P[2]@P[1]@P[0]-P[0]@P[1]@P[2]))

from functools import lru_cache
qmul=lru_cache(None)(qmul);inv=lru_cache(None)(inv);conj=lru_cache(None)(conj)
def rho(g):
 p=[subs.index(frozenset(conj(g,x) for x in H)) for H in subs]
 return np.eye(6,dtype=np.int64)[:,p]
M=np.array([rho(g) for g in range(120)])
masks=set()
for x,y in itertools.product(h5,h6):masks.update(map(mask,anchored(inv(y),x)))
I6=np.eye(6,dtype=np.int64)
def action(m):
 return sum((M[hs[i]].T for i in range(12) if m>>i&1),np.zeros((6,6),dtype=np.int64))
def rootmove(F,i,j):
 v=F[:,i]-F[:,j]
 if abs(v).sum()!=2:return None
 return (int(np.flatnonzero(v==1)[0]),int(np.flatnonzero(v==-1)[0]))
def bridge(m):
 F=action(m);moves=[(i,j,*q) for i in range(6) for j in range(i+1,6) if (q:=rootmove(F,i,j)) is not None]
 dom=set();mp={}
 for i,j,x,y in moves:
  dom|={i,j}
  if i in mp:assert mp[i]==x
  if j in mp:assert mp[j]==y
  mp[i]=x;mp[j]=y
 assert len(moves)==3 and len(dom)==3 and set(mp.values())==set(range(6))-dom
 return frozenset(dom),tuple(sorted(mp.items()))
bridges={m:bridge(m) for m in masks}
print('source triple count',len({t for t,b in bridges.values()}),'masks per source',Counter(Counter(t for t,b in bridges.values()).values()))
print('source vs dest triple overlap',len({t for t,b in bridges.values()} & {frozenset(range(6))-t for t,b in bridges.values()}))
# native H6 orbits on six D5 orientations: two 3-cycles
axes=defaultdict(set)
def orbits6(g):
 p=np.argmax(M[g],axis=0);seen=set();out=[]
 for i in range(6):
  if i in seen:continue
  o=[];j=i
  while j not in seen:seen.add(j);o.append(j);j=int(p[j])
  out.append(frozenset(o))
 return frozenset(out)
for g in h6:axes[orbits6(g)].add(g)
print('H6 arm axes',len(axes),'counts',Counter(map(len,axes.values())))
print('source triple chooses one orbit per H6 axis?',all(len(set(ax)&{t for t,b in bridges.values()})==1 for ax in axes))
# classify perfect matching defined by bridge extending involutively
mat={m:frozenset(frozenset((i,j)) for i,j in b) for m,(t,b) in bridges.items()}
print('matching types',len(set(mat.values())),'masks per matching',Counter(Counter(mat.values()).values()))
print('all matchings',set(mat.values()))
# Q8 matching pairs from projective involution: fixed pair, three C4 subgroups grouped by Q8.
# each D5 subgroup normalizer includes 5 involutions; projective involution fixes exactly 2 orientations.
invol=[i for i in range(60) if a[e,i]==0 and b[e,i]==0]
assert len(invol)==15
fixed={i:frozenset(np.flatnonzero(np.diag(M[i]))) for i in invol}
# Q8 projected Klein-four subgroups, involutions commuting
q8=set()
for i in invol:
 cl=frozenset(j for j in invol if min(qmul(i,j),119-qmul(i,j))==min(qmul(j,i),119-qmul(j,i)))
 assert len(cl)==3;q8.add(cl)
qm={frozenset(fixed[i] for i in c) for c in q8}
print('Q8 matchings',len(qm),'overlap with bridge matchings',len(qm&set(mat.values())))
# For each source triple see three bijections and permutations comparing them.
for t in sorted({t for t,b in bridges.values()},key=lambda x:sorted(x)):
 bs=[(m,b) for m,(x,b) in bridges.items() if t==x]
 print('source',sorted(i+1 for i in t),'maps',[(m,[(i+1,j+1) for i,j in b]) for m,b in sorted(bs)])
# Determine stabilizer of each mask: projective involution fixes exactly 2 orientations; one edge in bridge matching?
canon=lambda i:min(i,119-i)
for m,(t,b) in bridges.items():
 stab=[g for g in range(60) if mask([conj(g,hs[i]) for i in range(12) if m>>i&1])==m]
 assert len(stab)==2
 fix=fixed[stab[1]]
 assert fix in mat[m]
 assert len(fix&t)==1
print('mask stabilizer involution picks one matched pair crossing source and destination')
# Each four-mask is the union of two nearest-neighbor triangles of the native icosahedral vertex figure.
edge_to_mask={}
for i,h in enumerate(hs):
 for j,k in enumerate(hs):
  if i>=j or not A[h,k]:continue
  mates=[v0 for v0 in hs if A[h,v0] and A[k,v0]]
  assert len(mates)==2
  edge_to_mask[(h,k)]=mask([h,k]+mates)
print('native vertex-figure edges',len(edge_to_mask),'distinct 4-masks',len(set(edge_to_mask.values())),'equal anchored?',set(edge_to_mask.values())==masks)
for m in masks:
 verts0=[hs[i] for i in range(12) if m>>i&1]
 assert sorted(A[np.ix_(verts0,verts0)].sum(axis=1))==[2,2,3,3]
print('all masks are two triangular faces sewn along an edge')
# involution axis corresponding to edge midpoint half-turn? verify stabilizer exchanges endpoints and common neighbors.
for (h,k),m in edge_to_mask.items():
 st=[g for g in invol if conj(g,h)==k and conj(g,k)==h]
 assert len(st)==1
 print('example' if (h,k)==next(iter(edge_to_mask)) else '',end='')
print('\nunique C4 involution exchanges each central edge endpoints')
# Verify native matching selectors: D3-normalizer orbit partition T and its 3 reflections.
for m,(t,bridge) in bridges.items():
 ax=next(ax for ax in axes if t in ax)
 normal=[g for g in range(60) if frozenset(np.argmax(M[g],axis=0)[i] for i in t)==t]
 refl=[g for g in normal if g in invol]
 assert len(normal)==6 and len(refl)==3
 # each of the 3 bridges is stabilized by one reflection, uniquely
 stab=[g for g in refl if mask([conj(g,hs[i]) for i in range(12) if m>>i&1])==m]
 assert len(stab)==1
print('every source H6 split + one of three C4 reflections uniquely selects a bridge')
# A basis-free selector for which H6 orbit is the source: triple product sign
# of the three unoriented imaginary axes (independent of choosing signs).
axis_h=[next(h for h in hs if h in H) for H in subs]
goldA=v[:,:,0]@v[:,:,0].T+v[:,:,1]@v[:,:,1].T
goldB=v[:,:,0]@v[:,:,1].T+v[:,:,1]@v[:,:,0].T+v[:,:,1]@v[:,:,1].T
def axsign(i,j):
 h,k=axis_h[i],axis_h[j]
 return signpair(goldA[h,k]-1,goldB[h,k]-1)
def triple_sign(t):
 i,j,k=sorted(t);return axsign(i,j)*axsign(j,k)*axsign(k,i)
print('source triangle chirality signs',Counter(triple_sign(t) for t,b in bridges.values()))
print('complement triangle signs',Counter(triple_sign(frozenset(range(6))-t) for t,b in bridges.values()))
# Determine native central edge's axes relation to source/destination and fixed C4 pair.
for (h,k),m in list(edge_to_mask.items())[:5]:
 t,b=bridges[m];hi=next(i for i,H in enumerate(subs) if h in H);ki=next(i for i,H in enumerate(subs) if k in H)
 r=next(g for g in invol if conj(g,h)==k and conj(g,k)==h)
 print('edge',h+1,k+1,'axis endpoints',hi+1,ki+1,'source',sorted(x+1 for x in t),'reflection fixed pair',sorted(x+1 for x in fixed[r]))
# Need compare central edge's directional field and source-axis H6 arm.
print('edge orientation membership',Counter(sum(next(i for i,H in enumerate(subs) if x in H) in bridges[m][0] for x in (h,k)) for (h,k),m in edge_to_mask.items()))
# direct reconstruction of T using source-triple relation, candidate reflection identifies 2 antipodal edges
for t in {t for t,b in bridges.values()}:
 ax=next(ax for ax in axes if t in ax);g=next(iter(axes[ax]))
 # edge center vectors may align relative to g axis, report quaternion inner product to h6 element for two candidates.
 for r in [r for r in invol if frozenset(np.argmax(M[r],axis=0)[i] for i in t)==t]:
  choices=[(h,k,m) for (h,k),m in edge_to_mask.items() if conj(r,h)==k]
  assert len(choices)==2
  # each candidate source triple's sign is same, one matches t
  assert sum(bridges[m][0]==t for h,k,m in choices)==1
print('selected C4 gives exactly two opposite candidate edges, one has required H6 source triangle')
# Does source choice reduce to an actual oriented triple test, without inspecting F?
from itertools import permutations
def mul_pair(x,y):
 a,b=map(int,x);c,d=map(int,y);return (a*c+b*d,a*d+b*c+b*d)
def det_sign(h,k,l):
 X=v[[h,k,l],1:,:];s0=0;s1=0
 for p in permutations(range(3)):
  parity=(-1)**sum(p[i]>p[j] for i in range(3) for j in range(i+1,3))
  x=mul_pair(mul_pair(X[0,p[0]],X[1,p[1]]),X[2,p[2]])
  s0+=parity*x[0];s1+=parity*x[1]
 return signpair(s0,s1)
counts=Counter()
for (h,k),m in edge_to_mask.items():
 t,_=bridges[m]
 i,j=[next(i for i,H in enumerate(subs) if x in H) for x in (h,k)]
 candidates=[t0 for ax in axes for t0 in ax if i in t0 and j in t0 and triple_sign(t0)==-1]
 assert len(candidates)==2
 for t0 in candidates:
  q=next(iter(t0-{i,j}))
  l=axis_h[q]
  if signpair(goldA[h,l]-1,goldB[h,l]-1)<0:l=inv(l)
  assert signpair(goldA[h,l]-1,goldB[h,l]-1)>0
  assert signpair(goldA[k,l]-1,goldB[k,l]-1)<0
  sgn=det_sign(h,k,l)
  assert sgn!=0
  counts[(t0==t,sgn)]+=1
print('exact oriented triple selector sign counts',counts)
assert counts==Counter({(True,-1):30,(False,1):30})
# Predict bridge from intrinsic reflection and opposite cyclic propagation.
for m,(t,bb) in bridges.items():
 ax=next(ax for ax in axes if t in ax)
 g=next(iter(axes[ax]))
 normal=[r for r in invol if frozenset(np.argmax(M[r],axis=0)[i] for i in t)==t]
 r=next(r for r in normal if mask([conj(r,hs[i]) for i in range(12) if m>>i&1])==m)
 fi=next(iter(fixed[r]&t));fo=next(iter(fixed[r]-t))
 p=np.argmax(M[g],axis=0);pinv=np.argsort(p)
 F={fi:fo,int(p[fi]):int(pinv[fo]),int(p[p[fi]]):int(pinv[pinv[fo]])}
 assert dict(bb)==F,(t,bb,F)
print('all 30 bridges predicted exactly by fixed reflection pair and counterrotating H6 cycles')

from itertools import combinations, permutations
roots=list(permutations(range(6),2))
P={g:tuple(map(int,np.argmax(M[g],axis=0))) for g in range(60)}
def actroot(g,x):return tuple(P[g][i] for i in x)
def actmask(g,m):return mask([conj(g,hs[i]) for i in range(12) if m>>i&1])
routes={x:{m:rootmove(action(m),*x) for m in masks if set(x)<=bridges[m][0]} for x in roots}
assert all(len(d)==len(set(d.values()))==6 for d in routes.values())
def central(m):return next(frozenset(hk) for hk,mm in edge_to_mask.items() if m==mm)
centers={m:central(m) for m in masks}
ref={m:next(r for r in invol if frozenset(conj(r,h) for h in centers[m])==centers[m]) for m in masks}
stabs={x:[g for g in range(60) if actroot(g,x)==x] for x in roots}
print('root stabilizers',Counter(map(len,stabs.values())))
print('fixed available options by nonidentity stabilizer',Counter(sum(actmask(next(g for g in stabs[x] if g!=min(e,119-e)),m)==m for m in routes[x]) for x in roots))
print('incoming arc stabilizers',Counter(sum(actroot(g,y)==y for g in stabs[x]) for x in roots for y in routes[x].values()))
# test geometry-only continuation classes
def hist_for(fn):
 return Counter(tuple(sorted(Counter(fn(m,n,x,y,z) for n,z in routes[y].items()).items())) for x in roots for m,y in routes[x].items())
for name,fn in [
 ('mask overlap',lambda m,n,x,y,z:(m&n).bit_count()),
 ('edge intersection',lambda m,n,x,y,z:len(centers[m]&centers[n])),
 ('same C4',lambda m,n,x,y,z:ref[m]==ref[n]),
 ('same fixed anchor participation',lambda m,n,x,y,z:len(set(y)&fixed[ref[n]])),
 ('reflection pair overlap',lambda m,n,x,y,z:len(fixed[ref[m]]&fixed[ref[n]])),
 ('source triple overlap',lambda m,n,x,y,z:len(bridges[m][0]&bridges[n][0])),
 ('root continuation overlap with previous',lambda m,n,x,y,z:len(set(x)&set(z))),
 ('mask and edge overlap',lambda m,n,x,y,z:((m&n).bit_count(),len(centers[m]&centers[n]))),
 ('C4 and phase overlap',lambda m,n,x,y,z:(ref[m]==ref[n],(m&n).bit_count())),
]:
 print(name,hist_for(fn))
# Compare unique candidates with reversals and paths, if any.
for x in roots[:1]:
 for m,y in routes[x].items():
  print('prev',x,'current',y,'prev mask',m,'C4',ref[m], 'candidates',[(n,z,(m&n).bit_count(),len(centers[m]&centers[n]),ref[m]==ref[n]) for n,z in routes[y].items()])
# Candidate continuation: maximize shared phase support; if tied, preserve
# the incoming central-edge endpoint associated with the positive/negative previous root.
axisof={h:next(i for i,H in enumerate(subs) if h in H) for h in hs}
arcs=[(x,y) for x in roots for y in routes[x].values()]
arcmask={(x,y):m for x in roots for m,y in routes[x].items()}
candidates={}
tiehist=Counter()
for x,y in arcs:
 m=arcmask[x,y]
 best=max((m&n).bit_count() for n in routes[y])
 ns=[n for n in routes[y] if (m&n).bit_count()==best]
 candidates[x,y]=ns
 if len(ns)==2:
  ax=[tuple(axisof[h] for h in centers[m]&centers[n]) for n in ns]
  tiehist[(len(set(ax)),tuple(sorted(i in x for (i,) in ax)))]+=1
  assert set(ax)=={(x[0],),(x[1],)},(x,y,ax)
print('maximum overlap tie axis membership',tiehist)
def successor(x,y,pol):
 m=arcmask[x,y];ns=candidates[x,y]
 if len(ns)==2:
  ns=[n for n in ns if any(axisof[h]==x[pol] for h in centers[m]&centers[n])]
 assert len(ns)==1
 return y,routes[y][ns[0]]
def dynamics(pol):
 nxt={a:successor(*a,pol) for a in arcs}
 # equivariant under all projective conjugations
 for a,b in nxt.items():
  for g in range(60):
   assert nxt[tuple(actroot(g,x) for x in a)]==tuple(actroot(g,x) for x in b)
 indegree=Counter(nxt.values())
 # decompose functional graph into cycles, classify distances to cycle.
 cycles=set();depth=Counter();support=Counter()
 for a in arcs:
  path=[];p=a
  while p not in path:
   path.append(p);p=nxt[p]
  c=path[path.index(p):]
  cycles.add(frozenset(c));depth[path.index(p)]+=1
 for c in cycles:
  support[(len(c),len({x for x,y in c}),len({arcmask[x,y] for x,y in c}))]+=1
 print('polarity',pol,'indegree',Counter(indegree.get(a,0) for a in arcs),'cycles length/root/mask support',support,'depth',depth)
 return nxt
for pol in range(2):dynamics(pol)
# Classify incoming state by whether its central sewn edge contains
# the positive and/or negative source orientation.
def typearc(a):
 x,y=a;ax={axisof[h] for h in centers[arcmask[a]]}
 return tuple(i in ax for i in x)
types=sorted({typearc(a) for a in arcs})
print('native arc types',Counter(map(typearc,arcs)))
reps={t:next(a for a in arcs if typearc(a)==t) for t in types}
for t,a in reps.items():
 x,y=a;m=arcmask[a]
 print('arc type',t,'continuations',[(typearc((y,z)),(m&n).bit_count(),len(centers[m]&centers[n]),tuple(i in {axisof[h] for h in centers[m]&centers[n]} for i in x),len(set(fixed[ref[m]])&set(fixed[ref[n]]))) for n,z in routes[y].items()])
# Each arc type is a free transitive A5 orbit. The six choices for one
# representative extend equivariantly to the remaining 59 states.
def actarc(g,a):return tuple(actroot(g,x) for x in a)
extensions={}
for t,a in reps.items():
 for n,z in routes[a[1]].items():
  assert len({actarc(g,a) for g in range(60)})==60
  extensions[t,n]={actarc(g,a):actarc(g,(a[1],z)) for g in range(60)}
lossless=[]
for ns in itertools.product(*(list(routes[reps[t][1]]) for t in types)):
 f={a:b for t,n in zip(types,ns) for a,b in extensions[t,n].items()}
 if len(set(f.values()))!=180:continue
 # cycle decomposition
 unseen=set(arcs);cycles=Counter()
 while unseen:
  a=next(iter(unseen));b=a;length=0
  while True:
   unseen.remove(b);length+=1;b=f[b]
   if b==a:break
  cycles[length]+=1
 scores=tuple((arcmask[reps[t]]&n).bit_count() for t,n in zip(types,ns))
 lossless.append((sum(scores),scores,tuple(sorted(cycles.items())),ns))
print('equivariant selectors',6**len(types),'lossless selectors',len(lossless))
print('lossless cycle inventories',Counter(x[2] for x in lossless))
print('lossless overlap scores',Counter(x[0] for x in lossless))
best=max(x[0] for x in lossless)
print('best lossless',best,'number',sum(x[0]==best for x in lossless))
for score,scores,cyc,ns in lossless:
 if score==best:
  print('optimal rule',scores,cyc,[(t,typearc((reps[t][1],routes[reps[t][1]][n])),len(centers[arcmask[reps[t]]]&centers[n]),tuple(i in {axisof[h] for h in centers[arcmask[reps[t]]]&centers[n]} for i in reps[t][0])) for t,n in zip(types,ns)])
# Validate actual best rules and native clock rotations.
assert len(types)==3 and Counter(map(typearc,arcs))==Counter({t:60 for t in types})
assert len(lossless)==48 and best==8
opt=[x for x in lossless if x[0]==best];assert len(opt)==2
def build(ns):
 return {a:b for t,n in zip(types,ns) for a,b in extensions[t,n].items()}
f0,f1=[build(x[3]) for x in opt]
flip=lambda a:tuple(x[::-1] for x in a)
assert all(f1[flip(a)]==flip(f0[a]) for a in arcs)
print('optimal rules exchanged exactly by root sign reversal')
for f in (f0,f1):
 orbit=Counter()
 for a in arcs:
  b=f[a];steps=1
  while typearc(b)!=typearc(a):
   b=f[b];steps+=1
  gs=[g for g in range(60) if actarc(g,a)==b]
  assert len(gs)==1;g=gs[0]
  c=g;k=1
  while c!=min(e,119-e):
   p=qmul(c,g);c=min(p,119-p);k+=1
  # compare absolute real scalar limbs (a,b are twice-dot scaled).
  z=(int(v[g,0,0]),int(v[g,0,1]))
  if signpair(*z)<0:z=tuple(-x for x in z)
  orbit[(steps,k,z)]+=1
  assert k==5
 print('within-family native rotation (steps, projective order, positive scalar limbs)',orbit)

from math import prod
from sympy.matrices.normalforms import smith_normal_form
from sympy import ZZ
I5=np.eye(5,dtype=np.int64)
def rootvec(x):return (np.eye(6,dtype=np.int64)[:,x[0]]-np.eye(6,dtype=np.int64)[:,x[1]])[:5]
for x,y in arcs:
 assert np.array_equal(E[arcmask[x,y]]@rootvec(x),rootvec(y))
def succcycle(f,a):
 c=[a];p=f[a]
 while p!=a:c.append(p);p=f[p]
 return c
def word(c):
 W=I5.copy()
 for x,y in c:W=E[arcmask[x,y]]@W
 return W
for ix,f in enumerate([f0,f1]):
 # select generator positive lift and verify signed carrier holonomy
 lifts=Counter();profiles=Counter();samples={}
 for arc in arcs:
  c=succcycle(f,arc)
  k=1;dest=f[arc]
  while typearc(dest)!=typearc(arc):dest=f[dest];k+=1
  r=next(g for g in range(60) if actarc(g,arc)==dest)
  h=r if signpair(*v[r,0])>0 else 119-r
  assert tuple(v[h,0])==(0,1)
  q=e
  for i in range(5):q=qmul(h,q)
  assert q==119-e
  lifts[(len(c),k,q==119-e)]+=1
  W=word(c);X=sy.Matrix(W.tolist())
  assert X.det()==4**len(c)
  assert np.array_equal(W@rootvec(arc[0]),rootvec(arc[0]))
  chi=sy.factor(X.charpoly().as_expr())
  nullity=5-(X-sy.eye(5)).rank()
  sig=(len(c),str(chi),nullity)
  profiles[sig]+=1;samples[sig]=X
 print('polarity',ix,'positive lift returns',lifts)
 print('cycle transfer characteristic profiles',profiles)
 for sig,X in samples.items():
  print('example',sig,'matrix',X.tolist())
  print('integer Smith factors',list(smith_normal_form(X,domain=ZZ).diagonal()))
  print('fixed-sector basis',[list(y) for y in (X-sy.eye(5)).nullspace()])
  # dual-sided identical period transfer on V tensor V
  XX=sy.kronecker_product(X,X)
  print('synchronous bilateral period determinant exponent of 4',10*sig[0],'fixed dimension',25-DomainMatrix.from_Matrix(XX-sy.eye(25)).rank())
# Co-rotating transfer: one or two phases in the moving frame.
for f in (f0,f1):
 profiles=Counter()
 for arc in arcs:
  c=succcycle(f,arc)
  k=len(c)//5
  dest=c[k]
  g=next(g for g in range(60) if actarc(g,arc)==dest)
  G=(M[g]@B)[:5,:];Gi=(M[inv(g)]@B)[:5,:]
  assert np.array_equal(G@Gi,I5)
  for j in range(len(c)):
   m=arcmask[c[j]]
   assert np.array_equal(E[arcmask[c[(j+k)%len(c)]]],G@E[m]@Gi)
  Z=sy.Matrix((Gi@word(c[:k])).tolist())
  W=sy.Matrix(word(c).tolist())
  assert Z**5==W
  profiles[(k,str(sy.factor(Z.charpoly().as_expr())))]+=1
 print('co-moving block characteristic polynomial',profiles)
# Balanced opposite-side inverse monodromy: centralizer fixed dimension.
for n in (5,10):
 arc=next(a for a in arcs if len(succcycle(f0,a))==n)
 X=sy.Matrix(word(succcycle(f0,arc)).tolist())
 # vec(XY-YX) = (X tensor I - I tensor X^T) vec(Y)
 C=sy.kronecker_product(X,sy.eye(5))-sy.kronecker_product(sy.eye(5),X.T)
 print('period',n,'one-sided fixed dimension',(5-(X-sy.eye(5)).rank())*5,'opposite inverse bilateral fixed dim',25-DomainMatrix.from_Matrix(C).rank())
# All three free transition families per sign are represented.
for f in (f0,f1):
 sn=Counter()
 for arc in arcs:
  c=succcycle(f,arc)
  X=sy.Matrix(word(c).tolist())
  d=tuple(abs(x) for x in smith_normal_form(X,domain=ZZ).diagonal())
  assert d==(1,1,1,1,4**len(c))
  sn[(len(c),d)]+=1
 print('all 180 cycle-lattice elementary divisors',sn)
 for t in types:
  arc=reps[t];c=succcycle(f,arc);X=sy.Matrix(word(c).tolist())
  # Tensoring the two unimodular Smith transformations gives the
  # tensor-product Smith diagonal (powers of two, hence divisibility ordered).
  D=[abs(x) for x in smith_normal_form(X,domain=ZZ).diagonal()]
  d=Counter(x*y for x in D for y in D)
  assert d==Counter({1:16,4**len(c):8,4**(2*len(c)):1})
  print('bilateral lattice factors',t,len(c),d)
