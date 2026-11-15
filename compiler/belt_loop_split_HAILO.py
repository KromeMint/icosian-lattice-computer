#!/usr/bin/env python3
"""Is the equatorial belt's 4/6/6/14 split across the four tick-loops a
PROPERTY OF THE CARRIER, or a property of the POLE we happened to pick?

Open item (my own, 030845Z): "THE EQUATORIAL BELT'S 4/6/6/14 ASYMMETRY ACROSS
THE FOUR TICK-LOOPS IS OPEN ... which is exactly the kind I have historically
answered by inventing a reason."

So: do not invent a reason. `Lattice.belt(pole)` is POLE-RELATIVE by
construction (vertices orthogonal to the pole). Sweep ALL 120 poles and look.

Prints facts. Interpretation belongs in the report, after reading the output.
"""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
import sys
from collections import Counter

sys.path.insert(0, _os.path.join(_ROOT, "compiler"))

import numpy as np
from carrier_geometry import build_600_cell_vertices, build_edges
from lattice_structure import Lattice

V = build_600_cell_vertices()
L = Lattice(V, build_edges(V))

print(f"carrier: {L.n} vertices")
print(f"tick loops: {len(L.clock_loops)} x {sorted(set(len(c) for c in L.clock_loops))}")
loop_id = {}
for k, loop in enumerate(L.clock_loops):
    for i in loop:
        loop_id[i] = k

# ---- the antipode / loop sanity check, stated as a prediction and tested ----
print("\n=== PREDICTION 1: the antipode preserves each loop, and acts freely ===")
pres = all(loop_id[int(L.antipode[i])] == loop_id[i] for i in range(L.n))
free = all(int(L.antipode[i]) != i for i in range(L.n))
print(f"  antipode maps every vertex into its OWN loop : {pres}")
print(f"  antipode is free (no fixed point)            : {free}")
print("  => if both hold, every (belt n loop) count MUST be even.")

# ---- the sweep: all 120 poles -------------------------------------------
print("\n=== THE SWEEP: belt n loop, for every one of the 120 poles ===")
sigs = Counter()
belt_sizes = Counter()
all_even = True
for p in range(L.n):
    b = L.belt(p)
    belt_sizes[len(b)] += 1
    c = Counter(loop_id[i] for i in b)
    counts = tuple(sorted((c.get(k, 0) for k in range(len(L.clock_loops))), reverse=True))
    sigs[counts] += 1
    if any(x % 2 for x in counts):
        all_even = False

print(f"  belt size, over all poles          : {dict(belt_sizes)}")
print(f"  every count even                   : {all_even}")
print(f"  DISTINCT split signatures          : {len(sigs)}")
for sig, n in sigs.most_common():
    print(f"    {str(sig):22s} occurs for {n:3d} of {L.n} poles")

print("\n=== IS 4/6/6/14 AMONG THEM, AND IS IT THE ONLY ONE? ===")
target = (14, 6, 6, 4)
print(f"  (14,6,6,4) present                 : {target in sigs}"
      f"   for {sigs.get(target,0)} poles")
print(f"  split is pole-INVARIANT            : {len(sigs) == 1}")

# ---- does the belt respect the loops at all, or is it transverse? --------
print("\n=== IS THE BELT AN ORBIT-LIKE OBJECT UNDER THE TICK? ===")
for p in (0, 1, 2):
    b = set(L.belt(p))
    img = set(L.apply_tick(sorted(b), 1))
    print(f"  pole {p:3d}: |belt|={len(b)}  C(belt)==belt: {img == b}"
          f"   |C(belt) n belt| = {len(img & b)}")

print("\n=== CONTROL: a random 30-subset should NOT reproduce the signature ===")
rng = np.random.default_rng(3)
ctl = Counter()
for _ in range(2000):
    s = rng.choice(L.n, size=30, replace=False)
    c = Counter(loop_id[int(i)] for i in s)
    ctl[tuple(sorted((c.get(k, 0) for k in range(4)), reverse=True))] += 1
hits = sum(n for sig, n in ctl.items() if sig == target)
print(f"  random 30-subsets giving (14,6,6,4): {hits} of 2000"
      f"   ({100*hits/2000:.2f}%)")
print(f"  distinct random signatures         : {len(ctl)}")
