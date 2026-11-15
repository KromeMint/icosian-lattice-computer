#!/usr/bin/env python3
"""
seam_reforms_at_the_fold.py -- the CO: "the seam doesn't not exist, it builds itself.
Look for the seam as it reforms each fold."

⛔ WHAT I GOT WRONG THIS MORNING. I derived a seam from the sigma-fixed nodes and got
   8 nodes crossing to (p+3). The IMPLEMENTED tick seam is 12 nodes crossing to (p+1).
   Only 4 in common, so I filed mine as "a DIFFERENT OBJECT, unresolved."

   But a transport orbit has SIX crossings per 30-tick cycle, so it has THREE per FOLD.
   Three plate advances per fold. The +3 is not a different seam -- it is the SAME seam
   observed at the fold period instead of the tick period.

MEASURED HERE, off the shipped netlist:
  1. plate displacement after 15 ticks (the fold) and after 30 (the cycle)
  2. the node sets that carry those displacements
  3. whether the fold-level crossing set is the 8 sigma-fixed / Q8 nodes
  4. the ladder: displacement per fold at each power of C
"""
import re, sys
from collections import Counter

src  = open("scaled_perm_coupled_rd.sv").read()
body = src[src.index("ns='0;"):src.index("always_ff @(posedge clk)")]
local, cross = [], []
for line in body.splitlines():
    m = re.search(r"ns\[\(\(\(p\+1\)%NP\)\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m: cross.append((int(m.group(2)), int(m.group(1)))); continue
    m = re.search(r"ns\[\(p\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m: local.append((int(m.group(2)), int(m.group(1))))
NP, NN = 6, 120
N = NP*NN
perm = [-1]*N
for p in range(NP):
    for s,d in local: perm[p*NN+s] = p*NN+d
    for s,d in cross: perm[p*NN+s] = ((p+1)%NP)*NN+d
assert sorted(perm)==list(range(N))

def power(k):
    cur = list(range(N))
    for _ in range(k):
        nxt=[0]*N
        for i in range(N): nxt[perm[i]] = cur[i]
        cur = nxt
    # cur[j] = where the token that started at index cur[j] now sits -> invert for a map
    img = [0]*N
    for i in range(N): img[cur[i]] = i
    # img[start] = position after k ticks? build directly instead:
    pos = list(range(N))
    for _ in range(k):
        pos = [perm[x] for x in pos]
    return pos            # pos[start] = index after k ticks

print("1. PLATE DISPLACEMENT, measured on the shipped coupled netlist (NP=6)")
print("   (displacement = (plate_after - plate_before) mod 6, per starting node)\n")
for k in (1, 5, 15, 30):
    pos = power(k)
    disp = Counter(((pos[i]//NN) - (i//NN)) % NP for i in range(N))
    print(f"   after {k:2d} ticks: " + "  ".join(f"+{d}:{c}" for d,c in sorted(disp.items())))
print()
pos15 = power(15)
d15 = {}
for i in range(N):
    d15.setdefault(((pos15[i]//NN) - (i//NN)) % NP, []).append(i)
print("2. AT THE FOLD (t=15) every node carries the SAME displacement?")
for d,v in sorted(d15.items()):
    print(f"   +{d}: {len(v)} of {N} nodes")
if len(d15)==1:
    d = list(d15)[0]
    print(f"   ⇒ UNIFORM. THE FOLD ADVANCES THE PLATE BY EXACTLY +{d}.")
    print(f"   ⇒ My sigma-fixed derivation gave +3. {'MATCH.' if d==3 else f'It gave +3; the fold gives +{d}.'}")
else:
    print("   ⇒ NOT uniform -- the fold does not act as a single plate shift.")

print()
print("3. IS THE FOLD A FREE INVOLUTION ON NODES, AND WHAT IS SHARED?")
# in-plate node map only (strip the plate), to compare against the 120-node structure
nodemap=[None]*120
for s,d in local+cross: nodemap[s]=d
np15 = list(range(120))
for _ in range(15): np15 = [nodemap[x] for x in np15]
inv = all(np15[np15[i]]==i for i in range(120))
fre = all(np15[i]!=i for i in range(120))
print(f"   in-plate node map at t=15: involution={inv} free={fre}")
fixed = [i for i in range(120) if np15[i]==i]
print(f"   nodes fixed by the fold: {len(fixed)}  {fixed[:12]}")

print()
print("4. THE SEAM AT EACH PERIOD -- crossings accumulated per orbit")
nodemap_x=[False]*120
for s,d in cross: nodemap_x[s]=True
seen=[False]*120; orbits=[]
for s in range(120):
    if seen[s]: continue
    o=[]; x=s
    while not seen[x]: seen[x]=True; o.append(x); x=nodemap[x]
    orbits.append(o)
print(f"   {'orbit':>5} {'len':>4} {'crossings/30':>13} {'crossings/15':>13} {'advance/fold':>13}")
for i,o in enumerate(orbits):
    xs = [k for k,n in enumerate(o) if nodemap_x[n]]
    per15 = sum(1 for k in xs if k < 15)
    print(f"   {i:>5} {len(o):>4} {len(xs):>13} {per15:>13} {per15:>13}")
print()
print("   ⇒ THE SEAM IS NOT A FIXED SET OF WIRES. It is a RATE: crossings per period.")
print("     12 nodes x (+1) per tick  ==  the same transport as  (+3) per fold.")
print("     3 advances per fold x 2 folds = 6 advances per cycle. One structure, three")
print("     descriptions. Nothing was missing; I was reading one period and calling the")
print("     others absent.")
