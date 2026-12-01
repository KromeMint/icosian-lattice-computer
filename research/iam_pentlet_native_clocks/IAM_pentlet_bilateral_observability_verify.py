"""Exact IAM pentlet native H5 residue carrier audit. Requires numpy and sympy.
Canonical golden limbs embedded. A proposed computational completion; not a physical temporal quintet law.
"""
import numpy as np, sympy as sy,itertools,re
from pathlib import Path
from collections import Counter
from functools import lru_cache
from sympy.matrices.normalforms import smith_normal_form
from sympy import ZZ
packed='ACCCCCCCCBBCDBCCCBBCBDCCCBDBCCBCCBDBCCDCCBCCBCDBCBCCBCBDCBCCDCDBCBCCDCBDCBBDCCBCCBBDCCDCCBDCDBCCCBDCBDCCBCCBCCDBBCCBCCBDBCBCBCBCBCBCBCDCBCBCDCBCBCBCDCDCBCDBCBCCBCDBCDCCBCCCDBCBBCCCDBCDBCCCBDCBBCCCBDCDBCBDCBCCBCBDCDCCBCDCBCBCBCDCBCDCBCDCDCBCBCDCDCDCBCCDCCDBBCCDCCBDDBCBBCCCDBCBDCCCDBBCCCCBDBBCCCCDDBCCCBBCDBCCCBDCDBCCCDBCDBCCCDDCDBDCCCCBDBDCCCCDDBCDBCCCDBCDDCCCCCACCCCCCCCBDBBCCCCBDBDCCCCBBDBCCCCBBDDCCCBCCBDBCCBCCBBDCCBCCDDBCCBCCDBDCCDBBCCBCCDBBCCDCCDBDCCBCCDBDCCDCCCCACCCCCCCCCACCCCCCCECCCCCECCCCCBDBCCBCCBDBCCDCCBDDCCBCCBDDCCDCCDCCBDBCCDCCBBDCCDCCDDBCCDCCDBDCCCDDBBCCCCDDBDCCCCDBDBCCCCDBDDCCCECCCCCBDCBBCCCBDCBDCCCBDBCCCCBBDBCCCCDBDCCCBBCBDCCCBDCBDCCCDBCBDCCCDDCBDDCCCCBBDDCCCCDBDCDBCCCBDCDDCCCDCCBCCDBDCCBCCBDDCBCBCBCDCBCBCDCDCBCDCBCDCBCDCDCDCDBCBCCDCDBCDCCDCCCDBCBDCCCDBCDDCCCBDCBDCCCBDCDDCBDCBCCDCBDCDCCDCDCBCBCDCDCBCDCDCDCDCBCDCDCDCDCDCCDCCDBDCCDCCBDCDBCDBCCCDBCBDCCCDDBCCBCCDDBCCDCCDCCBCDBCDCCBCBDCDCCDCDBCDCCDCBDCDBDCCBCCDBDCCDCCDDCDBCCCDDCBDCCECCCCCCC'
v=np.array([ord(c)-67 for c in packed]).reshape(120,4,2)
u,w=v[:,:,0],v[:,:,1];a=u@u.T+w@w.T;b=u@w.T+w@u.T+w@w.T
A=(a==0)&(b==2)
lookup={tuple(x.flatten()):i for i,x in enumerate(v)};e=lookup[(2,0,0,0,0,0,0,0)]
def mul(p,q):
 r=np.zeros((4,2),dtype=int)
 ix=[[0,1,2,3],[1,0,3,2],[2,3,0,1],[3,2,1,0]]
 sg=[[1,1,1,1],[1,-1,1,-1],[1,-1,-1,1],[1,1,-1,-1]]
 for i in range(4):
  for j in range(4):
   x,y=p[i];z,t=q[j];r[ix[i][j]]+=sg[i][j]*np.array([x*z+y*t,x*t+y*z+y*t])
 assert not np.any(r%2);return r//2
@lru_cache(None)
def qmul(i,j):return lookup[tuple(mul(v[i],v[j]).flatten())]
@lru_cache(None)
def inv(i):
 x=v[i].copy();x[1:]*=-1;return lookup[tuple(x.flatten())]
@lru_cache(None)
def conj(g,h):return qmul(qmul(g,h),inv(g))
hs=list(np.flatnonzero(A[e]))
def cyclic(h):
 out={e};p=h
 while p!=e:out.add(p);p=qmul(p,h)
 return frozenset(out)
