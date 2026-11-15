#!/usr/bin/env python3
"""
plate.py -- ONE UP PLATE in the FRAMEWORK'S OWN NUMBERING. 120 nodes, exact.

NUMBERING IS NOT MINE. It is fixed by `Compute Model/Architecture/
Lattice_geometry_generator.py`: build the 120 vertices, then sort
lexicographically by (w, x, y, z). Node index = lexicographic rank.
That generator uses float coordinates and 1e-6 rounding; this file does the
same ordering in EXACT Z[phi], and then checks index-for-index that the two
agree. If they disagree the exact one is not automatically right -- it means
the numbering is ambiguous and has to be settled before any per-node claim.

THE TICK IS TWO-SIDED:  C(q) = g5 . q . g6
  left-multiply by the order-5 generator, right-multiply by the order-6 one.
  `Golden_Node_ALU_and_Tick` states it ("The framework's tick is two-sided")
  and the generator computes it as qm(qm(g5,v),g6). g5 and g6 are the FIRST
  order-5 and order-6 elements in the canonical ordering, so the tick is
  determined by the numbering and is not a free choice here.

A NODE IS NINE INTEGERS: four golden pairs (8 ints) + one scale integer s.

PREDICTIONS, stated before the run and not inside any print:
  - my exact ordering agrees with the float generator's on all 120
  - adjacency (inner product phi/2) is 12-regular
  - the w = phi/2 shell holds 12 nodes; the w = 0 shell holds 30
  - C has order 30, four cycles of 30, C^15 is the antipodal map, C^30 = I
  - one tick costs 128 integer multiplies and 144 integer adds

Every print is a fact. No verdict strings.
"""
from collections import Counter

from zphi import (ZERO, ONE, PHI, TWO, QONE, build_2I,
                  qmul, qneg, qconj, qnorm2, zadd, zmul, zsub)

# ------------------------------------------------------- exact ordering of Z[phi]

def zsign(u):
    """Exact sign of a + b*phi, phi = (1+sqrt5)/2. No floats.
    a + b*phi = ((2a+b) + b*sqrt5)/2, so sign is the sign of A + B*sqrt5."""
    a, b = u
    A, B = 2 * a + b, b
    if B == 0:
        return (A > 0) - (A < 0)
    if A >= 0 and B > 0:
        return 1
    if A <= 0 and B < 0:
        return -1
    # mixed signs: compare A^2 against 5B^2
    lhs, rhs = A * A, 5 * B * B
    if A > 0:                      # B < 0
        return 1 if lhs > rhs else (-1 if lhs < rhs else 0)
    return -1 if lhs > rhs else (1 if lhs < rhs else 0)


def zcmp(u, v):
    return zsign(zsub(u, v))


def qkey(q):
    """A sort key for a numerator-over-2 quaternion, by exact coordinate order."""
    import functools
    return functools.cmp_to_key(lambda a, b: 0)  # unused; see sort below


# ------------------------------------------------------- the plate, canonically ordered

import functools


def _qcmp(p, q):
    for i in range(4):
        c = zcmp(p[i], q[i])
        if c:
            return c
    return 0


V = sorted(build_2I(), key=functools.cmp_to_key(_qcmp))
IDX = {v: n for n, v in enumerate(V)}
N = len(V)

print("=== THE NODE SET, canonical lexicographic order ===")
print(f"vertices / distinct       : {len(V)} / {len(set(V))}")
print(f"numerator norms           : {dict(Counter(qnorm2(v) for v in V))}   (unit <=> (4,0))")
fam = Counter((sum(1 for c in v if c != ZERO), any(c[1] != 0 for c in v)) for v in V)
print(f"(nonzero coords, has phi) : {dict(fam)}")

inside = sum(1 for a in V for b in V if qmul(a, b) in IDX)
print(f"products in the set       : {inside} / {N * N}")
print(f"negatives in the set      : {sum(1 for v in V if qneg(v) in IDX)} / {N}")

