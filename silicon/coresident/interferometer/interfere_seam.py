#!/usr/bin/env python3
# The forward/inverse interferometer seam, computed from THIS trustworthy capture:
#   forward arm F_k[n] = rd_lag at lag=k  (measured on silicon, the barrel C^k of the frozen seed)
#   inverse arm I_k[n] = T^{-k}(n)        (exact group-inverse of the SILICON-MEASURED tick T)
#   fringe(n,k) = <U[F_k[n]] | U[I_k[n]]>  -> partition by tick-loop -> Q8-loops vs phi-loops alphabet.
# The forward arm is measured; the inverse is exact math on the measured tick. Firing control: random split.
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
def ov(a,b): return round(sum(U[a][k]*U[b][k] for k in range(4)),4)

rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else "sweep_capture_silicon.csv")))
def col(name):
    for k in rows[0]:
        if k.strip().lower().startswith(name): return k
CL={n:col(n) for n in ["lag","node","rd_lag"]}
def I(x):
    x=x.strip()
    try: return int(x,16)
    except:
        try: return int(x)
        except: return None
F=defaultdict(dict)   # F[k][node] = forward arm label at k ticks
for r in rows:
    k=I(r[CL["lag"]]); n=I(r[CL["node"]]); l=I(r[CL["rd_lag"]])
    if None in (k,n,l): continue
    F[k][n]=l

# tick permutation T from k=1 (T(n)=F_1[n]); verify barrel == iterated tick
T=[F[1][n] for n in range(120)]
def apply(perm,vec): return [perm[x] for x in vec]
Tk=list(range(120)); ok=True
for k in range(0,16):
    if any(F[k][n]!=Tk[n] for n in range(120)): ok=False; break
    Tk=apply(T,Tk)
print(f"barrel C^k == iterated silicon tick T^k for k=0..15? {ok}")
Tinv=[0]*120
for n in range(120): Tinv[T[n]]=n

# loops (orbits of T), Q8 classification
seen=set(); loops=[]
for s in range(120):
    if s in seen: continue
    orb=[]; x=s
    while x not in seen: seen.add(x); orb.append(x); x=T[x]
    loops.append(orb)
Q8={0,45,58,59,60,61,74,119}
loop_of={n:i for i,o in enumerate(loops) for n in o}
q8_loopids={loop_of[q] for q in Q8}
print(f"loops={len(loops)} sizes={sorted(len(o) for o in loops)}  Q8 occupies loop-ids {sorted(q8_loopids)}")

# forward/inverse fringe, per node & k
Ik=list(range(120)); fr=defaultdict(dict)     # fr[k][n]
for k in range(0,16):
    for n in range(120): fr[k][n]=ov(F[k][n], Ik[n])
    Ik=apply(Tinv,Ik)
# fold check: dark fringe at k=15 (C^15=-1) => all -1
fold=set(fr[15][n] for n in range(120))
print(f"fold @k=15 (expect all -1, C^15=-I): {sorted(fold)}")

def alpha(nodes):
    a=set()
    for n in nodes:
        for k in range(16): a.add(fr[k][n])
    return a
q8_nodes=[n for n in range(120) if loop_of[n] in q8_loopids]
phi_nodes=[n for n in range(120) if loop_of[n] not in q8_loopids]
Aq=alpha(q8_nodes); Ap=alpha(phi_nodes)
print(f"Q8-loop fringe alphabet : {sorted(Aq)}")
print(f"phi-loop fringe alphabet: {sorted(Ap)}")
print(f"  ONLY in Q8-loops : {sorted(Aq-Ap)}")
print(f"  ONLY in phi-loops: {sorted(Ap-Aq)}")
print(f"SEAM (forward/inverse alphabet differs by loop-class)? {Aq!=Ap}  sym-diff={sorted((Aq-Ap)|(Ap-Aq))}")

random.seed(0); alln=list(range(120)); nq=len(q8_nodes); hits=0; T_=200
for _ in range(T_):
    random.shuffle(alln)
    if alpha(alln[:nq])!=alpha(alln[nq:]): hits+=1
print(f"CONTROL: random {nq}/{120-nq} split differs in {hits}/{T_} "
      f"({'structural' if hits<T_*0.1 else 'WARN control fires'})")