subs=sorted(set(map(cyclic,hs)),key=lambda x:sorted(x))
assert len(subs)==6
M={h:np.eye(6,dtype=np.int64)[:,[subs.index(frozenset(conj(h,x) for x in H)) for H in subs]].T for h in hs}
B=np.vstack([np.eye(5,dtype=np.int64),-np.ones((1,5),dtype=np.int64)])
masks={frozenset([h,k]+[l for l in hs if A[h,l] and A[k,l]]):frozenset([h,k]) for h,k in itertools.combinations(hs,2) if A[h,k]}
assert len(masks)==30
D={m:sum(M[h] for h in m) for m in masks}
E={m:(d@B)[:5,:] for m,d in D.items()}
I=np.eye(5,dtype=np.int64)
def snf(X):return tuple(abs(int(x)) for x in smith_normal_form(sy.Matrix(X.tolist()),domain=ZZ).diagonal())
assert all(snf(p)==(1,1,1,1,4) for p in E.values())
# use each phase's exact order-four mod-4 kernel
Q4=np.array(list(itertools.product(range(4),repeat=5)),dtype=np.int64).T
Q2=np.array(list(itertools.product(range(2),repeat=5)),dtype=np.int64).T
K4={m:Q4[:,np.all(E[m]@Q4%4==0,axis=0)] for m in masks}
K2={m:Q2[:,np.all(E[m]@Q2%2==0,axis=0)] for m in masks}
assert all(k.shape==(5,4) for k in K4.values())
assert all(k.shape==(5,2) for k in K2.values())
print('individual phase lattice divisors (1,1,1,1,4) for all 30')
parts=[(m,n,p) for m,n,p in itertools.combinations(masks,3) if len(m|n|p)==12]
print('disjoint phase partitions',len(parts))
print('partition pair joint Smith',Counter(snf(np.vstack([E[m],E[n]])) for ts in parts for m,n in itertools.combinations(ts,2)))
print('all ordered disjoint pairs',Counter(snf(np.vstack([E[m],E[n]])) for m,n in itertools.permutations(masks,2) if not m&n))
print('all pair joint Smith by overlap',Counter((len(m&n),snf(np.vstack([E[m],E[n]]))) for m,n in itertools.combinations(masks,2)))
def orient_axis(h):return next(i for i,H in enumerate(subs) if h in H)
print('mod2 kernel support vs central edge',Counter((tuple(sorted(np.flatnonzero((B@K2[m][:,1])%2))),tuple(sorted(orient_axis(h) for h in masks[m]))) for m in masks))
print('kernel support weights',Counter(np.count_nonzero((B@K2[m][:,1])%2) for m in masks))
# identify native relation of quotient kernel and sewn edge
print('kernel support and edge incidence',Counter((np.count_nonzero((B@K2[m][:,1])%2),len(set(np.flatnonzero((B@K2[m][:,1])%2))&{orient_axis(h) for h in masks[m]})) for m in masks))
# For paired complement phases, mod4 kernel generator supports and Q response.
print('mod4 kernel generator signatures',Counter(tuple(sorted((B@next(x for x in K4[m].T if np.any(x%2)))%4)) for m in masks))
print('partition complementary action on order-four kernel',Counter(tuple(sorted((B@E[n]@next(x for x in K4[m].T if np.any(x%2)))%4)) for ts in parts for m,n in itertools.permutations(ts,2)))
# Native five-arm rings from conjugation around each D5 axis.
rings={}
for h in hs:
 unseen=set(hs);orbs=[]
 while unseen:
  x=next(iter(unseen));o={x};y=conj(h,x)
  while y!=x:o.add(y);y=conj(h,y)
  unseen-=o;orbs.append(frozenset(o))
 assert sorted(map(len,orbs))==[1,1,5,5]
 rings[orient_axis(h)]=tuple(o for o in orbs if len(o)==5)
R={o:(sum(M[h] for h in o)@B)[:5,:] for rr in rings.values() for o in rr}
print('native H5 rings',len(R),'Smith',Counter(snf(r) for r in R.values()))
assert len(R)==12 and all(snf(r)==(1,1,1,1,1) for r in R.values())
# Unique outlier orientation of the order-four null generator, sign independent.
def outlier(m):
 q=(B@next(x for x in K4[m].T if np.any(x%2)))%4
 freq=Counter(q);assert sorted(freq.values())==[1,5]
 return next(i for i,x in enumerate(q) if freq[x]==1)
