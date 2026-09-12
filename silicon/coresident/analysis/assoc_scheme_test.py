#!/usr/bin/env python3
"""
Association-scheme test for the 120-icosian carrier.

Relations: partition ordered pairs (x,y) by the inner product <x,y> of the two unit
quaternions (angular distance) -> the natural geometric relation classes (the latitude values).

Scheme test (Bose-Mesner closure): for relation adjacency matrices A_0..A_d,
A_i @ A_j must be an INTEGER combination of the A_k with coefficients (intersection numbers
p^k_ij) that do NOT depend on the base pair. Equivalently, A_i @ A_j is constant on every
relation class. If that holds for all i,j -> it is an association scheme.

Self-contained; needs machine_init.hex (the 120 vertices).
"""
import math, os
import numpy as np
PHI=(1+5**0.5)/2; HERE=os.path.dirname(os.path.abspath(__file__))
def gv(a,b): return a+b*PHI
verts=[]
for line in open(os.path.join(HERE,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]; verts.append(L)
N=len(verts)
# float unit quaternions
V=np.zeros((N,4))
for i,L in enumerate(verts):
    q=np.array([gv(L[0],L[1]),gv(L[2],L[3]),gv(L[4],L[5]),gv(L[6],L[7])])
    V[i]=q/np.linalg.norm(q)
G=V@V.T                                   # inner products
Gr=np.round(G,6)
vals=sorted(set(Gr.flatten()), reverse=True)
rel={v:k for k,v in enumerate(vals)}      # relation index per inner-product value
R=np.vectorize(lambda x: rel[x])(Gr)      # R[x,y] = relation class
d=len(vals)
print(f"points: {N}   relation classes (distinct inner products): {d}")
print("inner-product values -> class size (per row, i.e. |{y: <x,y>=v}|):")
for v in vals:
    # class size should be constant across x for a scheme (regularity)
    sizes=set(int((Gr[x]==v).sum()) for x in range(N))
    print(f"   <x,y>={v:+.5f}  class {rel[v]:2d}  valency {sorted(sizes)}")
A=[ (R==k).astype(np.int64) for k in range(d) ]
assert np.array_equal(A[0], np.eye(N,dtype=np.int64)), "class 0 must be identity"
print()
# Bose-Mesner closure test
ok=True; failures=0
intersection={}
for i in range(d):
    for j in range(d):
        M=A[i]@A[j]
        for k in range(d):
            mask=A[k].astype(bool)
            if mask.any():
                vals_k=M[mask]
                if vals_k.min()!=vals_k.max():
                    ok=False; failures+=1
                else:
                    intersection[(i,j,k)]=int(vals_k[0])
print("ASSOCIATION SCHEME (A_i@A_j constant on every class)?", ok, f"  (violations: {failures})")
if ok:
    print("Bose-Mesner algebra CLOSES -> the carrier is an association scheme with",
          d, "classes.")
    # show a few intersection numbers p^k_ij
    print("sample intersection numbers p^k_ij (i,j,k -> count):")
    shown=0
    for (i,j,k),p in intersection.items():
        if p>0 and k not in (0,) and shown<12:
            print(f"   p^{k}_{{{i},{j}}} = {p}"); shown+=1
