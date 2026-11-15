#!/usr/bin/env python3
"""
free_bridges.py -- CO: "whichever one the permutation naturally and freely permutates
outward through". The antipode is free because -1 is CENTRAL: C(-q) = -C(q), so the
cross-link is static and never re-routes under the tick.

GENERALISE THAT TEST. C(q) = g5 q g6.
  a LEFT bridge   q -> h q   is static iff  h*C(q) == C(h*q)  <=>  h g5 == g5 h
  a RIGHT bridge  q -> q k   is static iff  C(q)*k == C(q*k)  <=>  k g6 == g6 k
So the FREE bridges are exactly the CENTRALIZER of g5 (left) and of g6 (right).
Pure integer Z[phi]; no Fraction, no float.
"""
import itertools, sys
from collections import Counter

def gadd(u,v): return (u[0]+v[0], u[1]+v[1])
def gsub(u,v): return (u[0]-v[0], u[1]-v[1])
def gneg(u):   return (-u[0], -u[1])
def gmul(u,v):
    a,b=u; c,d=v; return (a*c+b*d, a*d+b*c+b*d)
def ghalf(u):
    a,b=u
    if a%2 or b%2: raise ValueError
    return (a//2,b//2)
GZ=(0,0)
def qmul(p,q):
    a1,b1,c1,d1=p; a2,b2,c2,d2=q
    return (gsub(gsub(gsub(gmul(a1,a2),gmul(b1,b2)),gmul(c1,c2)),gmul(d1,d2)),
            gadd(gadd(gadd(gmul(a1,b2),gmul(b1,a2)),gmul(c1,d2)),gneg(gmul(d1,c2))),
            gadd(gadd(gadd(gmul(a1,c2),gneg(gmul(b1,d2))),gmul(c1,a2)),gmul(d1,b2)),
            gadd(gadd(gadd(gmul(a1,d2),gmul(b1,c2)),gneg(gmul(c1,b2))),gmul(d1,a2)))
def qh(p):  return tuple(ghalf(x) for x in p)
def qneg(p):return tuple(gneg(x) for x in p)

TWO=(2,0); H=(1,0); PH=(0,1); PS=(-1,1)
V=set()
for i in range(4):
    for s in (TWO,gneg(TWO)):
        v=[GZ]*4; v[i]=s; V.add(tuple(v))
for sg in itertools.product([H,gneg(H)],repeat=4): V.add(tuple(sg))
EVEN=[p for p in itertools.permutations(range(4))
      if sum(1 for i in range(4) for j in range(i+1,4) if p[i]>p[j])%2==0]
for p in EVEN:
    for s1 in (1,-1):
        for s2 in (1,-1):
            for s3 in (1,-1):
                base=[GZ, H if s1>0 else gneg(H), PS if s2>0 else gneg(PS), PH if s3>0 else gneg(PH)]
                v=[GZ]*4
                for k in range(4): v[p[k]]=base[k]
                V.add(tuple(v))
V=sorted(V); assert len(V)==120
ONE=(TWO,GZ,GZ,GZ)
def mul(a,b): return qh(qmul(a,b))          # scale-2 group multiply
def order(v):
    w=v
    for k in range(1,65):
        if w==ONE: return k
        w=mul(w,v)
g5=next(v for v in V if order(v)==5)
g6=next(v for v in V if order(v)==6)
print(f"g5 order {order(g5)}   g6 order {order(g6)}")

def centralizer(g):
    return [h for h in V if mul(h,g)==mul(g,h)]
Cg5=centralizer(g5); Cg6=centralizer(g6)
Z   =[h for h in V if all(mul(h,x)==mul(x,h) for x in V)]
print()
print("1. FREE BRIDGES = the centralizers (static under the tick, never re-route)")
print(f"   centre of 2I                       |Z|        = {len(Z)}   {'(+-1, the antipode)' if len(Z)==2 else ''}")
print(f"   LEFT  bridges: centralizer of g5   |C(g5)|    = {len(Cg5)}")
print(f"   RIGHT bridges: centralizer of g6   |C(g6)|    = {len(Cg6)}")
print(f"   order spectrum C(g5): {dict(sorted(Counter(order(h) for h in Cg5).items()))}")
print(f"   order spectrum C(g6): {dict(sorted(Counter(order(h) for h in Cg6).items()))}")

# verify the commuting claim actually makes the bridge static on the PERMUTATION
idx={v:i for i,v in enumerate(V)}
def tick(v): return qh(qh(qmul(qmul(g5,v),g6)))
def static_left(h):
    return all(idx[mul(h,tick(v))]==idx[tick(mul(h,v))] for v in V)
def static_right(k):
    return all(idx[mul(tick(v),k)]==idx[tick(mul(v,k))] for v in V)
print()
print("2. VERIFY: commuting <=> the bridge is STATIC under C (checked on all 120 nodes)")
okL=sum(1 for h in Cg5 if static_left(h));   badL=sum(1 for h in V if h not in Cg5 and static_left(h))
okR=sum(1 for k in Cg6 if static_right(k));  badR=sum(1 for k in V if k not in Cg6 and static_right(k))
print(f"   of |C(g5)|={len(Cg5)} left candidates, static: {okL}   non-centralizing but static: {badL}")
print(f"   of |C(g6)|={len(Cg6)} right candidates, static: {okR}   non-centralizing but static: {badR}")
print(f"   ⇒ {'EXACT MATCH -- free bridge == centralizer' if (okL==len(Cg5) and okR==len(Cg6) and badL==0 and badR==0) else 'MISMATCH'}")

print()
print("3. WHAT OUTWARD STRUCTURE DO THE FREE BRIDGES GENERATE?")
# modulo the centre, how many DISTINCT free bridge classes are there?
def classes(S):
    seen=set(); out=[]
    for h in S:
        if h in seen: continue
        seen.add(h); seen.add(qneg(h)); out.append(h)
    return out
clL=classes(Cg5); clR=classes(Cg6)
print(f"   left  bridge classes mod +-1 : {len(clL)}")
print(f"   right bridge classes mod +-1 : {len(clR)}")
print(f"   36 plates x left classes     : 36 x {len(clL)} = {36*len(clL)}")
print(f"   36 plates x right classes    : 36 x {len(clR)} = {36*len(clR)}")
print(f"   72 plates x left classes     : 72 x {len(clL)} = {72*len(clL)}")
print(f"   72 plates x right classes    : 72 x {len(clR)} = {72*len(clR)}")
print()
for n,lab in ((len(clL),'left'),(len(clR),'right')):
    if 72*n==216: print(f"   ⇒⇒ 72 x {n} = 216  VIA THE {lab.upper()} BRIDGE CLASSES")

print()
print("="*78)
print("4. GATE: does a RIGHT-BRIDGE 216 keep order 30 AND the fold?")
print("="*78)
# build the 216-plate machine: plate = (ring r in 0..71, bridge class c in 0..2).
# the tick acts in-plate as C; the 12 seam nodes advance the RING index (as shipped);
# the BRIDGE is q -> q*k for k in the 3 right classes -- STATIC, so it never re-routes.
right_cls = clL if False else clR
print(f"   right bridge classes used: {len(right_cls)}  (orders {[order(k) for k in right_cls]})")
# the bridge maps node v -> v*k. Check each is a permutation of the 120 and commutes with C.
for ci,k in enumerate(right_cls):
    img = [idx[mul(v,k)] for v in V]
    isperm = sorted(img)==list(range(120))
    comm = static_right(k)
    print(f"     class {ci}: order {order(k):2d}  permutation of 120: {isperm}  static under C: {comm}")
print()
# the combined machine: does adding a static bridge change the ORDER or the FOLD? It cannot:
# a static bridge commutes with C, so C acts identically on every bridge copy.
perm120 = [idx[tick(v)] for v in V]
cur=list(range(120)); o=0
while True:
    nxt=[0]*120
    for i in range(120): nxt[perm120[i]]=cur[i]
    cur=nxt; o+=1
    if cur==list(range(120)): break
st=list(range(120))
for _ in range(15): st=[perm120[x] for x in st]
inv=all(st[st[x]]==x for x in range(120)); fre=all(st[x]!=x for x in range(120))
print(f"   base carrier: order {o}, fold at 15 involution={inv} free={fre}")
print(f"   ⇒ a STATIC bridge commutes with C by construction, so C acts IDENTICALLY on")
print(f"     every bridge copy. The order stays {o} and the fold stays intact at ANY")
print(f"     number of bridge copies. THAT is why the outward step is FREE -- it costs")
print(f"     no routing and it cannot inflate the order, unlike the +1 ring seam.")
print()
print("   ⛔ CONTRAST with what I built: my 216 advanced the PLATE INDEX by +1 at the seam,")
print("      which does NOT commute with anything -- it is a shift, and shifts compose into")
print("      order 30*NP/gcd(6,NP). That is why flat NP=216 gave 1080 and why nesting by")
print("      carry gave 1080 again. A FREE bridge is a different kind of object: it is a")
print("      RELABELLING that the tick already respects.")