def bridge(m):
 d=D[m];mp={}
 for i,j in itertools.combinations(range(6),2):
  p=d[:,i]-d[:,j]
  if abs(p).sum()==2:
   mp[i]=int(np.flatnonzero(p==1)[0]);mp[j]=int(np.flatnonzero(p==-1)[0])
 assert len(mp)==3
 return mp
fixed={}
for m,hk in masks.items():
 h,k=tuple(hk);r=next(g for g in range(60) if conj(g,h)==k and conj(g,k)==h)
 fixed[m]={i for i,H in enumerate(subs) if frozenset(conj(r,x) for x in H)==H}
print('outlier incidence (source, central edge, fixed reflection)',Counter((outlier(m) in bridge(m),outlier(m) in {orient_axis(h) for h in masks[m]},outlier(m) in fixed[m]) for m in masks))
print('outlier orientation frequency',Counter(outlier(m) for m in masks))
# Test one scalar read of either of the two H5 rings belonging to the outlier axis.
# Its row is the orientation-axis component after the five-direction operation.
summary=Counter()
for m,p in E.items():
 j=outlier(m)
 for rr in rings[j]:
  s=(B@R[rr])[j:j+1,:]
  q=next(x for x in K4[m].T if np.any(x%2))
  assert int((s@q)[0])%2==1
  summary[snf(np.vstack([p,s]))]+=1
print('phase + outlier-axis H5 scalar read Smith',summary)
# A simpler native read: the five-ring conjugation leaves its own D5 orientation
# fixed as a cyclic permutation of directions; check whether the two ring rows agree.
print('ring own-axis row relation',Counter(tuple((B@R[rings[j][0]])[j,:]-(B@R[rings[j][1]])[j,:]) for j in range(6)))
# compare residue row to direct outlier coordinate modulo four
print('ring row vs outlier coordinate mod4',Counter(tuple(((B@R[rr])[j,:]-B[j,:])%4) for j in range(6) for rr in rings[j]))
assert all(outlier(m)==next(iter(fixed[m]-set(bridge(m)))) for m in masks)
print('all 30: outlier = unique destination orientation fixed by C4')
print('ring axis exact row scalar',Counter(next(k for k in range(-5,6) if np.array_equal((B@R[rr])[j,:],k*B[j,:])) for j in range(6) for rr in rings[j]))
print('outlier column signatures',Counter(tuple(sorted(D[m][:,outlier(m)])) for m in masks))
print('outlier column support incidence',Counter((outlier(m) in set(np.flatnonzero(D[m][:,outlier(m)])),len(set(bridge(m))&set(np.flatnonzero(D[m][:,outlier(m)])))) for m in masks))
# coordinate-free: choose 4 of the six phase output coordinates and the natural ring scalar
# and examine integer reconstruction determinants.
cases=Counter();relation=Counter()
for m,p in E.items():
 j=outlier(m);r=(B@R[rings[j][0]])[j,:]
 sub=[]
 for rows in itertools.combinations(range(6),4):
  W=np.vstack([(B@p)[list(rows)],r])
  det=int(sy.Matrix(W.tolist()).det())
  if abs(det)==1:
   sub.append(rows)
   relation[(j in rows,len(set(rows)&set(bridge(m))),len(set(rows)&fixed[m]))]+=1
 cases[len(sub)]+=1
print('unit determinant 4-phase-rows plus native H5 residue read choices',cases,'row incidence',relation)
# Identify the exact integer replacement rule and its redundancy.
info=Counter();rels=Counter()
for m,p in E.items():
 j=outlier(m);i=next(iter(fixed[m]&set(bridge(m))))
 r=(B@R[rings[j][0]])[j,:]
 Y=B@p
 # Any four of the five output coordinates excluding source-fixed orientation.
 good=[rows for rows in itertools.combinations(range(6),4) if abs(int(sy.Matrix(np.vstack([Y[list(rows)],r]).tolist()).det()))==1]
 assert set(good)==set(itertools.combinations([l for l in range(6) if l!=i],4))
 # Relation among five retained coordinates and scalar read
 rows=[l for l in range(6) if l!=i]
 Z=sy.Matrix(np.vstack([Y[rows],r]).tolist())
 rel=Z.T.nullspace();assert len(rel)==1
 rr=list(rel[0]);rels[tuple(sorted(rr[:5]))+(rr[5],)]+=1
 info[(tuple(sorted(D[m][i,:])),tuple(sorted(D[m][j,:])))]+=1
