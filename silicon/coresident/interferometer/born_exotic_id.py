#!/usr/bin/env python3
# WHAT is the exotic 9-dim (non-Born) frame-function space? Test "is it the inverse?" two ways:
#  (a) INVERSE/CONJUGATE map v->v_bar (=q^{-1} for unit q): does it send the Born space to the exotic space?
#  (b) HARMONIC DEGREE: Born = degree-2 (quadratic). Is exotic degree-2 too, or genuinely degree-4 (higher)?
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
raymap={}; rays=[]
for v in V:
    c=canon(v)
    if c not in raymap: raymap[c]=len(rays); rays.append(np.array(v))
n=len(rays)
orth=[[abs(float(rays[a]@rays[b]))<1e-6 for b in range(n)] for a in range(n)]
tets=set()
for a in range(n):
    nb=[b for b in range(n) if b!=a and orth[a][b]]
    for b,c,d in itertools.combinations(nb,3):
        if orth[b][c] and orth[b][d] and orth[c][d]: tets.add(tuple(sorted((a,b,c,d))))
tets=sorted(tets)
A=np.zeros((len(tets),n))
for ti,t in enumerate(tets):
    for r in t: A[ti,r]=1.0
_,_,Vt=np.linalg.svd(A); rankA=int((np.linalg.svd(A,compute_uv=False)>1e-9).sum())
H0=Vt[rankA:].T                                             # nullspace(A), dim 18
def formvec(rho): return np.array([float(rays[r]@rho@rays[r]) for r in range(n)])
TL=[]
for i in range(3):
    rho=np.zeros((4,4)); rho[i,i]=1; rho[3,3]=-1; TL.append(formvec(rho))
for (i,j) in [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]:
    rho=np.zeros((4,4)); rho[i,j]=rho[j,i]=1; TL.append(formvec(rho))
QT=np.linalg.svd(np.array(TL).T,full_matrices=False)[0][:, :9]     # Born (quadratic-traceless), ON, dim 9
Hres=H0 - QT@(QT.T@H0); EX=np.linalg.svd(Hres,full_matrices=False)[0][:, :9]   # exotic, ON, dim 9
def frac_in(space, vecs):                                   # fraction of vecs' norm lying in `space`
    P=space@space.T; return np.linalg.norm(P@vecs)/np.linalg.norm(vecs)

# (a) INVERSE / CONJUGATE map on rays: v -> v_bar = (w,-x,-y,-z)
cperm=np.zeros(n,dtype=int)
for r in range(n):
    w,x,y,z=rays[r]; cperm[r]=raymap[canon((w,-x,-y,-z))]
QTc = QT[cperm,:]                                           # Born space relabeled by conjugation
print("(a) INVERSE/CONJUGATE map v->v_bar:")
print(f"    conjugated-Born lands in Born space:   {frac_in(QT, QTc):.3f}   (1.0 => conjugation preserves Born)")
print(f"    conjugated-Born lands in exotic space: {frac_in(EX, QTc):.3f}   (1.0 => exotic IS the inverse of Born)")

# (b) HARMONIC DEGREE of Born vs exotic
def monos(deg):
    idx=[t for t in itertools.combinations_with_replacement(range(4),deg)]
    M=np.zeros((n,len(idx)))
    for r in range(n):
        v=rays[r]
        for k,t in enumerate(idx):
            p=1.0
            for a in t: p*=v[a]
            M[r,k]=p
    return M
D2=np.linalg.svd(monos(2),full_matrices=False)[0]; D2=D2[:, :int((np.linalg.svd(monos(2),compute_uv=False)>1e-9).sum())]
M4=np.hstack([monos(2),monos(4)]); D4=np.linalg.svd(M4,full_matrices=False)[0]; D4=D4[:, :int((np.linalg.svd(M4,compute_uv=False)>1e-9).sum())]
print("(b) HARMONIC DEGREE (fraction of each space captured):")
print(f"    Born   in deg<=2 span: {frac_in(D2,QT):.3f}   in deg<=4 span: {frac_in(D4,QT):.3f}")
print(f"    exotic in deg<=2 span: {frac_in(D2,EX):.3f}   in deg<=4 span: {frac_in(D4,EX):.3f}")
print("    -> exotic ~0 in deg<=2 but ~1 in deg<=4  => it is a genuine DEGREE-4 (higher-harmonic) structure, not the inverse of Born.")

# (c) CHIRAL / LAG ray-permutations from the carrier clocks: LEFT(p5), RIGHT(p6), DIAG=tick(p30). Lag = powers of DIAG.
def loadp(fn): return [int(x,16) for x in open(fn).read().split()]
nr=[raymap[canon(tuple(V[i]))] for i in range(len(V))]          # node(machine_init order) -> ray
def rayperm(nodeperm):
    rp=[-1]*n
    for node in range(len(V)):
        r=nr[node]
        if rp[r]==-1: rp[r]=nr[nodeperm[node]]
    return np.array(rp)
print("(c) CHIRAL/LAG ray-actions (O(4) rotations -> should PRESERVE degree, i.e. keep Born in Born):")
for name,fn in [('LEFT (p5)','rom_left.hex'),('RIGHT(p6)','rom_right.hex'),('DIAG (p30)','rom_tick.hex')]:
    rp=rayperm(loadp(fn)); QTp=QT[rp,:]; EXp=EX[rp,:]
    print(f"    {name}: Born->Born {frac_in(QT,QTp):.3f}  Born->exotic {frac_in(EX,QTp):.3f}   |  exotic stays exotic {frac_in(EX,EXp):.3f}")
print("    -> all keep Born in Born and exotic in exotic => no left/right/diag/lag maps Born to the exotic; the")
print("       exotic is a degree-4 companion the chiral+lag actions act WITHIN, not the (chiral or lag) inverse of Born.")