CENTER = IDX[(TWO, ZERO, ZERO, ZERO)]
NEG = IDX[((-2, 0), ZERO, ZERO, ZERO)]
print(f"CENTER (+1) node index    : {CENTER}")
print(f"NEG    (-1) node index    : {NEG}")

# ------------------------------------------------------- agreement with the float generator

import math

phi_f = (1 + math.sqrt(5)) / 2


def tofloat(q):
    return tuple(round((c[0] + c[1] * phi_f) / 2, 6) for c in q)


float_sorted = sorted((tofloat(v) for v in V))
mine = [tofloat(v) for v in V]
print()
print("=== AGREEMENT WITH Lattice_geometry_generator.py's ORDERING ===")
print(f"exact order == float lexicographic order : {sum(1 for a, b in zip(mine, float_sorted) if a == b)} / {N}")
print(f"distinct float coordinate tuples         : {len(set(mine))} / {N}")

# ------------------------------------------------------- orders, and the two generators

orders = {}
for n, v in enumerate(V):
    acc, k = v, 1
    while acc != QONE:
        acc = qmul(acc, v)
        k += 1
    orders[n] = k
print()
print("=== ELEMENT ORDERS ===")
print(f"order -> count            : {dict(sorted(Counter(orders.values()).items()))}")
G5 = next(n for n in range(N) if orders[n] == 5)
G6 = next(n for n in range(N) if orders[n] == 6)
print(f"g5 = first order-5 node   : {G5}   coords {tofloat(V[G5])}")
print(f"g6 = first order-6 node   : {G6}   coords {tofloat(V[G6])}")

# ------------------------------------------------------- adjacency and shells

print()
print("=== ADJACENCY (600-cell edges: inner product phi/2) ===")
# numerator inner product == 2*phi == (0,2) <=> real inner product phi/2
TARGET = (0, 2)


def qdot(p, q):
    return zadd(zadd(zadd(zmul(p[0], q[0]), zmul(p[1], q[1])), zmul(p[2], q[2])), zmul(p[3], q[3]))


adjacency = [[] for _ in range(N)]
for i in range(N):
    for j in range(N):
        if i != j and qdot(V[i], V[j]) == TARGET:
            adjacency[i].append(j)
print(f"degree distribution       : {dict(Counter(len(a) for a in adjacency))}")

print()
print("=== LATITUDE SHELLS (by the w component) ===")
shell = Counter()
for v in V:
    shell[v[0]] += 1
for w in sorted(shell, key=zsign, reverse=True):
    print(f"  w_numerator {str(w):>8s}  ->  {shell[w]:3d} nodes")
print(f"w == phi   (real phi/2) shell : {shell.get(PHI, 0)} nodes")
print(f"w == 0     (equator)    shell : {shell.get(ZERO, 0)} nodes")

# ------------------------------------------------------- the two-sided tick

g5, g6 = V[G5], V[G6]
TICK = [IDX[qmul(qmul(g5, v), g6)] for v in V]
ANTI = [IDX[qneg(v)] for v in V]


def papply(p, k):
    out = list(range(len(p)))
    for _ in range(k):
        out = [p[x] for x in out]
    return out


def porder(p):
    ident = list(range(len(p)))
    cur = list(p)
    for n in range(1, 4 * len(p)):
        if cur == ident:
            return n
        cur = [p[x] for x in cur]
    return None


def cycles(p):
    seen = [False] * len(p)
    out = []
    for s in range(len(p)):
        if seen[s]:
            continue
        c, x = [], s
        while not seen[x]:
            seen[x] = True
            c.append(x)
            x = p[x]
        out.append(c)
    return out


print()
print("=== THE TICK  C(q) = g5 . q . g6  (two-sided) ===")
cy = cycles(TICK)
c15, c30 = papply(TICK, 15), papply(TICK, 30)
print(f"permutation order         : {porder(TICK)}")
print(f"cycles                    : {len(cy)}  sizes {dict(Counter(len(x) for x in cy))}")
print(f"C^15 == antipodal map     : {sum(1 for n in range(N) if c15[n] == ANTI[n])} / {N}")
print(f"C^15 fixed points         : {sum(1 for n in range(N) if c15[n] == n)}")
print(f"C^30 == identity          : {sum(1 for n in range(N) if c30[n] == n)} / {N}")
print(f"nodes whose tick-image is a neighbour : {sum(1 for n in range(N) if TICK[n] in adjacency[n])} / {N}")

