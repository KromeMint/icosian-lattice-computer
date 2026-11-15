#!/usr/bin/env python3
"""
three_seam_reach.py -- THREE INDEPENDENT SEAMS, one per level. No carry.

The odometer failed because level 2 advances only when level 1 WRAPS -- a carry, which
serialises and inflates the order to 1080. Three INDEPENDENT seams do not carry: each
coordinate advances at its own rate, in parallel, and each closes on its own.

ORDER CONDITION: a coordinate returns at t=30 iff its advance over one 30-tick cycle is
0 mod 6. A transport orbit supplies 6 crossings per cycle, and 6 = 0 mod 6. So EACH
COORDINATE NEEDS ITS OWN WHOLE TRANSPORT ORBIT.

MEASURED TODAY: of the four 30-orbits, two are transport (6 crossings each) and two are
RESIDENT with zero crossings. Those two resident orbits are the unused channels.

  orbit 0 -> advance k   (exists)        orbit 1 -> advance i   (currently resident)
  orbit 3 -> advance j   (exists)        orbit 2 -> spare / 4th level
"""
import re
from math import gcd, lcm

src  = open("scaled_perm_coupled_rd.sv").read()
body = src[src.index("ns='0;"):src.index("always_ff @(posedge clk)")]
local, cross = [], []
for line in body.splitlines():
    m = re.search(r"ns\[\(\(\(p\+1\)%NP\)\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m: cross.append((int(m.group(2)), int(m.group(1)))); continue
    m = re.search(r"ns\[\(p\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m: local.append((int(m.group(2)), int(m.group(1))))
NN=120
nodemap={}; xf=set()
for s,d in local: nodemap[s]=d
for s,d in cross: nodemap[s]=d; xf.add(s)
seen=[False]*NN; orbits=[]
for s in range(NN):
    if seen[s]: continue
    o=[]; x=s
    while not seen[x]: seen[x]=True; o.append(x); x=nodemap[x]
    orbits.append(o)
orbit_of = {n:i for i,o in enumerate(orbits) for n in o}
xcount = [sum(1 for n in o if n in xf) for o in orbits]
print(f"orbit crossing counts (measured): {xcount}")

def enc(i,j,k): return (i*6+j)*6+k
def dec(p): return (p//36,(p//6)%6,p%6)

def build(level_of_orbit, extra_cross):
    """level_of_orbit[o] in {0:i,1:j,2:k,None:resident}
       extra_cross: orbits to PROMOTE to transport, reusing orbit 0's crossing POSITIONS"""
    pos0 = [idx for idx,n in enumerate(orbits[0]) if n in xf]      # slot positions, measured
    N=216*NN
    perm=[-1]*N
    for p in range(216):
        i,j,k = dec(p)
        for s in range(NN):
            d = nodemap[s]
            o = orbit_of[s]
            slot = orbits[o].index(s)
            crosses = (s in xf) or (o in extra_cross and slot in pos0)
            lv = level_of_orbit[o]
            if crosses and lv is not None:
                di = 1 if lv==0 else 0
                dj = 1 if lv==1 else 0
                dk = 1 if lv==2 else 0
                tp = enc((i+di)%6, (j+dj)%6, (k+dk)%6)
            else:
                tp = p
            perm[p*NN+s] = tp*NN+d
    assert sorted(perm)==list(range(N))
    return perm

def order(perm, cap=2000):
    N=len(perm); cur=list(range(N)); k=0
    while True:
        nxt=[0]*N
        for i in range(N): nxt[perm[i]]=cur[i]
        cur=nxt; k+=1
        if cur==list(range(N)): return k
        if k>cap: return None

def reach(perm):
    pos=set(range(NN)); seen={0}
    for _ in range(600):
        pos=set(perm[x] for x in pos)
        seen|=set(x//NN for x in pos)
        if len(seen)==216: break
    return len(seen)

def foldfree(perm):
    st=list(range(len(perm)))
    for _ in range(15): st=[perm[x] for x in st]
    return all(st[st[x]]==x for x in range(len(perm))) and all(st[x]!=x for x in range(len(perm)))

print()
print("="*82)
print(f"{'configuration':<46}{'order':>7}{'fold':>7}{'reach':>8}{'lanes':>7}")
print("="*82)
cfgs = [
  ("A  as built: orbits 0,3 -> k only",        {0:2,1:None,2:None,3:2}, set()),
  ("C1 orbit0->k, orbit3->j  (2 levels)",      {0:2,1:None,2:None,3:1}, set()),
  ("C2 orbit0->k, orbit3->j, orbit1->i (3!)",  {0:2,1:0,   2:None,3:1}, {1}),
  ("C3 all four orbits transport, 3 levels",   {0:2,1:0,   2:1,   3:1}, {1,2}),
]
for label, lv, extra in cfgs:
    p = build(lv, extra)
    o = order(p); f = foldfree(p); r = reach(p)
    print(f"{label:<46}{str(o):>7}{('yes' if f else 'NO'):>7}{r:>8}{216//max(r,1):>7}")
print()
print("  ⇒ C2 is the construction: ONE WHOLE TRANSPORT ORBIT PER LEVEL. Each coordinate")
print("    advances 6 per 30-tick cycle, 6 = 0 mod 6, so every level closes at 30 -- and")
print("    because the three advances are INDEPENDENT (no carry) the reach is the full")
print("    product. The two RESIDENT orbits measured today are exactly the spare channels.")
print()
print("  ⚠ COST: promoting a resident orbit to transport adds 6 crossing nodes per plate.")
print("    Crossing slots need real FFs (they cannot be SRLs) and carry the seam transform.")
print("    From the golden-216 measurement that is ~6/30 of the payload moving FF-side per")
print("    promoted orbit. NOT YET SYNTHESISED -- this is a structural result, not a fit.")
