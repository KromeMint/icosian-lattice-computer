#!/usr/bin/env python3
# TRUE seam read: the tick C (order 30) does NOT fix Q8 pointwise, so "Q8 invariant across lag" was
# the wrong prediction (sweep_seam.py). The framework seam is the SCALAR ALPHABET carried by each
# tick-loop: Q8-loops vs phi-loops carry distinguishable overlap values (as interferometer-72 saw).
# This partitions the 120 nodes into their tick-loops (extracted from the capture itself at lag=1),
# then compares the alphabet each loop-class carries. Firing negative control = random partition.
import csv, math, sys, random
from collections import defaultdict
PHI=(1+5**0.5)/2
verts=[]
for line in open("machine_init.hex"):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]; verts.append(L)
def uvec(L):
    v=[L[0]+L[1]*PHI,L[2]+L[3]*PHI,L[4]+L[5]*PHI,L[6]+L[7]*PHI]; n=math.sqrt(sum(x*x for x in v)) or 1.0
    return [x/n for x in v]
U=[uvec(L) for L in verts]
def ov(a,b): return round(sum(U[a][k]*U[b][k] for k in range(4)),4) if (a<120 and b<120) else None

fn=sys.argv[1] if len(sys.argv)>1 else "sweep_capture_silicon.csv"
rows=list(csv.DictReader(open(fn)))
def col(name):
    for k in rows[0]:
        if k.strip().lower().startswith(name): return k
CL={n:col(n) for n in ["lag","node","rd_base","rd_lag"]}
def I(x):
    x=x.strip()
    try: return int(x,16)
    except:
        try: return int(x)
        except: return None
# gather ov per (node,lag); and the permutation P from lag==1
byn=defaultdict(dict)   # node -> {lag: ov}
P={}                    # node -> lag-1 label  (one step of the tick)
ident_ok=True
for r in rows:
    lag=I(r[CL["lag"]]); node=I(r[CL["node"]]); b=I(r[CL["rd_base"]]); l=I(r[CL["rd_lag"]])
    if None in (lag,node,b,l): continue
    if lag==0 and b!=l: ident_ok=False         # C^0 must be identity (base==lag)
    if b!=node: ident_ok=False                  # base arm frozen at seed => base label == node
    o=ov(node,l)
    if o is not None: byn[node][lag]=o
    if lag==1: P[node]=l
print(f"nodes={len(byn)}  identity@lag0 & frozen-base OK? {ident_ok}")

# orbits (tick-loops) of P
seen=set(); loops=[]
for s in range(120):
    if s in seen or s not in P: continue
    orb=[]; x=s
    while x not in seen:
        seen.add(x); orb.append(x); x=P.get(x,x)
    loops.append(orb)
print(f"tick-loops: count={len(loops)} sizes={sorted(len(o) for o in loops)}")

Q8={0,45,58,59,60,61,74,119}
def loop_alpha(orb):
    a=set()
    for n in orb:
        a|=set(byn[n].values())
    return a
q8_loops=[o for o in loops if set(o)&Q8]
phi_loops=[o for o in loops if not(set(o)&Q8)]
Aq=set().union(*[loop_alpha(o) for o in q8_loops]) if q8_loops else set()
Ap=set().union(*[loop_alpha(o) for o in phi_loops]) if phi_loops else set()
print(f"Q8-loops={len(q8_loops)} (nodes {sum(len(o) for o in q8_loops)})  phi-loops={len(phi_loops)} (nodes {sum(len(o) for o in phi_loops)})")
print(f"  Q8-loop alphabet : {sorted(Aq)}")
print(f"  phi-loop alphabet: {sorted(Ap)}")
print(f"  ONLY in Q8-loops : {sorted(Aq-Ap)}")
print(f"  ONLY in phi-loops: {sorted(Ap-Aq)}")
seam = (Aq!=Ap)
print(f"SEAM (loop classes carry distinct alphabets)? {seam}  symmetric-diff={sorted((Aq-Ap)|(Ap-Aq))}")

# firing negative control: random partition of nodes into same-size classes, 200 trials
allnodes=list(byn.keys()); nq=sum(len(o) for o in q8_loops)
random.seed(0); hits=0; T=200
for _ in range(T):
    random.shuffle(allnodes)
    ga=set().union(*[set(byn[n].values()) for n in allnodes[:nq]])
    pa=set().union(*[set(byn[n].values()) for n in allnodes[nq:]])
    if ga!=pa: hits+=1
print(f"CONTROL: random {nq}/{120-nq} split shows a distinction in {hits}/{T} trials "
      f"({'seam is structural, control quiet' if hits<T*0.1 else 'WARN: control also fires — alphabet too coarse'})")
