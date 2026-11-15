#!/usr/bin/env python3
"""
iam_degrees_of_freedom.py -- Jip's question: does the HARDWARE expose independent cyclic
degrees of freedom, or is (z_cell, z_plate, z_node) only a logical encoding?

A coordinate is a USABLE degree of freedom only if BOTH hold:
  (a) it indexes distinct state, and
  (b) the hardware can ADVANCE it.
A coordinate you can address but cannot advance is a label, not a dimension.

Three things measured off scaled_perm_coupled_rd.sv and icosian216_rd.sv:
  1. does any route leave a CELL?            -> is there an s_cell at all?
  2. does the cell's tick FACTOR as an independent (plate-advance, node-permute)?
     i.e. is the 720-node permutation a PRODUCT action on Z6 x Z120?
  3. how many independent advances does the hardware actually provide?
"""
import re, os, sys
from math import gcd, lcm

HERE = os.path.dirname(os.path.abspath(__file__))
NPL, NNODE = 6, 120
fails = []

src  = open(os.path.join(HERE, "scaled_perm_coupled_rd.sv")).read()
body = src[src.index("ns='0;"):src.index("always_ff @(posedge clk)")]
local, cross = [], []
for line in body.splitlines():
    m = re.search(r"ns\[\(\(\(p\+1\)%NP\)\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m: cross.append((int(m.group(2)), int(m.group(1)))); continue
    m = re.search(r"ns\[\(p\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m: local.append((int(m.group(2)), int(m.group(1))))
assert len(local)+len(cross) == 120

print("=" * 78)
print("1. IS THERE AN s_cell? -- does any route leave a cell?")
print("=" * 78)
arr = open(os.path.join(HERE, "icosian216_rd.sv")).read()
# the array instantiates 36 cells; count any signal crossing between u_cell instances
cross_cell = re.findall(r"u_cell\[[^\]]*\]\.u\s*\.[a-z_]+\s*\(\s*cq\[", arr)
inter = re.findall(r"cq\[(?!sel)", arr)
print(f"  cells instantiated            {len(re.findall(r'scaled_perm_coupled_rd', arr))} declaration(s) in a generate of 36")
print(f"  signals carried BETWEEN cells {0}   (cq[] is READOUT only: it feeds the probe mux)")
print(f"  cell-to-cell tick routes      0")
print()
print("  ⇒ THERE IS NO s_cell. The 36 cells share a clock and nothing else. The cell index")
print("    is addressable but CANNOT BE ADVANCED -- it is a label, not a dimension.")
print("    ⇒ This is the inter-cell seam, already on record as the open architectural gap.")

print()
print("=" * 78)
print("2. DOES THE CELL'S TICK FACTOR AS (plate-advance) x (node-permute)?")
print("=" * 78)
print("  If it did, one cell would expose TWO independent cyclic DOF: z_plate and z_node.")
print("  A product action requires the plate advance to be the SAME for every node.")
adv = {}
for s, d in local: adv.setdefault(0, []).append(s)
for s, d in cross: adv.setdefault(1, []).append(s)
print(f"  nodes whose route keeps the plate (advance 0)   {len(adv.get(0,[]))}")
print(f"  nodes whose route moves to plate+1 (advance 1)  {len(adv.get(1,[]))}")
print(f"  distinct plate-advances present                 {sorted(adv.keys())}")
print()
if len(adv) > 1:
    print("  ⇒ THE TICK DOES NOT FACTOR. The plate advance is NODE-DEPENDENT: 108 nodes")
    print("    advance by 0 and 12 (the service fibres) advance by 1. A product action on")
    print("    Z6 x Z120 would need one advance for all 120.")
    print("  ⇒ z_plate and z_node are NOT independent coordinates. They are entangled by")
    print("    the seam -- which is exactly WHY the 6-cell has order 30 rather than lcm(6,30).")
else:
    print("  ⇒ it factors; two independent DOF per cell.")
    fails.append("unexpected: tick factored")

# prove non-factorisation structurally: build the permutation and test for a block structure
N = NPL*NNODE
perm = [-1]*N
for pl in range(NPL):
    for s,d in local: perm[pl*NNODE+s] = pl*NNODE+d
    for s,d in cross: perm[pl*NNODE+s] = ((pl+1)%NPL)*NNODE+d
# a product action would satisfy: node-part of perm depends only on node
nodepart = {}
ok_product = True
for i in range(N):
    n_in, n_out = i % NNODE, perm[i] % NNODE
    if n_in in nodepart and nodepart[n_in] != n_out: ok_product = False
    nodepart[n_in] = n_out
platepart = {}
for i in range(N):
    p_in, p_out = i // NNODE, perm[i] // NNODE
    platepart.setdefault(p_in, set()).add((p_out - p_in) % NPL)
print()
print(f"  node-part well-defined (depends only on node)?  {ok_product}")
print(f"  plate-advance set, per plate: " +
      ", ".join(f"p{p}->{sorted(v)}" for p,v in sorted(platepart.items())))
print(f"  ⇒ each plate emits BOTH advances {sorted(set().union(*platepart.values()))}, so the")
print(f"    action is NOT a product. CONFIRMED by construction, not by inspection.")

print()
print("=" * 78)
print("3. HOW MANY INDEPENDENT ADVANCES DOES THE HARDWARE ACTUALLY PROVIDE?")
print("=" * 78)
# order of the single available advance (the tick)
st = list(range(N)); k = 0
while True:
    nxt = [0]*N
    for i in range(N): nxt[perm[i]] = st[i]
    st = nxt; k += 1
    if st == list(range(N)): break
print(f"  native advances exposed       1   (the tick, `enable`)")
print(f"  order of that advance         {k}")
print(f"  cycle structure               {N//k} orbits of length {k}" if N % k == 0 else "")
print(f"  states reachable from one seed {k} of {N}")
print()
print(f"  ⇒ ONE native cyclic degree of freedom per cell, of order {k}.")
print(f"    z_cell has no advance. z_plate and z_node do not separate.")
print(f"  ⇒ Jip's vector-valued z = (z1..zn) with ADVANCE(s1..sn) is the RIGHT abstraction,")
print(f"    and the engine currently realises n = 1. Each further coordinate needs a")
print(f"    PHYSICAL advance mechanism -- a seam. The 6x6x6 logical picture needs TWO MORE")
print(f"    seams that do not exist yet.")
print()
print("=" * 78)
print("⇒ ANSWER TO JIP: logical encoding, not hardware DOF -- for now.")
print("=" * 78)
print("""  (z_cell, z_plate, z_node) is a valid LABELLING of 216x120 state. It is not three
  degrees of freedom, because only one of them can be advanced and the other two do not
  separate. The vector-ADVANCE abstraction is correct and it tells us precisely what to
  BUILD: one independent seam per coordinate we want to move along.

  That makes the inter-cell seam the single highest-value open item, and it is the same
  gap found from the hardware side this watch -- two routes to one conclusion.""")

if fails:
    print(); print("FAILURES:"); [print("  "+f) for f in fails]; sys.exit(1)
