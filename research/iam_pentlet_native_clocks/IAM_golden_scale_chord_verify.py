#!/usr/bin/env python3
"""Exact golden cross-scale chord/helix comparison.
Requires IAM_diamond_holonomy_verify.py; pure Python 3.
The next shell is obtained by repeating the shadow-chord construction on
the scaled carrier. This is geometric recursion, not physical coupling or
a proof of disjoint packing.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 from IAM_diamond_holonomy_verify import *
def add(x,y):return tuple(a+b for a,b in zip(x,y))
def sub(x,y):return tuple(a-b for a,b in zip(x,y))
def scale(x): # phi^-1 = phi-1
 return tuple(t for a,b in zip(x[::2],x[1::2]) for t in (b-a,a))
def phi(x):return tuple(t for a,b in zip(x[::2],x[1::2]) for t in (b,a+b))
def times(x,n):return tuple(n*a for a in x)
def lerp(p,q,A,B): # t=A+B phi, coordinates represented in doubled limbs
 t=tuple(t for a,b in zip(sub(q,p)[::2],sub(q,p)[1::2]) for t in (a*A+b*B,a*B+b*A+b*B))
 return add(p,t)
directed_map={};edge_map=set();stage=Counter();entry=defaultdict(set);exit=defaultdict(set);paths=Counter()
for p in range(120):
 for q in sha[p]:
  u=lookup[add(v[p],scale(v[q]))];w=lookup[add(scale(v[p]),v[q])]
  assert u in nat[p] and w in nat[u] and q in nat[w]
  assert sub(phi(v[u]),v[w])==v[p] and sub(phi(v[w]),v[u])==v[q]
  # verify the two inner crossings and two outer midpoint crossings
  assert lerp(v[p],v[q],2,-1)==scale(v[u])
  assert lerp(v[p],v[q],-1,1)==scale(v[w])
  assert lerp(v[p],v[q],-3,2)==scale(scale(add(v[p],v[u])))
  assert lerp(v[p],v[q],4,-2)==scale(scale(add(v[w],v[q])))
  h=mul(inv[p],u)
  assert h in hs and mul(p,qpow(h,2))==w and mul(p,qpow(h,3))==q
  directed_map[p,q]=(u,w);edge_map.add((u,w));entry[p].add(u);exit[p].add(w)
  paths[(p,q)]+=1
  stage[dot(p,u),dot(p,w),dot(u,w)]+=1
assert len(edge_map)==1440 and edge_map=={(p,q) for p in range(120) for q in nat[p]}
assert all(entry[p]==nat[p] and len(exit[p])==12 for p in range(120))
assert all(exit[p]=={q for q in range(120) if dot(p,q)==(-2,2)} for p in range(120))
for name,P in rom.items():
 assert all(directed_map[P[p],P[q]]==(P[u],P[w]) for (p,q),(u,w) in directed_map.items())
 print(name,'commutes with all 1440 directed chord-to-edge correspondences')
print('1440 directed shadow chords -> 1440 directed native inner edges, bijectively')
print('entry/exit/native-inner angles (doubled-limb dot pairs):',stage)
print('each outer source meets 12 inner nodes at 36 degrees and 12 at 72 degrees')
# H30/H6/H5 clock identities persist on each scaled carrier because scale
# commutes with all left/right isoclinic rotations, but individual clock
# steps are not assumed to be actual subdivided native edges.
def shortest_paths(p,q):
 dist={p:0};counts={p:1};Q=[p]
 for u in Q:
  if u==q:return dist[u],counts[u]
  for w in nat[u]:
   if w not in dist:dist[w]=dist[u]+1;counts[w]=0;Q.append(w)
   if dist[w]==dist[u]+1:counts[w]+=counts[u]
for name,P in rom.items():
 print(name,'scaled carrier native routes per clock step',Counter(shortest_paths(p,P[p]) for p in range(120)))
# F22.1 uses g6=(1-i-j-k)/2, inward inverse of outward S.
F=lookup[(1,0,-1,0,-1,0,-1,0)]
assert dot(e,F)==(2,0) and qpow(F,3)==anti[e] and qpow(F,6)==e
allg6=[g for g in range(120) if dot(e,g)==(2,0)]
stat=Counter()
for g in allg6:
 for p in range(120):
  q=mul(g,p)
  bridges=entry[p]&nat[q]
  assert len(bridges)==3 and q not in entry[p] and q not in exit[p]
  for u in bridges:
   assert u in nat[p] and q in nat[u]
  stat[len(bridges)]+=1
print('H6 golden-helix scale step: 20 generators x 120 sources, three paths each:',stat)
print('F22.1 g6 address',F+1,'inward inverse',inv[F]+1)
# Repeated inward links: h^1 (H10) and h^2 (H5) from direct shadow
# crossings; g6^-1 (H6) from a two-operation bridge.
for h in hs:
 assert qpow(h,5)==anti[e] and qpow(h,10)==e and qpow(h,2*5)==e
print('direct 36-degree scale spiral: five steps -> -phi^-5 q; ten -> phi^-10 q')
print('direct 72-degree scale spiral: five steps -> phi^-5 q')
print('F22.1 inward 60-degree: three steps -> -phi^-3 q; six -> phi^-6 q')
# Compare the actual scale radius threshold of F22.1 under its own stated
# adjacent-copy packing condition. It does not constrain concentric shells.
# 2*phi*phi^-m < 1 iff 2*phi^(1-m) < 1.
def positive(x):
 a,b=x;z=2*a+b
 if z*b>=0:return z>0 or (z==0 and b>0)
 return (z>0)==(z*z>5*b*b)
s=(1,0)
fits=[]
for m in range(1,4):
 if m>1:s=scale(s)
 fits.append(positive((1-2*s[0],-2*s[1])))
assert fits==[False,False,True]
print('F22.1 adjacent-copy packing condition: phi^-1, phi^-2 fail; phi^-3 passes:',fits)
print('PASS: shadow subdivision supplies the complete native inner carrier and exact golden cross-scale links.')
