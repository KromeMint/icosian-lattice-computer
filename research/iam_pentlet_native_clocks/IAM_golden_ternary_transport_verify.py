#!/usr/bin/env python3
"""Native three-state permutation geometry and conditional golden transport.
Requires IAM_bilateral_H5_bridge_handedness_verify.py and its dependencies.
No claim of a physical switch or autonomously activated lane. The active
junction, endpoint references and directed H5 witnesses are observable.
Scale recursion assumes the shadow construction on each successive shell.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_bilateral_H5_bridge_handedness_verify import *

def rank(p,q,U):
 return ranked(scores(U,rom['g5'][p],rom['g5'][q]))
def T(p,g):return {mul(p,h) for h in FACES[g]}
def choose_bridge(p,g):return rank(p,mul(p,g),T(p,g))[-1]
def rawdot(x,y):
 a=b=0
 for i in range(0,8,2):
  u,w=x[i:i+2];p,q=y[i:i+2]
  a+=u*p+w*q;b+=u*q+w*p+w*q
 return a,b
def shrink(x,k):
 for _ in range(k):x=scale(x)
 return x
def grow(x,k):
 for _ in range(k):x=phi(x)
 return x

# Two active permutations of a bridge face in the source's relative frame.
# R(x)=g*x*g^-1 cycles the three junctions, fixing the endpoints.
# Pick the center m using observed score rank. The pure unit h perpendicular
# to g,m is unique up to sign. Z(x)=-g^-1*h*x*h^-1*g^-1 reverses the
# extreme junctions, fixes m and exchanges the endpoints. +/-h same map.
gates={}
for g,Fg in FACES.items():
 for m in Fg:
  H=[h for h in range(120) if dot(e,h)==dot(h,g)==dot(h,m)==(0,0)]
  assert len(H)==2 and H[0]==anti[H[1]]
  assert all(conj(h,inv[g])==g and conj(h,inv[m])==m for h in H)
  def rev(h,x):return mul(mul(anti[mul(inv[g],h)],x),mul(inv[h],inv[g]))
  R=[conj(g,x) for x in range(120)]
  Z=[rev(H[0],x) for x in range(120)]
  assert Z==[rev(H[1],x) for x in range(120)]
  assert Z[e]==g and Z[g]==e and Z[m]==m
  assert set(Z[x] for x in Fg)==Fg and all(Z[x]!=x for x in Fg-{m})
  assert all(R[R[R[x]]]==x and Z[Z[x]]==x and Z[R[Z[x]]]==conj(inv[g],x) for x in range(120))
  assert len({tuple(f(x) for x in Fg) for f in [
    lambda x:x,lambda x:R[x],lambda x:R[R[x]],
    lambda x:Z[x],lambda x:R[Z[x]],lambda x:R[R[Z[x]]] ]})==6
  gates[g,m]=(R,Z)
print('all 60 oriented faces/centers: native left-right gate pair realizes D3=S3; relations hold on 120 nodes')

census=Counter();gapclass=Counter();cycles=Counter()
for p in range(120):
 for g in FACES:
  q=mul(p,g);U=T(p,g);N=rank(p,q,U);a,m,b=[mul(inv[p],x) for x in N]
  R,Z=gates[g,m]
  assert [mul(p,Z[x]) for x in (a,m,b)]==N[::-1]
  perm=tuple(N.index(mul(p,R[x])) for x in (a,m,b))
  assert perm in ((1,2,0),(2,0,1));cycles[perm]+=1
  # Transport the entire geometric reference by the SAME right factor g.
  # H5 witnesses commute with that transport (left action).
  dest={u:mul(u,g) for u in U}
  inter={u:choose_bridge(u,g) for u in U}
  assert len(set(inter.values()))==len(set(dest.values()))==3
  assert set(inter.values()).isdisjoint(dest.values())
  assert len({frozenset((u,inter[u])) for u in U})==3
  assert len({frozenset((inter[u],dest[u])) for u in U})==3
  Ys={scale(scale(add(v[u],v[inter[u]]))) for u in U}
  assert len(Ys)==3
  for u in U:
   z=dest[u];w=inter[u]
   assert w in nat[u] and z in nat[w]
   # Inward first segment belongs to the shadow chord from u along the
   # third power of the native direction u^-1*w.
   h=mul(inv[u],w);end=mul(u,qpow(h,3))
   assert end in sha[u]
   assert lerp(v[u],v[end],2,-1)==scale(v[w])
   # Reverse using the bilateral witness at the reversed endpoints.
   assert mul(z,inv[g])==u and choose_bridge(z,inv[g])==w
   assert mul(w,inv[mul(inv[u],w)])==u
   census['reversible routes']+=1
  pp=mul(p,g);qq=mul(q,g);NN=rank(pp,qq,set(dest.values()))
  assert NN==[dest[u] for u in N]
  assert scores(set(dest.values()),rom['g5'][pp],rom['g5'][qq])=={dest[u]:s for u,s in scores(U,rom['g5'][p],rom['g5'][q]).items()}
  # Multiple scale steps, exact physical rank via golden limbs without
  # assuming normalized addresses as values. Scores scale as radius^2.
  P,Q=p,q;NX=N
  for k in range(6):
   W=shrink(v[rom['g5'][P]],k);V=shrink(v[rom['g5'][Q]],k)
   Pscore=[add(rawdot(W,shrink(v[u],k)),rawdot(V,shrink(v[u],k))) for u in NX]
   assert all(compare(Pscore[i+1],Pscore[i])>0 for i in (0,1))
   fixed=scores(set(NX),rom['g5'][P],rom['g5'][Q])
   assert Pscore==[shrink(fixed[u],2*k) for u in NX]
   assert all(grow(shrink(v[u],k),k)==v[u] for u in NX)
   assert rank(P,Q,set(NX))==NX
   P,Q=mul(P,g),mul(Q,g);NX=[mul(u,g) for u in NX]
   census['multi-scale rank checks']+=1
  assert P==p and Q==q and NX==N # H6 normalized orientation closure
  census['three disjoint stage states']+=1
assert census=={'reversible routes':7200,'multi-scale rank checks':14400,'three disjoint stage states':2400}
assert cycles=={(1,2,0):1200,(2,0,1):1200}
print('H6 successor cycles in geometric rank order:',cycles)
print('7200 forward/reverse selected routes; 2400 three-lane injective stage configurations')
print('14400 exact scale-level rank checks; rank preserved and scale inverse exact')
print('six inward levels close normalized H6 direction but not radius')
print('PASS: conditional reversible ternary permutations and cross-scale routing.')
