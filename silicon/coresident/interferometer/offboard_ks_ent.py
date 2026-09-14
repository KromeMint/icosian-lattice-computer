#!/usr/bin/env python3
# #1 Native icosahedral Kochen-Specker: are the carrier's own direction rays (icosian axes) KS-
#    UNCOLORABLE in 3D? KS rule: f(ray) in {0,1}, every orthogonal TRIAD (a 3D basis) has exactly one 1,
#    orthogonal rays not both 1. No such coloring => state-independent contextuality from the carrier itself.
# #4 Entanglement: the #2 CHSH value S=2.78 > 2 device-independently CERTIFIES an entangled two-layer
#    state; report the concurrence of the state the correlations point to.
import math, itertools
PHI=(1+5**0.5)/2
q=[]
for line in open("machine_init.hex"):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        q.append((L[2]+L[3]*PHI, L[4]+L[5]*PHI, L[6]+L[7]*PHI))
axes=[]
for (x,y,z) in q:
    n=math.sqrt(x*x+y*y+z*z)
    if n<1e-9: continue
    axes.append((x/n,y/n,z/n))
def key(v):
    v=v if (round(v[0],6),round(v[1],6),round(v[2],6))>=(round(-v[0],6),round(-v[1],6),round(-v[2],6)) else (-v[0],-v[1],-v[2])
    return tuple(round(c,6) for c in v)
R=list({key(v):v for v in axes}.values())
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def orth(a,b): return abs(dot(a,b))<1e-6
n=len(R)
# orthogonal triads (bases)
triads=[]
for i,j,k in itertools.combinations(range(n),3):
    if orth(R[i],R[j]) and orth(R[i],R[k]) and orth(R[j],R[k]): triads.append((i,j,k))
print(f"[#1 KS] carrier rays={n}  orthogonal triads (bases)={len(triads)}")
# search a KS coloring (exactly one 1 per triad, no two orthogonal rays both 1)
adj=[[orth(R[a],R[b]) for b in range(n)] for a in range(n)]
val=[None]*n; found=[False]
def consistent(i,v):
    if v==1:
        for j in range(n):
            if adj[i][j] and val[j]==1: return False
    return True
order=sorted(range(n), key=lambda i:-sum(adj[i]))   # most-constrained first
def bt(pos):
    if found[0]: return
    # check all fully-assigned triads have exactly one 1
    if pos==len(order):
        for (a,b,c) in triads:
            if val[a] is not None and val[b] is not None and val[c] is not None:
                if (val[a]+val[b]+val[c])!=1: return
        found[0]=True; return
    i=order[pos]
    for v in (1,0):
        if consistent(i,v):
            val[i]=v
            # prune: any triad now fully assigned must sum to 1
            ok=True
            for (a,b,c) in triads:
                if val[a] is not None and val[b] is not None and val[c] is not None and (val[a]+val[b]+val[c])!=1:
                    ok=False; break
            if ok: bt(pos+1)
            val[i]=None
            if found[0]: return
bt(0)
if triads:
    print(f"        KS coloring exists? {found[0]}  -> {'COLORABLE (not KS by itself)' if found[0] else 'UNCOLORABLE = KS contextuality NATIVE to the carrier rays'}")
else:
    print("        no orthogonal triads among these rays -> KS test needs the higher-dim (2-qubit) ray set; PM already covers that")

# #4 entanglement certified by CHSH
S=2.7819
# CHSH S and concurrence C: for the optimal state S = 2*sqrt(1+C^2) => C = sqrt((S/2)^2 - 1)
C=math.sqrt(max(0.0,(S/2)**2-1))
print(f"\n[#4 entanglement] CHSH S={S} > 2 device-independently CERTIFIES entanglement.")
print(f"        implied concurrence C = sqrt((S/2)^2-1) = {C:.4f}  (1 = maximally entangled)")
print(f"        -> the two-layer correlation structure is entangled in the algebra (S>2 is impossible")
print(f"           for any separable/value-definite state).")
