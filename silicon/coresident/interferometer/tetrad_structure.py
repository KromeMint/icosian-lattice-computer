#!/usr/bin/env python3
# The QUANTUM-BLOCK / TETRAD structure: characterize the object both KS-contextuality and the Gleason-gap
# live on. 60 rays (600-cell up to sign), orthogonal tetrads = 4D measurement bases (contexts).
#   - orthogonality-graph degree per ray
#   - tetrads per ray (design regularity)
#   - context-overlap: how pairs of tetrads share rays (0/1/2) -- the interlock that makes it contextual
#   - do the 75 tetrads bundle into disjoint orthonormal frames (partition of the rays)?
import math, itertools, numpy as np
PHI=(1+5**0.5)/2
V=[]
for line in open("machine_init.hex"):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        w=L[0]+L[1]*PHI;x=L[2]+L[3]*PHI;y=L[4]+L[5]*PHI;z=L[6]+L[7]*PHI
        n=math.sqrt(w*w+x*x+y*y+z*z); V.append((w/n,x/n,y/n,z/n))
def canon(v):
    s=tuple(v) if tuple(v)>=tuple(-c for c in v) else tuple(-c for c in v)
    return tuple(round(c,6) for c in s)
rays=list({canon(v):np.array(v) for v in V}.values()); n=len(rays)
orth=[[abs(float(rays[a]@rays[b]))<1e-6 for b in range(n)] for a in range(n)]
deg=[sum(orth[a]) for a in range(n)]
tets=set()
for a in range(n):
    nb=[b for b in range(n) if b!=a and orth[a][b]]
    for b,c,d in itertools.combinations(nb,3):
        if orth[b][c] and orth[b][d] and orth[c][d]: tets.add(tuple(sorted((a,b,c,d))))
tets=sorted(tets); T=len(tets)
tpr=[sum(1 for t in tets if r in t) for r in range(n)]
print(f"rays={n}  orthogonal tetrads (contexts)={T}")
print(f"orthogonality-graph degree per ray: min={min(deg)} max={max(deg)} (each ray orthogonal to this many)")
print(f"tetrads per ray: min={min(tpr)} max={max(tpr)} mean={sum(tpr)/n:.2f}   ({'REGULAR design' if min(tpr)==max(tpr) else 'irregular'})")
# context overlap: pairwise shared rays
from collections import Counter
ov=Counter()
for i in range(T):
    si=set(tets[i])
    for j in range(i+1,T):
        ov[len(si & set(tets[j]))]+=1
print(f"context-overlap (shared rays between tetrad pairs): {dict(sorted(ov.items()))}")
print("   (share-1 pairs are the KS interlock: a ray forced 0/1 in one context propagates to another)")
# do the tetrads bundle into disjoint frames (partitions of all 60 rays into 15 orthonormal 4-frames)?
# greedy: find a maximal set of pairwise ray-disjoint tetrads
def disjoint_bundle(start):
    used=set(); bundle=[]
    order=[start]+[i for i in range(T) if i!=start]
    for i in order:
        if not (set(tets[i]) & used): bundle.append(i); used|=set(tets[i])
    return bundle,used
b,used=disjoint_bundle(0)
print(f"greedy disjoint tetrad bundle: {len(b)} tetrads covering {len(used)}/{n} rays  ({'PARTITION (a full frame set)' if len(used)==n else 'partial'})")
# how many distinct full partitions? count via how many tetrads are ray-disjoint from tetrad 0
d0=[j for j in range(T) if not (set(tets[0]) & set(tets[j]))]
print(f"tetrads ray-disjoint from tetrad#0: {len(d0)}  (candidates to co-bundle with it)")
print(f"=> {n} rays, {T} contexts, {sum(tpr)//n} contexts/ray: a highly symmetric block design; the share-1")
print(f"   overlaps are the contextual interlock, and the design's richness is why KS bites but 75 tetrads")
print(f"   under-determine Gleason (need the continuum).")
