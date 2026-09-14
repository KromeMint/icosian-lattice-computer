#!/usr/bin/env python3
# CO: the tiebreak is on 100 of 120, NOT the clock routes. Identify the 20 clock-route nodes by group
# ORDER (2I classes: 1,1,12,12,12,12,20,20,30; the size-20 classes are orders 3 and 6 -- the period-30
# clock's 3-fold spine). Re-run the consensus contest/tiebreak on the 100 DATA nodes, clock routes excluded.
import math
PHI=(1+5**0.5)/2
Q=[]
for line in open("machine_init.hex"):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        w=L[0]+L[1]*PHI; x=L[2]+L[3]*PHI; y=L[4]+L[5]*PHI; z=L[6]+L[7]*PHI
        n=math.sqrt(w*w+x*x+y*y+z*z); Q.append((w/n,x/n,y/n,z/n))
def qmul(a,b):
    return (a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3],
            a[0]*b[1]+a[1]*b[0]+a[2]*b[3]-a[3]*b[2],
            a[0]*b[2]-a[1]*b[3]+a[2]*b[0]+a[3]*b[1],
            a[0]*b[3]+a[1]*b[2]-a[2]*b[1]+a[3]*b[0])
ID=(1,0,0,0)
def order(q):
    p=q
    for k in range(1,11):
        if abs(p[0]-1)<1e-6 and abs(p[1])<1e-6 and abs(p[2])<1e-6 and abs(p[3])<1e-6: return k
        p=qmul(p,q)
    return 0
orders=[order(Q[i]) for i in range(120)]
from collections import Counter
print("order histogram (node counts):", dict(sorted(Counter(orders).items())))
by={o:[i for i in range(120) if orders[i]==o] for o in set(orders)}
clock3=set(by.get(3,[])); clock6=set(by.get(6,[]))
print(f"order-3 nodes (n={len(clock3)}): {sorted(clock3)}")
print(f"order-6 nodes (n={len(clock6)}): {sorted(clock6)}")

# ---- re-run the dual-ring contest on the 100 data nodes (exclude a candidate clock set) ----
NP=36; N=NP*120
Cdst=[int(x,16) for x in open("rom_tick.hex")]
SEAM=[0,13,32,55,57,58,61,62,64,87,106,119]
def offf(m): return 1 if m in SEAM else 0
F=[0]*N
for p in range(NP):
    for m in range(120): F[p*120+m]=((p+offf(m))%NP)*120+Cdst[m]
Finv=[0]*N
for i in range(N): Finv[F[i]]=i
def comp(a,b): return [a[b[i]] for i in range(N)]
Q8={0,45,58,59,60,61,74,119}
def run(exclude, tag):
    Ft=list(range(N)); Fmt=list(range(N))
    agree_full=[]; contest=0; sig=0
    excl_local=exclude
    for t in range(0,30):
        # count agreement over DATA nodes (within-plate label not in the excluded clock set is not the
        # right filter; the CLOCK ROUTES are node POSITIONS whose within-plate index is a clock node)
        ok=0; tot=0
        for j in range(N):
            if (j%120) in excl_local: continue
            tot+=1
            if (Fmt[j]%120)==(Ft[j]%120): ok+=1
            elif t>0:
                f=Fmt[j]%120; v=Ft[j]%120
                contest+=1; sig+= (1 if ((f in Q8)^(v in Q8)) else 0)
        agree_full.append((t,ok,tot))
        Ft=comp(F,Ft); Fmt=comp(Finv,Fmt)
    globals_=[t for (t,ok,tot) in agree_full if ok==tot]
    print(f"\n[{tag}] data nodes/plate={120-len(excl_local)}  global-agree ticks={globals_}")
    if contest: print(f"   contested={contest}  sigma-fixed decides={100*sig/contest:.2f}%")
run(set(), "baseline (all 120)")
run(clock3, "exclude order-3 (20 clock routes)")
run(clock3|clock6, "exclude order-3+6 (40)")
