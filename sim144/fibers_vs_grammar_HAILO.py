#!/usr/bin/env python3
"""Are the LEFT-g6 orbits the corpus's H6 fibers, or just an orbit system with
the same incidence statistics?

That was the explicit bound I put on 032124Z: "I compared signatures, not
membership lists." The grammar document carries all 20 node lists, so the
set-of-sets comparison is available and settles it.

Two possible negatives, and they mean different things:
  no match + statistics agree  -> same object, DIFFERENT node numbering
  no match + statistics differ -> different object
So the script reports both, and does not collapse them.
"""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
import contextlib
import io
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, _os.path.join(_ROOT, "sim144"))

with contextlib.redirect_stdout(io.StringIO()):
    import verify_tick_pure as T

V, g5, g6, qmul, qhalf, idx = T.V, T.g5, T.g6, T.qmul, T.qhalf, T.idx

DOC = Path.home() / "Desktop/KV260-scan15/_text/Icosian_Fiber_Loop_Incidence_Grammar_120945Z.txt"


def orbits(m):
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


# ---- mine: the tick, its loops, and the left-g6 orbits -------------------
C = lambda v: qhalf(qhalf(qmul(qmul(g5, v), g6)))          # noqa: E731
loops = orbits([idx[C(v)] for v in V])
lid = {i: k for k, L in enumerate(loops) for i in L}
mine = orbits([idx[qhalf(qmul(g6, v))] for v in V])

print(f"mine : {len(mine)} left-g6 orbits, sizes {sorted(set(len(o) for o in mine))}")
print(f"       tick loops {len(loops)} x {sorted(set(len(L) for L in loops))}")

# ---- theirs: parse the 20 node lists out of the grammar table -----------
txt = DOC.read_text()
doc_sets = [tuple(sorted(int(x) for x in m.split(",")))
            for m in re.findall(r"\[([0-9]+(?:, *[0-9]+)+)\]", txt)]
# the table lists each fiber once; later prose repeats the two service loops
uniq, seen_s = [], set()
for s in doc_sets:
    if len(s) == 6 and s not in seen_s:
        seen_s.add(s)
        uniq.append(s)
print(f"theirs: {len(uniq)} distinct 6-node lists parsed from the document")
flat = [n for s in uniq for n in s]
print(f"        covers {len(set(flat))} distinct nodes, every node once: "
      f"{len(flat) == len(set(flat)) == 120}")

# ---- THE DECISIVE TEST ---------------------------------------------------
mine_sets = {tuple(sorted(o)) for o in mine}
their_sets = set(uniq)
print("\n=== SET-OF-SETS COMPARISON ===")
print(f"  identical partitions : {mine_sets == their_sets}")
print(f"  fibers in common     : {len(mine_sets & their_sets)} of 20")
if mine_sets != their_sets:
    only_mine = sorted(mine_sets - their_sets)[:3]
    only_doc = sorted(their_sets - mine_sets)[:3]
    print(f"  only mine (first 3)  : {only_mine}")
    print(f"  only doc  (first 3)  : {only_doc}")

# ---- and the statistics, which separate the two kinds of negative -------
print("\n=== STATISTICS, which distinguish 'different object' from 'different numbering' ===")
mine_pat = Counter(tuple(sorted((Counter(lid[i] for i in o).get(k, 0)
                                 for k in range(4)), reverse=True)) for o in mine)
their_pat = Counter(tuple(sorted((Counter(lid[i] for i in s).get(k, 0)
                                  for k in range(4)), reverse=True)) for s in uniq)
print(f"  mine   patterns : {dict(mine_pat)}")
print(f"  theirs patterns : {dict(their_pat)}  (scored against MY loop labelling)")
print(f"  statistics agree: {mine_pat == their_pat}")

# ---- the document's own two service loops, named, as a spot anchor ------
print("\n=== THE DOCUMENT'S TWO NAMED SERVICE LOOPS ===")
svc = [(0, 13, 32, 87, 106, 119), (55, 57, 58, 61, 62, 64)]
for s in svc:
    inmine = tuple(sorted(s)) in mine_sets
    ls = sorted({lid[i] for i in s})
    print(f"  {s}  is one of my orbits: {inmine}   my loops touched: {ls}")
print("  (doc says these are the two intra-plate service loops, in loops 0 and 3,")
print("   carrying {+1,-1} and {+j,-j}, and that g6 = node 87 lives in the first)")
print(f"  is node 87 in the first list : {87 in svc[0]}")

print("\n=== CONTROL: the RIGHT-g6 orbits must NOT match the document ===")
theirs_right = {tuple(sorted(o)) for o in orbits([idx[qhalf(qmul(v, g6))] for v in V])}
print(f"  right-g6 partition == document : {theirs_right == their_sets}")
print(f"  right-g6 fibers in common      : {len(theirs_right & their_sets)} of 20")
