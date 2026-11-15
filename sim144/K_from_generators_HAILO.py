#!/usr/bin/env python3
"""K is a theorem about g5 and g6 — and left-g6 crosses the tick loops, right does not.

Derives the H6 fiber system as the LEFT g6 orbit decomposition, shows its
loop-incidence M satisfies M^T M = K (up to loop relabelling), and controls the
whole thing against the RIGHT g6 orbits, which are also 20 orbits of 6 and do
NOT give K.

A reproduction script lives beside the ledger it proves. This one was first run
inline, which is worse than /tmp, and the milestone said so.

Milestone: ~/Desktop/K_IS_A_THEOREM_ABOUT_g5_AND_g6_AND_LEFT_CROSSES_THE_LOOPS_WHILE_RIGHT_DOES_NOT_032124Z_NOV26.md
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

# verify_tick_pure builds the exact-integer carrier at top level and prints as it goes
with contextlib.redirect_stdout(io.StringIO()):
    import verify_tick_pure as T

V, g5, g6, qmul, qhalf, idx = T.V, T.g5, T.g6, T.qmul, T.qhalf, T.idx

K = sp.Matrix([[108, 48, 24, 0],
               [48, 60, 48, 24],
               [24, 48, 60, 48],
               [0, 24, 48, 108]])


def orbits(m):
    """Cycle-decompose a permutation given as an image list."""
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


def tick_perm():
    C = lambda v: qhalf(qhalf(qmul(qmul(g5, v), g6)))   # noqa: E731
    return [idx[C(v)] for v in V]


def incidence(orbs, lid):
    """The 20x4 fiber -> tick-loop incidence matrix M."""
    return sp.Matrix([[sum(1 for i in o if lid[i] == k) for k in range(4)]
                      for o in orbs])


def equals_K_up_to_relabel(G):
    """A sector relabelling is a pass: the loop numbering is an artifact of cycles()."""
    return [p for p in itertools.permutations(range(4))
            if all(G[p[i], p[j]] == K[i, j] for i in range(4) for j in range(4))]


def main():
    tick = tick_perm()
    loops = orbits(tick)
    lid = {i: k for k, L in enumerate(loops) for i in L}
    print(f"tick: {len(loops)} loops x {sorted(set(len(L) for L in loops))}")
    assert len(loops) == 4 and all(len(L) == 30 for L in loops)

    Lm = [idx[qhalf(qmul(g6, v))] for v in V]      # LEFT  q -> g6.q
    Rm = [idx[qhalf(qmul(v, g6))] for v in V]      # RIGHT q -> q.g6

    for name, m, expect_K in (("LEFT  g6.q", Lm, True), ("RIGHT q.g6", Rm, False)):
        orbs = orbits(m)
        sizes = Counter(len(o) for o in orbs)
        pats = Counter(tuple(sorted((Counter(lid[i] for i in o).get(k, 0)
                                     for k in range(4)), reverse=True))
                       for o in orbs)
        M = incidence(orbs, lid)
        G = M.T * M
        perms = equals_K_up_to_relabel(G)
        print(f"\n=== {name} ===")
        print(f"  orbits            : {len(orbs)}, sizes {dict(sizes)}")
        print(f"  loop-incidence    : {dict(pats)}")
        print(f"  row sums          : {sorted(set(sum(M.row(r)) for r in range(M.rows)))}")
        print(f"  M^T M diagonal    : {[G[i, i] for i in range(4)]}")
        print(f"  == K up to relabel: {bool(perms)}   perms {perms}")
        assert bool(perms) == expect_K, f"{name}: expected K-match {expect_K}"
        if not expect_K:
            per = Counter()
            for o in orbs:
                ls = {lid[i] for i in o}
                assert len(ls) == 1, f"right orbit crosses loops: {ls}"
                per[ls.pop()] += 1
            print(f"  right-orbits per loop: {dict(sorted(per.items()))}  (30/6 = 5)")
            print("  => RIGHT is the G6 factor INSIDE each loop; LEFT crosses them.")

    print("\nALL CHECKS PASS — K is a consequence of g5 and g6, and the")
    print("right-side control fails, so the test discriminates.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