print('source/destination fixed row signatures',info)
print('relation among 5 retained coordinates and ring read',rels)
# Verify exact scalar residue decoder using all 30 paired phase + read maps.
# r*x = -x_j; append r to P, replace one row by r giving an integer inverse.
# Determine coefficient census for guaranteed 150 local choices.
coef=Counter()
for m,p in E.items():
 j=outlier(m);i=next(iter(fixed[m]&set(bridge(m))));r=-B[j,:]
 for rows in itertools.combinations([l for l in range(6) if l!=i],4):
  Z=sy.Matrix(np.vstack([(B@p)[list(rows)],r]).tolist())
  Zi=Z.inv();assert all(x.q==1 for x in Zi)
  assert Zi*Z==sy.eye(5)
  coef[max(map(abs,Zi))]+=1
print('max abs integer reconstruction coefficient across 150 local choices',coef)
for m in list(masks)[:3]:
 j=outlier(m);i=next(iter(fixed[m]&set(bridge(m))));mp=bridge(m);u,vv=sorted(set(mp)-{i});order=[i,u,vv,j,mp[u],mp[vv]]
 print('local native order',order,'matrix',D[m][np.ix_(order,order)].tolist())
# Canonical local route frame: source fixed, two exchanged source orientations,
# destination fixed, the two matched destinations in corresponding order.
Dnative=np.array([[0,0,0,0,2,2],[1,1,1,0,0,1],[1,1,1,0,1,0],[2,1,1,0,0,0],[0,1,0,2,1,0],[0,0,1,2,0,1]],dtype=np.int64)
def recover(yb,yc,ye,yf,r):
 return np.array([-ye-yf-3*r,ye+r+yb,yf+r+yc,-r,r-yb,r-yc])
for m in masks:
 j=outlier(m);mp=bridge(m);i=next(iter(fixed[m]&set(mp)))
 for b,c in itertools.permutations(set(mp)-{i}):
  order=[i,b,c,j,mp[b],mp[c]]
  assert np.array_equal(D[m][np.ix_(order,order)],Dnative)
  X=B[order,:];Y=Dnative@X
  rr=(B@R[rings[j][0]])[j,:]
  assert np.array_equal(rr,-X[3])
  assert np.array_equal(recover(Y[1],Y[2],Y[4],Y[5],rr),X)
  assert abs(int(sy.Matrix(np.vstack([Y[1],Y[2],Y[4],Y[5],rr]).tolist()).det()))==1
print('PASS all 60 local orientations: exact addition-only inverse, five scalar dimensions, no division')
# On the full 25D pentlet the factor map is unimodular, hence its
# tensor product and inverse are integral and mutually inverse.
U=np.vstack([Dnative[[1,2,4,5],:]@B,-B[3]])
V=sy.Matrix(U.tolist()).inv()
assert all(x.q==1 for x in V)
assert np.array_equal(np.kron(U,U)@np.kron(np.array(V.tolist(),dtype=np.int64),np.array(V.tolist(),dtype=np.int64)),np.eye(25,dtype=np.int64))
print('PASS bilateral 25-dimensional integer inverse of native factor maps')
# Close the five-dimensional encoding back into the same six-orientation
# contrast lattice by sewing r into the source-fixed output and using
# the zero-sum relation at the destination-fixed output.
T={}
for m,p in E.items():
 j=outlier(m);mp=bridge(m);i=next(iter(fixed[m]&set(mp)))
 Y=(B@p).copy()
 Y[i,:]=-B[j,:];Y[j,:]=-Y[[k for k in range(6) if k!=j],:].sum(axis=0)
 X=Y[:5,:];assert np.array_equal(B@X,Y)
 assert snf(X)==(1,1,1,1,1)
 T[m]=X
 for a,c in itertools.permutations(mp,2):
  x=np.eye(6,dtype=int)[:,a]-np.eye(6,dtype=int)[:,c]
  assert np.array_equal(X@x[:5],p@x[:5])
print('PASS all 30 completed phase maps unimodular on original contrast lattice, all 180 signed-root routes unchanged')
print('completed map determinant census',Counter(int(sy.Matrix(t.tolist()).det()) for t in T.values()))

