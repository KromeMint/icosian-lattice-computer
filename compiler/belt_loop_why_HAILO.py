#!/usr/bin/env python3
"""The split is pole-invariant (14,6,6,4) for all 120 poles. So WHY that shape?

Prediction, in prose, before running: the two equal 6s say some carrier symmetry
EXCHANGES two loops; the distinct 14 and 4 say no symmetry can move those two
onto each other. If the loop-permutations realised by carrier multiplications
form a proper subgroup of S4 whose orbits separate {14},{4},{6,6}, that is the
structural reason — and the stabiliser of a belt should be smaller still.

Prints facts only.
"""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
import sys
from collections import Counter
from itertools import permutations

sys.path.insert(0, _os.path.join(_ROOT, "compiler"))

import numpy as np
from carrier_geometry import build_600_cell_vertices, build_edges
from lattice_structure import Lattice, qmul

V = build_600_cell_vertices()
L = Lattice(V, build_edges(V))
loop_id = {}
for k, loop in enumerate(L.clock_loops):
    for i in loop:
        loop_id[i] = k

idx = {tuple(np.round(v, 6) + 0.0): i for i, v in enumerate(L.vertices)}
def ix(v):
    return idx[tuple(np.round(v, 6) + 0.0)]

def loop_perm(mapping):
    """If `mapping` (array of 120 images) permutes the loops setwise, return it."""
    out = {}
    for i in range(L.n):
        a, b = loop_id[i], loop_id[int(mapping[i])]
        if out.setdefault(a, b) != b:
            return None
    return tuple(out[k] for k in range(4))

print("=== which permutations of the FOUR LOOPS do carrier maps realise? ===")
left, right = Counter(), Counter()
for u in range(L.n):
    ml = np.array([ix(qmul(L.vertices[u], L.vertices[i])) for i in range(L.n)])
    mr = np.array([ix(qmul(L.vertices[i], L.vertices[u])) for i in range(L.n)])
    pl, pr = loop_perm(ml), loop_perm(mr)
    if pl: left[pl] += 1
    if pr: right[pr] += 1

print(f"  LEFT  q->u.q : {len(left)} distinct loop-permutations, "
      f"realised by {sum(left.values())} of 120 units")
for p, n in sorted(left.items()):
    print(f"      {p}  x{n}")
print(f"  RIGHT q->q.u : {len(right)} distinct loop-permutations, "
      f"realised by {sum(right.values())} of 120 units")
for p, n in sorted(right.items()):
    print(f"      {p}  x{n}")

grp = set(left) | set(right)
print(f"\n  union generates a subgroup of S4 of size >= {len(grp)} (S4 is 24)")
print("  ORBITS of the loops under that set:")
# transitive closure of the realised permutations acting on {0,1,2,3}
reach = {k: {k} for k in range(4)}
changed = True
while changed:
    changed = False
    for p in grp:
        for k in range(4):
            tgt = reach[k] | {p[j] for j in reach[k]}
            if tgt != reach[k]:
                reach[k] = tgt
                changed = True
orbits = sorted({frozenset(v) for v in reach.values()}, key=lambda s: -len(s))
print(f"      {[sorted(o) for o in orbits]}")

print("\n=== the belt counts per loop, labelled, so the orbits can be read ===")
b = L.belt(0)
c = Counter(loop_id[i] for i in b)
print(f"  pole 0 belt: " + "  ".join(f"loop{k}={c.get(k,0)}" for k in range(4)))
print("  loops carrying 6 (the equal pair):",
      sorted(k for k in range(4) if c.get(k, 0) == 6))
print("  loop carrying 14:", [k for k in range(4) if c.get(k, 0) == 14],
      " loop carrying 4:", [k for k in range(4) if c.get(k, 0) == 4])

print("\n=== CONTROL: does the SAME labelling hold for every pole, or only the counts? ===")
same_label = Counter()
for p in range(L.n):
    cc = Counter(loop_id[i] for i in L.belt(p))
    same_label[tuple(cc.get(k, 0) for k in range(4))] += 1
print(f"  distinct LABELLED (loop0,loop1,loop2,loop3) vectors: {len(same_label)}")
for v, n in same_label.most_common():
    print(f"      {v}  x{n}")
