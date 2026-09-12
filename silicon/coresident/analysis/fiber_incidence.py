#!/usr/bin/env python3
"""
Fiber x loop incidence grammar for the 120-icosian carrier.

Two transverse loop systems on the carrier:
  H30 (equatorial) : the tick C=g5*q*g6 is a Coxeter element (H4 Coxeter number = 30);
                     its orbits are 4 loops of 30.
  H6  (fiber)      : left-multiply by g6 (order 6) -> 20 Hopf fibers of 6.

This script builds the 20x4 incidence matrix M[fiber][loop] = how many of the fiber's
6 nodes fall in each tick-loop, classifies each fiber by which seam it carries
(Q8 integer units / half-integer Hurwitz units / pure-phi icosian), and prints the
row-pattern grammar. Self-contained: needs only machine_init.hex in this folder.
"""
import math, os
from collections import Counter, defaultdict
PHI=(1+5**0.5)/2
HERE=os.path.dirname(os.path.abspath(__file__))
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
def orbits(g,Q,idx):
    seen=[False]*120; out=[]
    for s in range(120):
        if seen[s]: continue
        c=[s]; seen[s]=True; j=idx[fp(qmul(Q[g],Q[s]))]
        while j!=s: c.append(j); seen[j]=True; j=idx[fp(qmul(Q[g],Q[j]))]
        out.append(c)
    return out

verts=[]
for line in open(os.path.join(HERE,"machine_init.hex")):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]; verts.append(L)
Q=[qfl(L) for L in verts]; idx={fp(Q[i]):i for i in range(120)}
G5=[(0,-1),(-1,0),(1,-1),(0,0)]; G6=[(1,0),(0,-1),(0,0),(1,-1)]; g6i=idx[fp(G6)]

# H30 tick loops
perm=[idx[fp(qmul(qmul(G5,Q[i]),G6))] for i in range(120)]
seen=[False]*120; loops=[]
for s in range(120):
    if seen[s]: continue
    c=[s]; seen[s]=True; j=perm[s]
    while j!=s: c.append(j); seen[j]=True; j=perm[j]
    loops.append(c)
loopof={n:li for li,c in enumerate(loops) for n in c}
# H6 fibers
fib=orbits(g6i,Q,idx)

q8=set([0,45,58,59,60,61,74,119])
hur=set(i for i in range(120) if verts[i][1]==0 and verts[i][3]==0 and verts[i][5]==0 and verts[i][7]==0)
def ftype(c):
    if any(n in q8 for n in c):  return 'Q8'
    if any(n in hur for n in c): return 'half'
    return 'phi'

print(f"H30 loops: {len(loops)} x {sorted({len(c) for c in loops})}   "
      f"H6 fibers: {len(fib)} x {sorted({len(c) for c in fib})}")
print()
print("fiber_id  loop-incidence [L0 L1 L2 L3]   type   nodes")
rows=[]
for fi,c in enumerate(fib):
    inc=[sum(1 for n in c if loopof[n]==li) for li in range(4)]
    t=ftype(c); rows.append((inc,t,sorted(c)))
for inc,t,nodes in sorted(rows, key=lambda r:(r[1],[-x for x in r[0]])):
    print(f"  {' '.join(map(str,inc))}      {t:4s}   {nodes}")
print()
print("column sums (nodes/loop):", [sum(r[0][li] for r in rows) for li in range(4)])
print()
pat=defaultdict(Counter)
for inc,t,_ in rows: pat[tuple(sorted(inc,reverse=True))][t]+=1
print("row-pattern grammar (sorted incidence -> count by seam type):")
names={(6,0,0,0):'service loop (1 loop)',(4,2,0,0):'short bridge (2 loops)',(2,2,2,0):'even bridge (3 loops)'}
for p in sorted(pat,reverse=True):
    c=pat[p]
    print(f"  {p}  {names.get(p,''):24s}  Q8={c['Q8']} half={c['half']} phi={c['phi']}  total={sum(c.values())}")
print()
print("service loops (pattern 6,0,0,0):")
for inc,t,nodes in rows:
    if sorted(inc,reverse=True)==[6,0,0,0]:
        q=[n for n in nodes if n in q8]
        print(f"   nodes {nodes}  loop {[loopof[n] for n in nodes if True][0]}  Q8-pair {q}")
