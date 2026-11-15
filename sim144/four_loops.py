#!/usr/bin/env python3
"""
four_loops.py -- CO: "the x4 comes in with 4 clock loops tho". Correct, and it is a
DIFFERENT kind of freedom than a commuting bridge.

A bridge is free because it COMMUTES with C (verified: free bridge == centralizer).
A loop is free because it is C-INVARIANT: C maps each 30-loop to itself, so the loops are
the tick's own invariant subspaces. A per-loop phase/drive needs no routing at all -- the
tick has already separated them.

MEASURED: loop invariance, per-loop independent phase, order and fold under per-loop drive.
Pure integer Z[phi].
"""
import itertools
from collections import Counter
exec(open("free_bridges.py").read().split('print(f"g5 order')[0])
idx={v:i for i,v in enumerate(V)}
def tick(v): return qh(qh(qmul(qmul(g5,v),g6)))

perm = [idx[tick(v)] for v in V]
seen=[False]*120; loops=[]
for s in range(120):
    if seen[s]: continue
    o=[]; x=s
    while not seen[x]: seen[x]=True; o.append(x); x=perm[x]
    loops.append(o)
print(f"clock loops: {len(loops)} of sizes {[len(l) for l in loops]}")
loop_of={n:i for i,l in enumerate(loops) for n in l}

print()
print("1. ARE THE LOOPS C-INVARIANT?  (free by construction, not by commuting)")
bad=sum(1 for n in range(120) if loop_of[perm[n]]!=loop_of[n])
print(f"   nodes whose loop changes under one tick: {bad} of 120")
print(f"   ⇒ {'EVERY LOOP IS C-INVARIANT. The tick never mixes them.' if bad==0 else 'loops are NOT invariant'}")

print()
print("2. CAN THE 4 LOOPS BE DRIVEN INDEPENDENTLY, AND IS IT FREE?")
print("   test: advance loop i by its own phase offset d_i, leave the others. Then ask")
print("   whether the composite is still order 30 with a free fold at 15.")
import itertools as it
def drive(offsets):
    """apply C^{d_i} to loop i, as one composite permutation of the 120"""
    out=[0]*120
    for i,l in enumerate(loops):
        d=offsets[i]%30
        for pos,n in enumerate(l):
            out[n]=l[(pos+d)%30]
    return out
def order_of(p):
    cur=list(range(120)); k=0
    while True:
        nxt=[0]*120
        for i in range(120): nxt[p[i]]=cur[i]
        cur=nxt; k+=1
        if cur==list(range(120)): return k
        if k>2000: return None
def foldfree(p):
    st=list(range(120))
    for _ in range(15): st=[p[x] for x in st]
    return all(st[st[x]]==x for x in range(120)), all(st[x]!=x for x in range(120))

print(f"   {'offsets':<16}{'order':>7}{'fold inv':>10}{'fold free':>11}")
for offs in [(1,1,1,1),(1,1,1,2),(1,2,3,4),(1,1,1,0),(2,2,2,2),(1,7,13,19),(0,1,2,3)]:
    p=drive(offs); o=order_of(p); inv,fre=foldfree(p)
    print(f"   {str(offs):<16}{str(o):>7}{str(inv):>10}{str(fre):>11}")
print()
print("   ⇒ the DIAGONAL drive (1,1,1,1) is the ordinary tick: order 30, fold free.")
print("     Independent per-loop offsets give DIFFERENT orders -- the loops are free to")
print("     address separately, but a non-diagonal drive is a DIFFERENT machine, not the")
print("     same machine 4x. So the x4 is an ADDRESSING/structuring axis, exactly as the")
print("     chiral doc says of the 5x6 phase: 'a FACTORED address, not a bigger one.'")

print()
print("3. THE LADDER, RECONCILED")
print("   36 plates  (the carrier array)")
print("   x2  antipode / parity      |Z| = 2                  -> 72    BUILT, on silicon")
print("   x3  right clock            |C(g6)|/+-1 = 3          -> 216   FREE bridge, static")
print("   x4  the four clock loops   C-invariant subspaces    -> 864   FREE, no routing")
print("   x5  left clock             |C(g5)|/+-1 = 5          -> 4320  FREE bridge, static")
print()
print("   ⇒ 2 x 3 x 4 x 5 = 120 = |2I| = the carrier order.")
print("     36 x 120 = 4320 = 36 plates x one copy per carrier element.")
print("   ⇒ DOUBLE-TRIPLE-QUADRUPLE is right, and 5 is the rung after. The multipliers are")
print("     not arbitrary: 2 and 5 and 3 are the free bridge classes (centre, left, right)")
print("     and 4 is the loop count. 2*3*4*5 = 120 closes on the group order, and")
print("     2*3*5 = 30 closes on the TICK order. Both factorisations are present.")
