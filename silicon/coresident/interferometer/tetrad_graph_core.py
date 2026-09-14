#!/usr/bin/env python3
# (1) CONTEXT-INTERLOCK GRAPH: 75 tetrads = nodes, edge = share exactly 1 ray. Regular? strongly-regular?
# (2) MINIMAL UNCOLORABLE CORE: smallest irreducible sub-set of tetrads still KS-uncolorable.
import math, itertools, numpy as np, sys
sys.setrecursionlimit(100000)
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
tets=set()
for a in range(n):
    nb=[b for b in range(n) if b!=a and orth[a][b]]
    for b,c,d in itertools.combinations(nb,3):
        if orth[b][c] and orth[b][d] and orth[c][d]: tets.add(tuple(sorted((a,b,c,d))))
tets=sorted(tets); T=len(tets); tset=[set(t) for t in tets]

# ---- (1) interlock graph ----
Adj=np.zeros((T,T),int)
for i in range(T):
    for j in range(i+1,T):
        if len(tset[i]&tset[j])==1: Adj[i,j]=Adj[j,i]=1
deg=Adj.sum(1)
ev=np.linalg.eigvalsh(Adj.astype(float)); evr=np.round(ev,6)
uniq=sorted(set(np.round(ev,4)), reverse=True)
# strongly-regular check: lambda (common nbrs of adjacent), mu (common nbrs of non-adjacent)
lam=set(); mu=set()
for i in range(T):
    for j in range(i+1,T):
        c=int(Adj[i]@Adj[j])
        (lam if Adj[i,j] else mu).add(c)
print("=== (1) CONTEXT-INTERLOCK GRAPH ===")
print(f"nodes(tetrads)={T} edges={Adj.sum()//2}  degree: min={deg.min()} max={deg.max()} ({'k-REGULAR' if deg.min()==deg.max() else 'irregular'})")
print(f"distinct adjacency eigenvalues: {uniq}  ({len(uniq)} distinct -> {'STRONGLY REGULAR (3 eigenvalues)' if len(uniq)==3 else 'not SRG by eigenvalue count'})")
print(f"lambda(adjacent common nbrs)={sorted(lam)}  mu(non-adjacent common nbrs)={sorted(mu)}")
if deg.min()==deg.max() and len(lam)==1 and len(mu)==1:
    print(f"   -> SRG({T},{deg.min()},{list(lam)[0]},{list(mu)[0]}) : a strongly regular graph.")

# ---- (2) minimal uncolorable core ----
def colorable(sub_idx):
    subt=[tets[i] for i in sub_idx]
    invol=sorted(set().union(*[set(t) for t in subt])) if subt else []
    val={r:None for r in invol}
    orth_inv={r:[s for s in invol if s!=r and orth[r][s]] for r in invol}
    def assign(r,v,trail):
        if val[r]==v: return True
        if val[r] is not None: return False
        val[r]=v; trail.append(r)
        if v==1:
            for s in orth_inv[r]:
                if not assign(s,0,trail): return False
        return True
    def rec(k):
        if k==len(subt): return True
        t=subt[k]
        ones=[r for r in t if val[r]==1]
        if len(ones)==1: return rec(k+1)
        if len(ones)>1: return False
        for r in t:                                   # try r as the single 1
            if val[r]==0: continue
            trail=[]
            if assign(r,1,trail) and all(val[x]!=1 or x==r for x in t if x in t and val[x]==1) and rec(k+1):
                return True
            for x in trail: val[x]=None
        return False
    return rec(0)
assert not colorable(list(range(T))), "full set should be uncolorable"
core=list(range(T))
removed=0
for t in list(range(T)):
    if t not in core: continue
    trial=[x for x in core if x!=t]
    if not colorable(trial): core=trial; removed+=1
rays_in_core=sorted(set().union(*[set(tets[i]) for i in core]))
print("\n=== (2) MINIMAL UNCOLORABLE CORE ===")
print(f"start {T} tetrads (uncolorable) -> removed {removed} -> irreducible core = {len(core)} tetrads on {len(rays_in_core)} rays")
print(f"   every tetrad in the core is essential (removing any one makes it colorable). core tetrads: {core}")
