#!/usr/bin/env python3
"""Which g6 reproduces the CORPUS's fiber configuration, by quaternion content?

Last bell I asked for "the index map between my vertex ordering and the
corpus's." That object cannot exist: a relabelling changes INDICES, not which
QUATERNIONS sit in which fiber, and the two partitions differ at the content
level (their {+j,-j} is inside one tick-loop; mine is in a bridge). So the
question was a category error.

The answerable question is a search over GENERATORS, not relabellings:
  left-g6 orbits depend on g6 ALONE, so g6 fixes the fiber partition and g5
  only fixes the loop labelling. Sweep every order-6 g6 and every order-5 g5.

Corpus target, stated as CONTENT (numbering-independent), from
Icosian_Fiber_Loop_Incidence_Grammar_120945Z:
  * exactly 2 fibers lie wholly inside one tick-loop ("service loops")
  * one carries {+1,-1}; the other carries {+j,-j}
  * g6 lives in the first of those
"""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
import contextlib
import io
import itertools
import sys
from collections import Counter

import sympy as sp

sys.path.insert(0, _os.path.join(_ROOT, "sim144"))

with contextlib.redirect_stdout(io.StringIO()):
    import verify_tick_pure as T

V, qmul, qhalf, idx, qorder = T.V, T.qmul, T.qhalf, T.idx, T.qorder

K = sp.Matrix([[108, 48, 24, 0], [48, 60, 48, 24],
               [24, 48, 60, 48], [0, 24, 48, 108]])

ONE = ((2, 0), (0, 0), (0, 0), (0, 0))
NEG = ((-2, 0), (0, 0), (0, 0), (0, 0))
JP = ((0, 0), (0, 0), (2, 0), (0, 0))
JM = ((0, 0), (0, 0), (-2, 0), (0, 0))


def orb(m):
    seen = [False] * 120
    out = []
    for s in range(120):
        if seen[s]:
            continue
        c = [s]
        seen[s] = True
        x = m[s]
        while x != s:
            c.append(x)
            seen[x] = True
            x = m[x]
        out.append(c)
    return out


def perm_of(f):
    try:
        return [idx[f(v)] for v in V]
    except (KeyError, ValueError):
        return None


o5 = [v for v in V if qorder(v) == 5]
o6 = [v for v in V if qorder(v) == 6]
print(f"order-5 elements: {len(o5)}   order-6 elements: {len(o6)}"
      f"   pairs: {len(o5)*len(o6)}")
print("  (my record says 480 valid ticks — this is where that number comes from)\n")

# ---- step 1: g6 alone decides the fiber partition -----------------------
print("=== STEP 1: sweep g6. Does any g6 put {+1,-1} AND {+j,-j} in service fibers? ===")
cands = []
for g6 in o6:
    m = perm_of(lambda v, g=g6: qhalf(qmul(g, v)))
    if m is None:
        continue
    fib = orb(m)
    if len(fib) != 20 or any(len(f) != 6 for f in fib):
        continue
    cands.append((g6, fib))
print(f"  order-6 elements giving 20 clean orbits of 6: {len(cands)} of {len(o6)}")

# ---- step 2: pair with g5 to get the loops, then test by CONTENT -------
print("\n=== STEP 2: pair with g5 for a valid tick, then test service content ===")
hits = []
checked = 0
for g6, fib in cands:
    for g5 in o5:
        m = perm_of(lambda v, a=g5, b=g6: qhalf(qhalf(qmul(qmul(a, v), b))))
        if m is None:
            continue
        loops = orb(m)
        if len(loops) != 4 or any(len(c) != 30 for c in loops):
            continue
        # the fold must be C^15 = -I
        p = list(range(120))
        for _ in range(15):
            p = [m[x] for x in p]
        if any(V[p[i]] != tuple((-a, -b) for a, b in V[i]) for i in range(120)):
            continue
        checked += 1
        lid = {n: k for k, c in enumerate(loops) for n in c}
        svc = [f for f in fib if len({lid[n] for n in f}) == 1]
        if len(svc) != 2:
            continue
        carried = [{V[n] for n in f} for f in svc]
        has1 = any({ONE, NEG} <= c for c in carried)
        hasj = any({JP, JM} <= c for c in carried)
        if has1 and hasj:
            M = sp.Matrix([[sum(1 for n in f if lid[n] == k) for k in range(4)]
                           for f in fib])
            G = M.T * M
            okK = any(all(G[q[i], q[j]] == K[i, j] for i in range(4) for j in range(4))
                      for q in itertools.permutations(range(4)))
            pat = Counter(tuple(sorted((Counter(lid[n] for n in f).get(k, 0)
                                        for k in range(4)), reverse=True)) for f in fib)
            g6_in_svc = any(idx[g6] in f for f in svc)
            hits.append((g6, g5, dict(pat), okK, g6_in_svc))

print(f"  valid ticks found (4x30 loops AND C^15 = -I): {checked}")
print(f"  of those, configurations matching the CORPUS's service content: {len(hits)}")

if hits:
    g6, g5, pat, okK, g6svc = hits[0]
    print("\n  === A MATCHING CONFIGURATION ===")
    print(f"    g6 = {g6}   order {qorder(g6)}")
    print(f"    g5 = {g5}   order {qorder(g5)}")
    print(f"    fiber -> loop patterns   : {pat}")
    print(f"    M^T M == K up to relabel : {okK}")
    print(f"    g6 lives in a service fiber (doc says yes) : {g6svc}")
    print(f"\n  distinct g6 values that work: "
          f"{len({h[0] for h in hits})} of {len(o6)}")
else:
    print("\n  NONE. That is a real negative only if the sweep is complete —")
    print("  and it is: every order-6 x order-5 pair was enumerated.")

print("\n=== CONTROL: my own pair must NOT be among the matches ===")
mine = (T.g6, T.g5)
print(f"  my g6 = {T.g6}")
print(f"  my pair matches the corpus content: "
      f"{any(h[0] == T.g6 and h[1] == T.g5 for h in hits)}  (expect False)")
