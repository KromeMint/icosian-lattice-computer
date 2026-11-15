#!/usr/bin/env python3
"""
plate_core.py -- the canonical plate, importable. No printing.

Node numbering is the framework's, not mine: build the 120 vertices, sort
lexicographically by (w, x, y, z). Fixed by `Compute Model/Architecture/
Lattice_geometry_generator.py`. The ordering here is done in EXACT Z[phi]
and `plate.py` verifies it agrees with that generator's float ordering on
all 120 nodes.

Exports: V (vertices, numerator-over-2), IDX, N, orders, CENTER, NEG,
         zsign, zcmp, qdot, adjacency, tick(a, b)
"""
import functools

from zphi import ZERO, TWO, QONE, build_2I, qmul, qneg, zadd, zmul, zsub


def zsign(u):
    """Exact sign of a + b*phi. a + b*phi = ((2a+b) + b*sqrt5)/2."""
    a, b = u
    A, B = 2 * a + b, b
    if B == 0:
        return (A > 0) - (A < 0)
    if A >= 0 and B > 0:
        return 1
    if A <= 0 and B < 0:
        return -1
    lhs, rhs = A * A, 5 * B * B
    if A > 0:
        return 1 if lhs > rhs else (-1 if lhs < rhs else 0)
    return -1 if lhs > rhs else (1 if lhs < rhs else 0)


def zcmp(u, v):
    return zsign(zsub(u, v))


def _qcmp(p, q):
    for i in range(4):
        c = zcmp(p[i], q[i])
        if c:
            return c
    return 0


V = sorted(build_2I(), key=functools.cmp_to_key(_qcmp))
IDX = {v: n for n, v in enumerate(V)}
N = len(V)

CENTER = IDX[(TWO, ZERO, ZERO, ZERO)]
NEG = IDX[((-2, 0), ZERO, ZERO, ZERO)]

orders = {}
for _n, _v in enumerate(V):
    _acc, _k = _v, 1
    while _acc != QONE:
        _acc = qmul(_acc, _v)
        _k += 1
    orders[_n] = _k


def qdot(p, q):
    return zadd(zadd(zadd(zmul(p[0], q[0]), zmul(p[1], q[1])),
                     zmul(p[2], q[2])), zmul(p[3], q[3]))


# 600-cell edge: real inner product phi/2 <=> numerator inner product 2*phi
EDGE = (0, 2)
adjacency = [[j for j in range(N) if j != i and qdot(V[i], V[j]) == EDGE]
             for i in range(N)]


def tick(a, b):
    """The two-sided tick as a permutation of node indices: q -> a.q.b"""
    return [IDX[qmul(qmul(a, v), b)] for v in V]
