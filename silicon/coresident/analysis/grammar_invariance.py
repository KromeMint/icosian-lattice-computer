#!/usr/bin/env python3
"""
Invariance test for the fiber-loop incidence grammar.

Question: is the reduced 3-pattern incidence grammar an artifact of the one tick we happen
to use, or is it invariant under the group action (i.e. an equitable partition of the carrier)?

Method: enumerate EVERY valid tick pair (g5 order 5, g6 order 6 giving 4 loops of 30 with
C^15 = antipode), and for each recompute the 20x4 fiber-loop incidence and its grammar
signature (the multiset of row-patterns, coloured by seam type). Report how many distinct
signatures occur.

Result (see the docx): the PATTERN COUNTS {(6,0,0,0):2, (4,2,0,0):6, (2,2,2,0):12} are the
SAME for all 480 valid ticks -> the equitable partition is tick-invariant. Only the seam
COLOURING splits (288 clean 'Q8 disjoint from half' vs 192 mixed). Self-contained; needs
machine_init.hex.
"""
import math, os
from collections import Counter, defaultdict
PHI=(1+5**0.5)/2; HERE=os.path.dirname(os.path.abspath(__file__))
def gm(A,B): a1,b1=A;a2,b2=B; return (a1*a2+b1*b2, a1*b2+b1*a2+b1*b2)
def ga(A,B): return (A[0]+B[0],A[1]+B[1])
def gs(A,B): return (A[0]-B[0],A[1]-B[1])
def gn(A): return (-A[0],-A[1])
def gv(A): return A[0]+A[1]*PHI
def qfl(L): return [(L[0],L[1]),(L[2],L[3]),(L[4],L[5]),(L[6],L[7])]
def qmul(a,b):
    (w1,x1,y1,z1)=a;(w2,x2,y2,z2)=b
    return [gs(gs(gs(gm(w1,w2),gm(x1,x2)),gm(y1,y2)),gm(z1,z2)),
            ga(ga(ga(gm(w1,x2),gm(x1,w2)),gm(y1,z2)),gn(gm(z1,y2))),
            ga(ga(gs(gm(w1,y2),gm(x1,z2)),gm(y1,w2)),gm(z1,x2)),
            ga(gs(ga(gm(w1,z2),gm(x1,y2)),gm(y1,x2)),gm(z1,w2))]
def fp(Q):
    v=[gv(c) for c in Q]; n=math.sqrt(sum(c*c for c in v)) or 1.0
    return tuple(round(c/n,6)+0.0 for c in v)
verts=[]
for line in open(os.path.join(HERE,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]; verts.append(L)
Q=[qfl(L) for L in verts]; idx={fp(Q[i]):i for i in range(120)}
q8=set([0,45,58,59,60,61,74,119]); hur=set(i for i in range(120) if all(verts[i][2*k+1]==0 for k in range(4)))
E=[(1,0),(0,0),(0,0),(0,0)]
def order(i):
    y=Q[i]
    for k in range(1,61):
        if fp(y)==fp(E): return k
        y=qmul(y,Q[i])
    return 0
orders=[order(i) for i in range(120)]
fives=[i for i in range(120) if orders[i]==5]; sixes=[i for i in range(120) if orders[i]==6]
anti=[idx[fp([gn(c) for c in Q[i]])] for i in range(120)]
def fibers(g6):
    seen=[False]*120; F=[]
    for s in range(120):
        if seen[s]: continue
        c=[s]; seen[s]=True; j=idx[fp(qmul(Q[g6],Q[s]))]
        while j!=s: c.append(j); seen[j]=True; j=idx[fp(qmul(Q[g6],Q[j]))]
        F.append(c)
    return F
def signature(g5,g6):
    perm=[idx[fp(qmul(qmul(Q[g5],Q[i]),Q[g6]))] for i in range(120)]
    seen=[False]*120; L=[]
    for s in range(120):
        if seen[s]: continue
        c=[s]; seen[s]=True; j=perm[s]
        while j!=s: c.append(j); seen[j]=True; j=perm[j]
        L.append(c)
    if len(L)!=4 or any(len(c)!=30 for c in L): return None
    step=list(range(120))
    for _ in range(15): step=[perm[s] for s in step]
    if step!=anti: return None
    loopof={n:li for li,c in enumerate(L) for n in c}
    pat=defaultdict(Counter)
    for c in fibers(g6):
        inc=tuple(sorted((sum(1 for n in c if loopof[n]==li) for li in range(4)),reverse=True))
        t='Q8' if any(n in q8 for n in c) else ('half' if any(n in hur for n in c) else 'phi')
        pat[inc][t]+=1
    return tuple(sorted((p,tuple(sorted(pat[p].items()))) for p in pat))

sigs=Counter(); counts=Counter(); valid=0
for a in fives:
    for b in sixes:
        s=signature(a,b)
        if s is not None:
            valid+=1; sigs[s]+=1
            counts[tuple(sorted((p,sum(dict(t).values())) for p,t in s))]+=1
print(f"valid tick pairs (4x30, C^15=antipode): {valid}")
print(f"distinct PATTERN-COUNT signatures (ignoring seam colour): {len(counts)}")
for c,n in counts.items(): print("   ", dict(c), "-> tick count", n)
print(f"distinct FULL signatures (with seam colour): {len(sigs)}")
for s,n in sigs.items():
    print("   tick count", n, ":", {p:dict(t) for p,t in s})