# Completed-clock return audit, reconstructed from the verified H5 checkpoint.
roots=list(itertools.permutations(range(6),2))
bridges={m:bridge(m) for m in masks}
routes={x:{m:(mp[x[0]],mp[x[1]]) for m,mp in bridges.items() if set(x)<=set(mp)} for x in roots}
assert all(len(d)==len(set(d.values()))==6 for d in routes.values())
arcs=[(x,y) for x in roots for y in routes[x].values()]
arcmask={(x,y):m for x in roots for m,y in routes[x].items()}
def typearc(arc):
 x,y=arc;ax={orient_axis(h) for h in masks[arcmask[arc]]}
 return tuple(i in ax for i in x)
types=Counter(map(typearc,arcs));assert types==Counter({(True,True):60,(True,False):60,(False,True):60})
def nextarc(a,pol):
 x,y=a;m=arcmask[a];typ=typearc(a)
 same=(pol==0,pol==1);other=same[::-1]
 tgt=same if typ==same else ((True,True) if typ==other else other)
 ns=[n for n,z in routes[y].items() if typearc((y,z))==tgt]
 best=max(len(m&n) for n in ns);ns=[n for n in ns if len(m&n)==best]
 assert len(ns)==1 and best==(2 if typ==other else 3)
 return y,routes[y][ns[0]]
fs=[{a:nextarc(a,pol) for a in arcs} for pol in range(2)]
assert all(len(set(f.values()))==180 for f in fs)
def cycle(f,a):
 c=[a];p=f[a]
 while p!=a:c.append(p);p=f[p]
 return c
I5=np.eye(5,dtype=np.int64)
def word(c,mat):
 W=I5.copy()
 for x,y in c:W=mat[arcmask[x,y]]@W
 return W
def rho(g):return np.eye(6,dtype=np.int64)[:,[subs.index(frozenset(conj(g,x) for x in H)) for H in subs]]
Ps={g:tuple(map(int,np.argmax(rho(g),axis=0))) for g in range(60)}
def actarc(g,a):return tuple(tuple(Ps[g][i] for i in x) for x in a)
def actmask(g,m):return frozenset(conj(g,h) for h in m)
for m in masks:
 for g in range(60):
  G=(rho(g)@B)[:5,:]
  assert np.array_equal(T[actmask(g,m)]@G,G@T[m])
print('PASS all 1800 phase/frame covariance checks')
def rootvec(x):return (np.eye(6,dtype=np.int64)[:,x[0]]-np.eye(6,dtype=np.int64)[:,x[1]])[:5]
def vp2(M):
 vals=[abs(int(x)) for x in M if x]
 return min((x&-x).bit_length()-1 for x in vals) if vals else None