# one-sided controls: neither side alone is the tick
L = [IDX[qmul(g5, v)] for v in V]
R = [IDX[qmul(v, g6)] for v in V]
for lab, P in (("left only  g5.q", L), ("right only q.g6", R)):
    cyp = cycles(P)
    print(f"{lab:16s} : perm order {porder(P):3d}  cycles {len(cyp)} sizes {dict(Counter(len(x) for x in cyp))}")

# ------------------------------------------------------- the ALU cost of one tick

class Count:
    mult = 0
    add = 0


def czmul(u, v):
    a, b = u
    c, d = v
    Count.mult += 4
    Count.add += 3
    return (a * c + b * d, a * d + b * c + b * d)


def czadd(u, v):
    Count.add += 2
    return (u[0] + v[0], u[1] + v[1])


def czsub(u, v):
    Count.add += 2
    return (u[0] - v[0], u[1] - v[1])


def cqmul(p, q):
    w1, x1, y1, z1 = p
    w2, x2, y2, z2 = q
    w = czsub(czsub(czsub(czmul(w1, w2), czmul(x1, x2)), czmul(y1, y2)), czmul(z1, z2))
    x = czadd(czsub(czadd(czmul(w1, x2), czmul(x1, w2)), czmul(z1, y2)), czmul(y1, z2))
    y = czadd(czadd(czsub(czmul(w1, y2), czmul(x1, z2)), czmul(y1, w2)), czmul(z1, x2))
    z = czadd(czsub(czadd(czmul(w1, z2), czmul(x1, y2)), czmul(y1, x2)), czmul(z1, w2))
    return (w, x, y, z)


print()
print("=== ALU COST, counted by instrumenting the arithmetic ===")
Count.mult = Count.add = 0
cqmul(V[0], V[1])
print(f"one quaternion multiply   : {Count.mult} int-mult, {Count.add} int-add")
Count.mult = Count.add = 0
cqmul(cqmul(g5, V[0]), g6)
print(f"one tick (2 qmul)         : {Count.mult} int-mult, {Count.add} int-add")
Count.mult = Count.add = 0
for _ in range(30):
    cqmul(cqmul(g5, V[0]), g6)
print(f"full cycle (30 ticks)     : {Count.mult} int-mult, {Count.add} int-add")
print(f"node state size           : 4 golden pairs = 8 ints, + 1 scale int = 9 ints")

# ------------------------------------------------------- negative controls

print()
print("=== NEGATIVE CONTROLS ===")
for lab, a, b in (("g6 . q . g5 (sides swapped)", g6, g5),
                  ("g5 . q . g5", g5, g5),
                  ("g6 . q . g6", g6, g6)):
    P = [IDX[qmul(qmul(a, v), b)] for v in V]
    cyp = cycles(P)
    p15 = papply(P, 15)
    print(f"{lab:28s}: order {str(porder(P)):>4s}  cycles {len(cyp)} sizes {dict(Counter(len(x) for x in cyp))}"
          f"  C^15==anti {sum(1 for n in range(N) if p15[n] == ANTI[n])}/{N}")
BAD = list(TICK)
BAD[0], BAD[1] = BAD[1], BAD[0]
cyb = cycles(BAD)
print(f"{'planted swap of two images':28s}: order {str(porder(BAD)):>4s}  cycles {len(cyb)} sizes {dict(Counter(len(x) for x in cyb))}")
print(f"{'wrong adjacency target (0,1)':28s}: degrees {dict(Counter(sum(1 for j in range(N) if j != i and qdot(V[i], V[j]) == (0, 1)) for i in range(N)))}")
