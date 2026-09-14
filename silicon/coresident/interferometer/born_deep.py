#!/usr/bin/env python3
# DEEP inspection of the abstract-Born (Gleason) result. The prior 18-vs-9 was a LINEAR dimension count and
# IGNORED non-negativity. Gleason's actual content: NON-NEGATIVE frame functions are quadratic (Born). So the
# real question is whether the 9 "exotic" (non-quadratic) frame-function directions can stay >=0, or whether
# positivity kills them and Born is forced after all. Steps:
#   1. robust ranks (SVD gaps) for A (context incidence) and Q (quadratic forms on rays).
#   2. containment: quadratic-traceless (9) subset of nullspace(A) (18)  -> residual ~0.
#   3. extract the exotic complement (9-dim, non-quadratic frame functions).
#   4. POSITIVITY LP: does a NON-NEGATIVE frame function with nonzero exotic content exist? If yes, the carrier
#      genuinely admits non-Born probability measures (Route A provisional even WITH positivity). If the exotic
#      part is forced to 0 by 0<=f<=1, positivity closes it -> Born unique on the carrier.
import math, itertools, numpy as np
from scipy.optimize import linprog
PHI=(1+5**0.5)/2
V=[]
for line in open("machine_init.hex"):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        w=L[0]+L[1]*PHI;x=L[2]+L[3]*PHI;y=L[4]+L[5]*PHI;z=L[6]+L[7]*PHI
        n=math.sqrt(w*w+x*x+y*y+z*z); V.append((w/n,x/n,y/n,z/n))
def canon(v):
    s=v if v>=tuple(-c for c in v) else tuple(-c for c in v)
    return tuple(round(c,6) for c in s)
rays=list({canon(v):np.array(v) for v in V}.values()); n=len(rays)
orth=[[abs(float(rays[a]@rays[b]))<1e-6 for b in range(n)] for a in range(n)]
tets=set()
for a in range(n):
    nb=[b for b in range(n) if b!=a and orth[a][b]]
    for b,c,d in itertools.combinations(nb,3):
        if orth[b][c] and orth[b][d] and orth[c][d]: tets.add(tuple(sorted((a,b,c,d))))
tets=sorted(tets); m=n
A=np.zeros((len(tets),m))
for ti,t in enumerate(tets):
    for r in t: A[ti,r]=1.0
# 1. robust ranks via SVD
sA=np.linalg.svd(A,compute_uv=False)
rankA=int((sA>1e-9).sum()); H0dim=m-rankA
def vec(v): return np.array([v[i]*v[j]*(1.0 if i==j else math.sqrt(2)) for i in range(4) for j in range(i,4)])
Qm=np.array([vec(rays[r]) for r in range(m)])           # (60,10) quadratic forms sampled on rays
sQ=np.linalg.svd(Qm,compute_uv=False); qrank=int((sQ>1e-9).sum())
print(f"rays={n} tetrads={len(tets)}")
print(f"1. SVD ranks: rank(A)={rankA} (sv gap {sA[rankA-1]:.3f} -> {sA[rankA]:.1e})  nullspace(A)=H0 dim={H0dim}")
print(f"   quadratic-form rank q={qrank} (sv gap {sQ[qrank-1]:.3f} -> {sQ[qrank] if qrank<len(sQ) else 0:.1e})  Born homog dim=q-1={qrank-1}")
# 2. H0 basis (nullspace of A), and quadratic-traceless subspace QT
_,_,Vt=np.linalg.svd(A); H0=Vt[rankA:].T                 # (60,H0dim) orthonormal columns span nullspace(A)
# traceless symmetric forms: 9-dim; build f-vectors, project to check they lie in H0
def formvec(rho): return np.array([float(rays[r]@rho@rays[r]) for r in range(m)])
basisTL=[]
for (i,j) in [(0,0),(1,1),(2,2)]:                        # diag traceless: e_ii - e_33 (3-> use 3 independent)
    rho=np.zeros((4,4)); rho[i,i]=1; rho[3,3]=-1 if i<3 else 0
    if i<3: basisTL.append(formvec(rho))
