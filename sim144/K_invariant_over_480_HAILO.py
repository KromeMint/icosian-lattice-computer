#!/usr/bin/env python3
"""Is K an invariant of the CARRIER, or of a generator choice?

Sweeps all 480 (g5, g6) pairs — 24 order-5 x 20 order-6 — and for each:
  * builds the tick C(q) = g5.q.g6, checks 4 loops of 30
  * builds the H6 fiber system as the LEFT g6 orbits (20 orbits of 6)
  * scores fiber -> tick-loop incidence M (20x4)
  * tests M^T M == K up to loop relabelling (the numbering is a cycles() artifact)

⛔ Saved because I ran this INLINE, which is worse than /tmp, two bells after
writing "a reproduction script lives beside the ledger it proves" into a
milestone about having done the same thing. Third instance.

Milestone: ~/Desktop/K_IS_AN_INVARIANT_OF_THE_CARRIER_480_OF_480_PAIRS_032338Z_NOV26.md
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
PERMS = list(itertools.permutations(range(4)))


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


def main():
    o5 = [v for v in V if qorder(v) == 5]
    o6 = [v for v in V if qorder(v) == 6]
    print(f"order-5: {len(o5)}   order-6: {len(o6)}   pairs: {len(o5)*len(o6)}")

    pats = Counter()
    kok = valid = fold_ok = 0
    for g6 in o6:
        fib = orb([idx[qhalf(qmul(g6, v))] for v in V])
        assert len(fib) == 20 and all(len(f) == 6 for f in fib), "fiber system broke"
        for g5 in o5:
            m = [idx[qhalf(qhalf(qmul(qmul(g5, v), g6)))] for v in V]
            loops = orb(m)
            if len(loops) != 4 or any(len(c) != 30 for c in loops):
                continue
            valid += 1
            p = list(range(120))
            for _ in range(15):
                p = [m[x] for x in p]
            if all(V[p[i]] == tuple((-a, -b) for a, b in V[i]) for i in range(120)):
                fold_ok += 1
            lid = {n: k for k, c in enumerate(loops) for n in c}
            sig = tuple(sorted(Counter(
                tuple(sorted((Counter(lid[n] for n in f).get(k, 0)
                              for k in range(4)), reverse=True)) for f in fib).items()))
            pats[sig] += 1
            M = sp.Matrix([[sum(1 for n in f if lid[n] == k) for k in range(4)]
                           for f in fib])
            G = M.T * M
            if any(all(G[q[i], q[j]] == K[i, j] for i in range(4) for j in range(4))
                   for q in PERMS):
                kok += 1

    print(f"\n  pairs giving 4 loops of 30         : {valid} of {len(o5)*len(o6)}")
    print(f"  of those, C^15 = -I                : {fold_ok} of {valid}")
    print(f"  M^T M == K up to loop relabelling  : {kok} of {valid}")
    print(f"  distinct pattern multisets         : {len(pats)}")
    for sig, n in pats.most_common():
        print(f"    {dict(sig)}  x{n}")

    assert valid == 480 and fold_ok == 480 and kok == 480, "invariance claim failed"
    assert len(pats) == 1, "more than one pattern multiset"
    print("\nALL CHECKS PASS — K is an invariant of the carrier, not of a")
    print("generator choice. One pattern multiset across the entire space.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