for ix,f in enumerate(fs):
 profiles=Counter();blocks=Counter();modstats=Counter()
 for a0 in arcs:
  c=cycle(f,a0);n=len(c);k=n//5
  g=next(g for g in range(60) if actarc(g,a0)==c[k])
  Gi=(rho(inv(g))@B)[:5,:]
  X=sy.Matrix(word(c,T).tolist());Z=sy.Matrix((Gi@word(c[:k],T)).tolist())
  assert Z**5==X and X.det()==1
  r=sy.Matrix(rootvec(a0[0]).tolist())
  assert X*r==r
  profiles[(n,str(sy.factor(X.charpoly().as_expr())),5-(X-sy.eye(5)).rank())]+=1
  blocks[(k,str(sy.factor(Z.charpoly().as_expr())))]+=1
  if n==5:
   N=X**4-sy.eye(5);assert N.rank()==2 and (N**2).rank()==1 and N**3==sy.zeros(5)
   m=arcmask[a0];j=outlier(m);t=next(iter(set(bridges[m])-set(a0[0])))
   row=sy.Matrix([(B[j]+B[t]).tolist()])
   assert N**2==(-1)**ix*200*r*row
   for q in (0,1,2,3,5,11):
    assert X**(4*q)==sy.eye(5)+q*N+(q*(q-1)//2)*N**2
  W=sy.eye(5)
  for d in range(1,20):
   W=W*X
   if all(int(z)%2==0 for z in W-sy.eye(5)):break
  assert d==(8 if n==5 else 7)
  vv=(vp2(W-sy.eye(5)),vp2(W**2-sy.eye(5)));assert vv==(1,2)
  modstats[n,d,vv]+=1
 print('polarity',ix,'monodromy',profiles,'co-moving',blocks)
 print('all 180 states: modulo 2 order and exact two-adic lift valuations',modstats)
 a0=next(a for a in arcs if len(cycle(f,a))==5)
 X=sy.Matrix(word(cycle(f,a0),T).tolist());N=X**4-sy.eye(5)
 J=sy.kronecker_product(X**4,X**4)-sy.eye(25)
 ranks=[(J**i).rank() for i in range(1,6)]
 assert ranks==[14,8,2,1,0]
 assert J**4==6*sy.kronecker_product(N**2,N**2)
 print('bilateral 20-tick nilpotent ranks',ranks)
print('PASS all completed clock, quadratic and quartic String certificates')

# Phase history: exact edge-only continuation from both polarity rules.
from collections import defaultdict
phase_maps=[]
for f in fs:
 q={(arcmask[a],arcmask[b]):arcmask[f[b]] for a,b in f.items()}
 assert len(q)==180
 phase_maps.append(q)
assert phase_maps[0]==phase_maps[1]
phase_next=phase_maps[0]
def sourcefix(m):return next(iter(fixed[m]-{outlier(m)}))
def family(m,n):
 overlap=len(m&n)
 if overlap==3 and outlier(m)==sourcefix(n):return 'A'
 if overlap==3 and sourcefix(m)==outlier(n):return 'B'
 if overlap==2 and sourcefix(m)==sourcefix(n):return 'C'
 return None
native={(m,n) for m in masks for n in masks if family(m,n)}
assert native==set(phase_next)
assert all((n,m) in native for m,n in native)
assert Counter(family(m,n) for m,n in native)==Counter({'A':60,'B':60,'C':60})
target={'A':'A','B':'C','C':'B'}
def f_geom(m,n):
 t=family(m,n)
 overlap=3 if t=='C' else 2
 cs=[p for p in masks if (n,p) in native and family(n,p)==target[t] and len(m&p)==overlap]
 assert len(cs)==1
 return cs[0]
assert all(f_geom(m,n)==phase_next[m,n] for m,n in native)
print('PASS two-phase history identifies 180 signed-root states per polarity; phase-only recurrence independent of polarity')
print('PASS direct geometric successor rule A->A, B->C, C->B; lagged overlap 2,2,3')
# C relation alone: 6 pentagonal components.
Cedges={(m,n) for m,n in native if family(m,n)=='C'}
seen=set(masks);sizes=Counter()
while seen:
 x=next(iter(seen));component={x};todo=[x]
 while todo:
  x=todo.pop()
  for z in masks:
   if (x,z) in Cedges and z not in component:component.add(z);todo.append(z)
 seen-=component;assert len({sourcefix(x) for x in component})==1
 assert all(sum((x,z) in Cedges for z in component)==2 for x in component)
 sizes[len(component)]+=1
assert sizes==Counter({5:6})
print('C relation components',sizes)
sizes=Counter();seen=set(native)
while seen:
 m,n=next(iter(seen));loop=[];q=(m,n)
 while q not in loop:
  loop.append(q);q=(q[1],f_geom(*q))
 assert q==(m,n);seen-=set(loop)
 fam=tuple(sorted(Counter(family(*q) for q in loop).items()))
 common=set.intersection(*(set(masks[q[0]]) for q in loop))
 if len(loop)==5:assert len(common)==1
 sizes[(len(loop),fam,len(common))]+=1
assert sizes==Counter({(10,(('B',5),('C',5)),0):12,(5,(('A',5),),1):12})
print('phase-only clock inventory',sizes)
# Lagged payload observations: equality of two candidate actions occurs
# only if every column of the payload is in the corresponding difference kernel.
def primitive(vec):
 q=sy.Matrix(vec);den=sy.ilcm(*[x.q for x in q]);r=[int(x*den) for x in q];g=sy.igcd(*r);r=[x//g for x in r]
 return tuple(r if next(x for x in r if x)>0 else [-x for x in r])
def modrank2(A):
 X=np.asarray(A,dtype=np.int64).copy()%2;r=0
 for j in range(X.shape[1]):
  piv=next((i for i in range(r,X.shape[0]) if X[i,j]),None)
  if piv is None:continue
  X[[r,piv]]=X[[piv,r]]
  for i in range(r+1,X.shape[0]):
   if X[i,j]:X[i]^=X[r]
  r+=1
 return r
rankq=Counter();rank2=Counter();lines=Counter()
for m,n in itertools.combinations(masks,2):
 Z=T[m]-T[n];R=sy.Matrix(Z.tolist());rankq[R.rank()]+=1;rank2[modrank2(Z)]+=1
 ns=R.nullspace()
 if ns:
  assert len(ns)==1
  lines[primitive(B@np.array(ns[0].tolist(),dtype=object))]+=1
assert rankq==Counter({5:240,4:195})
assert rank2==Counter({4:210,5:120,3:90,2:15})
assert len(lines)==165 and Counter(lines.values())==Counter({1:150,3:15})
for l in lines:
 x=np.array(l[:5]);d=Counter(tuple(T[m]@x) for m in masks)
 assert max(d.values())==2
for arc in arcs:
 x,y=arc
 assert [m for m in masks if np.array_equal(T[m]@rootvec(x),rootvec(y))]==[arcmask[arc]]
print('exact pairwise difference ranks over Q',rankq)
print('pairwise difference ranks over F2',rank2)
print('165 exceptional rational lines; largest nonzero ambiguous candidate count = 2')
print('PASS all 180 signed-root observations identify unique phase')
print('CONSEQUENCE: rank >=2 rational payload, or mod-2 rank >=4 modular payload, uniquely identifies one-sided phase from lagged observation.')
print('PASS phase-history and lag-payload certificate')

from sympy.polys.matrices import DomainMatrix
masks0=list(masks);I=sy.eye(5)
Ts={m:sy.Matrix(T[m].tolist()) for m in masks}
Inv={m:X.inv() for m,X in Ts.items()}
relpairs=set(itertools.product(masks,masks));orbits=[]
while relpairs:
 a,b=next(iter(relpairs));orb={(actmask(g,a),actmask(g,b)) for g in range(60)}
 assert orb<=relpairs;relpairs-=orb
 R=Inv[b]*Ts[a]
 orbits.append((a,b,R,len(orb)))
print('relative pair orbits',len(orbits),'multiplicities',Counter(x[3] for x in orbits))
ch=Counter()
for a,b,R,k in orbits:ch[str(sy.factor(R.charpoly().as_expr()))]+=k
print('relative characteristic polynomials',ch)
# For bilateral observations compare T_a X T_b^T to T_c X T_d^T.
# Relative matrices A=Tc^-1 Ta, B=Tb^-1 Td, collision A X = X B^T.
# Orbit quotient works independently on each side.
kernel=Counter();detail=Counter();maxnon=0;fullpossible=0
for a,b,A,k in orbits:
 for c,d,B0,l in orbits:
  if a==b and c==d:continue
  Z=sy.kronecker_product(A,sy.eye(5))-sy.kronecker_product(sy.eye(5),B0)
  null=25-DomainMatrix.from_Matrix(Z).rank()
  kernel[null]+=k*l
  if a!=b and c!=d:detail[null]+=k*l
  if A.charpoly().as_expr()==B0.charpoly().as_expr():
   fullpossible+=k*l
print('bilateral difference nullity ordered counts',kernel,'sum',sum(kernel.values()))
print('both legs distinct nullity',detail,'max',max(detail))
print('same charpoly (necessary for invertible collision)',fullpossible)
# Explicit collision: choose right reverse pair so A and B0 equal up to transpose;
# find symmetric intertwiner with determinant nonzero.
for a,b,A,k in orbits:
 if a==b:continue
 Z=sy.kronecker_product(A,I)-sy.kronecker_product(I,A)
 ns=Z.nullspace()
 for coef in itertools.product(range(2),repeat=len(ns)):
  X=sy.Matrix(5,5,list(sum((c*v for c,v in zip(coef,ns)),sy.zeros(25,1))))
  if X.det()!=0:
   assert Ts[a]*X*Ts[b].T==Ts[b]*X*Ts[a].T
   print('explicit full-rank collision',a,b,'det',X.det(),'X',X.tolist());break
 else:continue
 break
from collections import defaultdict
# A pair of complete native two-step histories on one side. Each side has
# 180 histories, and simultaneous group conjugation is free.
hist=list(phase_next)
pairs=set(itertools.product(hist,hist));history_orbits=[]
while pairs:
 p,q=next(iter(pairs))
 orb={((actmask(g,p[0]),actmask(g,p[1])),(actmask(g,q[0]),actmask(g,q[1]))) for g in range(60)}
 assert orb<=pairs and len(orb)==60;pairs-=orb
 # Store relative transformations at successively longer prefixes.
 P=Q=sy.eye(5);pp=list(p);qq=list(q);rr=[]
 for j in range(4):
  P=Ts[pp[j]]*P;Q=Ts[qq[j]]*Q;rr.append(Q.inv()*P)
  if j>=1:pp.append(phase_next[pp[j-1],pp[j]]);qq.append(phase_next[qq[j-1],qq[j]])
 history_orbits.append((p,q,rr))
assert len(history_orbits)==540
print('two-step history comparison orbits',len(history_orbits),flush=True)
# For nonsingular X, simultaneous similarity requires equal charpoly for
# every corresponding prefix; transpose does not alter this invariant.
def signature(rr,k):
 return tuple(tuple(r.charpoly().all_coeffs()) for r in rr[:k])
buckets={}
for k in range(1,5):
 d=defaultdict(list)
 for ii,(_,_,rr) in enumerate(history_orbits):d[signature(rr,k)].append(ii)
 buckets[k]=d
 print('prefix length',k,'candidate orbit pairs from charpolys',sum(len(v)**2 for v in d.values()),'buckets',len(d),flush=True)
# Exact joint nullity, restricting to full-rank collision candidates.
# Identity-vs-identity is the same history, not ambiguity.
for k in (2,3,4):
 cnt=Counter();full=Counter();ex=None
 for bucket in buckets[k].values():
  for i,j in itertools.product(bucket,repeat=2):
   p,q,A=history_orbits[i];r,s,B=history_orbits[j]
   if p==q and r==s:continue
   # trace of A_i A_j matches trace of reversed B_i B_j, cyclically identical.
   if any((A[u]*A[v]).trace()!=(B[u]*B[v]).trace() for u,v in itertools.combinations(range(k),2)):continue
   Z=sy.Matrix.vstack(*(sy.kronecker_product(A[t],I)-sy.kronecker_product(I,B[t]) for t in range(k)))
   n=25-DomainMatrix.from_Matrix(Z).rank();cnt[n]+=1
   if n==1:
    x=sy.Matrix(5,5,list(Z.nullspace()[0]));full[bool(x.det())]+=1
    if x.det() and ex is None:ex=(p,q,r,s,x)
   elif n>1:
    ns=Z.nullspace();found=False
    for trial in range(1,12):
     x=sy.Matrix(5,5,list(sum(((((trial+3*t)**2)%17-8)*v for t,v in enumerate(ns)),sy.zeros(25,1))))
     if x.det():found=True;break
    full['witness' if found else 'undetermined']+=1
    if found and ex is None:ex=(p,q,r,s,x)
 print('prefix',k,'joint kernel census (orbit-pairs after necessary checks)',cnt,'full-rank witness status',full,flush=True)
 if ex is not None:
  p,q,r,s,x=ex
  den=sy.ilcm(*[a.q for a in x]);x=den*x
  assert x.det()!=0
  lp=list(p);lq=list(q);rp=list(r);rq=list(s)
  U=V=W=Y=sy.eye(5)
  for t in range(4):
   U=Ts[lp[t]]*U;V=Ts[lq[t]]*V;W=Ts[rp[t]]*W;Y=Ts[rq[t]]*Y
   if t<k:assert U*x*Y.T==V*x*W.T
   if t>=1:
    lp.append(phase_next[lp[t-1],lp[t]]);lq.append(phase_next[lq[t-1],lq[t]])
    rp.append(phase_next[rp[t-1],rp[t]]);rq.append(phase_next[rq[t-1],rq[t]])
  if k==3:assert U*x*Y.T!=V*x*W.T
  print('verified integer full-rank witness for',k,'prefixes determinant',x.det(),flush=True)
 assert cnt=={2:Counter({0:505,5:46,1:2}),3:Counter({0:535,5:2}),4:Counter({0:537})}[k]
 if k==2:assert full==Counter({'witness':46,False:2})
 if k==3:assert full==Counter({'witness':2})
 if k==4:assert not full
print('PASS four consecutive native bilateral transitions universally distinguish histories on rank-five rational payloads')