for (i,j) in [(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]:      # off-diag symmetric (6): traceless already
    rho=np.zeros((4,4)); rho[i,j]=1; rho[j,i]=1; basisTL.append(formvec(rho))
QT=np.array(basisTL).T                                    # (60, 9)
# containment residual: project QT onto H0, measure leftover
P=H0@H0.T                                                 # projector onto nullspace(A)
resid=np.linalg.norm(QT - P@QT)/np.linalg.norm(QT)
qtdim=int((np.linalg.svd(QT,compute_uv=False)>1e-9).sum())
print(f"2. quadratic-traceless dim={qtdim}; containment in H0: relative residual={resid:.2e}  ({'INSIDE H0' if resid<1e-9 else 'NOT fully inside'})")
# 3. exotic complement within H0 (orthogonal to QT)
Uqt=np.linalg.svd(QT,full_matrices=False)[0][:, :qtdim]   # ON basis of QT in R^60
Hproj = H0@H0.T
# exotic = vectors in H0 orthogonal to QT
M = np.hstack([Uqt, H0])
# build exotic basis: nullspace-complement; take H0, remove QT component
Hres = H0 - Uqt@(Uqt.T@H0)
ue,se,_=np.linalg.svd(Hres,full_matrices=False)
exdim=int((se>1e-9).sum()); EX=ue[:,:exdim]               # (60, exdim) ON exotic directions
print(f"3. exotic (non-quadratic) frame-fn directions in H0: dim={exdim}  (= H0dim {H0dim} - QT {qtdim})")
# 4. POSITIVITY LP. frame fn f = 1/4 + h, h in H0. constraints 0<=f<=1  => -1/4<=h<=3/4 elementwise.
#    parametrize h = H0 @ y (y in R^H0dim). maximize alignment with an exotic direction.
#    test each exotic direction: max c^T y s.t. -1/4 <= (H0 y)_r <= 3/4 ; c = H0^T @ EX[:,k]
best=0.0; witness=None
for k in range(exdim):
    c = H0.T @ EX[:,k]                                    # exotic-k coordinate in y-space
    # linprog minimizes; maximize c^T y  == minimize -c^T y
    A_ub = np.vstack([H0, -H0]); b_ub = np.concatenate([np.full(m,0.75), np.full(m,0.25)])
    res = linprog(-c, A_ub=A_ub, b_ub=b_ub, bounds=[(None,None)]*H0.shape[1], method='highs')
    if res.success:
        val = c@res.x
        if val>best: best=val; witness=H0@res.x
print(f"4. POSITIVITY LP: max exotic component of a NON-NEGATIVE frame function = {best:.4f}")
if witness is not None and best>1e-4:
    f = 0.25 + witness
    # verify: non-negative, sums to 1 per tetrad, and NOT quadratic (residual off the quadratic family)
    fmin=f.min(); sums=[sum(f[r] for r in t) for t in tets]
    qfit = np.linalg.lstsq(Qm, f, rcond=None)[0]; qres=np.linalg.norm(Qm@qfit - f)
    print(f"   -> EXISTS a non-Born non-negative frame function: min f={fmin:.4f}, tetrad-sums in [{min(sums):.4f},{max(sums):.4f}],")
    print(f"      residual off the quadratic(Born) family = {qres:.4f}  ({'NOT a density operator => genuine non-Born measure' if qres>1e-4 else 'actually quadratic'})")
    print("   VERDICT: the carrier's finite contexts admit non-Born probability measures -> Route A stays PROVISIONAL even WITH positivity.")
else:
    print("   -> exotic part forced ~0 by non-negativity: positivity picks out the Born family -> uniqueness CLOSES on the carrier.")
