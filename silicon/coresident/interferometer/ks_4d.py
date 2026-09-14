#!/usr/bin/env python3
# #1 REDONE natively: Kochen-Specker on the carrier IN ITS OWN DIMENSION (4D). The 120 icosians are the
# 600-cell vertices on S^3; the earlier 3D projection destroyed the structure. Rays = the 120 unit
# quaternions up to sign (60 rays). A "context" = an orthogonal TETRAD (4 mutually orthogonal rays = a
# 4D basis). KS: assign f(ray) in {0,1} with exactly one 1 per tetrad and no two orthogonal rays both 1.
# No such coloring => state-independent contextuality NATIVE to the carrier, in 4D.
import math, itertools
PHI=(1+5**0.5)/2
V=[]
for line in open("machine_init.hex"):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        w=L[0]+L[1]*PHI; x=L[2]+L[3]*PHI; y=L[4]+L[5]*PHI; z=L[6]+L[7]*PHI
        nrm=math.sqrt(w*w+x*x+y*y+z*z); V.append((w/nrm,x/nrm,y/nrm,z/nrm))
def dot(a,b): return sum(a[i]*b[i] for i in range(4))
# dedup up to sign -> rays
def canon(v):
    s=v if v>=tuple(-c for c in v) else tuple(-c for c in v)
    return tuple(round(c,6) for c in s)
R=list({canon(v):v for v in V}.values())
n=len(R)
orth=[[abs(dot(R[a],R[b]))<1e-6 for b in range(n)] for a in range(n)]
# orthogonal tetrads = 4-cliques in the orthogonality graph
pairs=[(a,b) for a in range(n) for b in range(a+1,n) if orth[a][b]]
tets=[]
for a in range(n):
    nb=[b for b in range(n) if b!=a and orth[a][b]]
    for b,c,d in itertools.combinations(nb,3):
        if orth[b][c] and orth[b][d] and orth[c][d]: tets.append(tuple(sorted((a,b,c,d))))
tets=list(set(tets))
print(f"[#1 KS 4D] rays={n}  orthogonal pairs={len(pairs)}  orthogonal tetrads (bases)={len(tets)}")
# only rays that appear in >=1 tetrad matter; restrict
inctx=set()
for t in tets: inctx|=set(t)
print(f"           rays participating in a basis: {len(inctx)}")
# KS colorability search: exactly one 1 per tetrad; orthogonal rays not both 1
tets_of=[[] for _ in range(n)]
for ti,t in enumerate(tets):
    for r in t: tets_of[r].append(ti)
val={}
order=sorted(inctx, key=lambda r:-len(tets_of[r]))
found=[False]; ones=[0]*len(tets)   # count of 1s assigned per tetrad
assigned=[0]*len(tets)
def bt(pos):
    if found[0]: return
    if pos==len(order):
        if all(ones[ti]==1 for ti in range(len(tets))): found[0]=True
        return
    r=order[pos]
    for v in (1,0):
        ok=True
        if v==1:
            for b in range(n):
                if orth[r][b] and val.get(b)==1: ok=False; break
        if not ok: continue
        # tetrad constraints
        bad=False
        for ti in tets_of[r]:
            no=ones[ti]+ (1 if v==1 else 0)
            na=assigned[ti]+1
            if no>1: bad=True; break
            if na==4 and no!=1: bad=True; break
        if bad: continue
        val[r]=v
        for ti in tets_of[r]:
            ones[ti]+= (1 if v==1 else 0); assigned[ti]+=1
        bt(pos+1)
        for ti in tets_of[r]:
            ones[ti]-= (1 if v==1 else 0); assigned[ti]-=1
        del val[r]
        if found[0]: return
bt(0)
print(f"           KS coloring exists? {found[0]}  -> "
      f"{'COLORABLE' if found[0] else 'UNCOLORABLE = Kochen-Specker contextuality NATIVE to the carrier (4D), no injection'}")
