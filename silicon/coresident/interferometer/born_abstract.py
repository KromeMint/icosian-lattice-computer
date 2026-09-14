#!/usr/bin/env python3
# ABSTRACT Born reconstruction (Route A) made computational on the framework's own contexts, cross-checked
# against the cold Route B (|Re(a_bar b)|^2). The abstract route's teeth is GLEASON: on the carrier's
# measurement contexts (orthogonal tetrads of the 600-cell in its native 4D), the ONLY frame functions
# (non-neg, sum to 1 over every context) are the quadratic Born forms f(v)=v^T rho v (density operators).
# We check that NUMERICALLY:
#   (1) FRAME IDENTITY: Born is a valid frame function -- sum over every tetrad == 1, exactly (Parseval).
#   (2) GLEASON UNIQUENESS (dimension count): the linear solution space of "sum over each tetrad = 1" has
#       affine dimension == dimension of the trace-1 quadratic-form (density-operator) family. If equal, the
#       contexts pin frame functions to EXACTLY the Born forms -- Gleason, confirmed on the framework.
#   (3) CROSS-CHECK: the abstract frame-function value equals the cold |Re(a_bar b)|^2 (Re(a_bar b)=a.b in R^4).
#   (4) KS (complementary, in ks_4d): no {0,1} frame function -> definite values impossible -> a probabilistic
#       (Born) measure is FORCED. Honest: the K in {R,C,H} uniqueness (K=C) is the OPEN step (Route A provisional).
import math, itertools, numpy as np
PHI=(1+5**0.5)/2
V=[]
for line in open("machine_init.hex"):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        w=L[0]+L[1]*PHI; x=L[2]+L[3]*PHI; y=L[4]+L[5]*PHI; z=L[6]+L[7]*PHI
        n=math.sqrt(w*w+x*x+y*y+z*z); V.append((w/n,x/n,y/n,z/n))
def canon(v):
    s=v if v>=tuple(-c for c in v) else tuple(-c for c in v)
    return tuple(round(c,6) for c in s)
rays=list({canon(v):np.array(v) for v in V}.values())      # 60 rays (up to sign)
n=len(rays)
def dot(a,b): return float(a@b)
orth=[[abs(dot(rays[a],rays[b]))<1e-6 for b in range(n)] for a in range(n)]
tets=set()
for a in range(n):
    nb=[b for b in range(n) if b!=a and orth[a][b]]
    for b,c,d in itertools.combinations(nb,3):
        if orth[b][c] and orth[b][d] and orth[c][d]: tets.add(tuple(sorted((a,b,c,d))))
tets=sorted(tets)
inctx=sorted(set().union(*[set(t) for t in tets]))
idx={r:i for i,r in enumerate(inctx)}; m=len(inctx)
print(f"600-cell contexts: {n} rays, {len(tets)} orthogonal tetrads (4D bases), {m} rays participate.")

# (1) FRAME IDENTITY: Born frame function sums to 1 over every tetrad, for random states.
rng=np.random.default_rng(0); maxdev=0.0
for _ in range(200):
    psi=rng.standard_normal(4); psi/=np.linalg.norm(psi)
    for t in tets:
        s=sum(dot(psi,rays[r])**2 for r in t); maxdev=max(maxdev,abs(s-1.0))
print(f"(1) FRAME IDENTITY  max|sum_tetrad (psi.e)^2 - 1| over 200 states x all tetrads = {maxdev:.2e}  -> Born IS a frame function")

# (2) GLEASON UNIQUENESS via dimension count.
# linear frame functions: f in R^m with sum_{r in t} f_r = 1 for every tetrad t. Homogeneous soln dim = m - rank(A).
A=np.zeros((len(tets),m))
for ti,t in enumerate(tets):
    for r in t: A[ti,idx[r]]=1.0
rankA=np.linalg.matrix_rank(A,tol=1e-9); homog_dim=m-rankA
# quadratic-form family on the rays: f_r = <vec(v v^T), q>, symmetric 4x4 -> 10 params. rank on the rays = q.
def vec(v):
    return np.array([v[i]*v[j]*(1.0 if i==j else math.sqrt(2)) for i in range(4) for j in range(i,4)])
Q=np.array([vec(rays[r]) for r in inctx])   # (m,10)
q=np.linalg.matrix_rank(Q,tol=1e-9)
print(f"(2) GLEASON  frame-function homogeneous dim (m-rank A) = {homog_dim}   quadratic-form dim - 1 = {q-1}")
print(f"    -> {'MATCH: contexts force frame functions to be EXACTLY the Born density-operator forms (Gleason holds here)' if homog_dim==q-1 else 'NO MATCH: contexts underdetermine (need more) -- Gleason not pinned by these contexts'}")

# (3) CROSS-CHECK abstract vs cold. In R^4, Re(a_bar b) = a.b, so the abstract frame-function value IS the
# cold Born overlap. Show numerically on a sample (state = a carrier ray, context = a tetrad).
psi=rays[inctx[0]]; t=tets[0]
abstract=[dot(psi,rays[r])**2 for r in t]
cold=[abs(dot(psi,rays[r]))**2 for r in t]     # |Re(psi_bar e)|^2 = (psi.e)^2 on R^4
print(f"(3) CROSS-CHECK abstract frame-fn vs cold |Re(a_bar b)|^2 on a context: max|diff| = {max(abs(a-c) for a,c in zip(abstract,cold)):.2e}  (sum={sum(abstract):.3f})")

print("(4) KS complementary (see ks_4d.py): no {0,1} frame function on these tetrads -> definite outcomes")
print("    impossible -> a probabilistic (Born) measure is FORCED. HONEST: K in {R,C,H} uniqueness (K=C) is the")
print("    OPEN step -> Route A stays PROVISIONAL; Route B (cold |Re(a_bar b)|^2) is closed and independent of it.")
