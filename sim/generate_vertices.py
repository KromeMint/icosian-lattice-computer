#!/usr/bin/env python3
"""Emit exact Z[phi] vertex table + perm C for the WHERE=WHAT TB.

Same carrier construction as Lattice_geometry_generator.py.
Every vertex is stored as four golden pairs over 2 (s=1).
"""
from __future__ import annotations

import math
from itertools import permutations, product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "generated"
phi = (1 + math.sqrt(5)) / 2


def build_carrier():
    V = set()
    for i in range(4):
        for s in (1, -1):
            v = [0, 0, 0, 0]
            v[i] = s
            V.add(tuple(v))
    for s in product((0.5, -0.5), repeat=4):
        V.add(s)
    base = [0.0, 0.5, phi / 2, (phi - 1) / 2]

    def is_even(p):
        p = list(p)
        seen = [False] * 4
        c = 0
        for i in range(4):
            if seen[i]:
                continue
            j, l = i, 0
            while not seen[j]:
                seen[j] = True
                j = p[j]
                l += 1
            c += l - 1
        return c % 2 == 0

    for p in permutations(range(4)):
        if not is_even(p):
            continue
        arr = [base[p[i]] for i in range(4)]
        nz = [i for i in range(4) if abs(arr[i]) > 1e-12]
        for signs in product((1, -1), repeat=len(nz)):
            v = list(arr)
            for k, i in enumerate(nz):
                v[i] *= signs[k]
            V.add(tuple(round(c, 10) for c in v))
    V = [np.array(v) for v in V]
    V = sorted(V, key=lambda v: (round(v[0], 6), round(v[1], 6),
                                 round(v[2], 6), round(v[3], 6)))
    return V


def qm(a, b):
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return np.array([
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
    ])


def order(v):
    x = v.copy()
    for k in range(1, 61):
        if np.allclose(x, [1, 0, 0, 0], atol=1e-9):
            return k
        x = qm(x, v)
    return 0


def rec(x):
    best = None
    for den, s in ((1, 0), (2, 1)):
        for a in range(-4, 5):
            for b in range(-4, 5):
                err = abs((a + b * phi) / den - x)
                if best is None or err < best[0]:
                    best = (err, a, b, s)
    if best[0] > 1e-8:
        raise SystemExit(f"unrecognized coord {x} err={best[0]}")
    return best[1], best[2], best[3]


def to_over2(a, b, s):
    if s == 0:
        return 2 * a, 2 * b
    return a, b


def hex32(n):
    return f"{n & 0xFFFFFFFF:08x}"


def main():
    V = build_carrier()
    idx = {tuple(np.round(v, 6)): i for i, v in enumerate(V)}

    def I(v):
        return int(idx[tuple(np.round(v, 6))])

    g5 = next(v for v in V if order(v) == 5)
    g6 = next(v for v in V if order(v) == 6)
    perm = []
    verts = []
    for v in V:
        pairs = []
        for c in v:
            a, b, s = rec(c)
            pairs.extend(to_over2(a, b, s))
        verts.append(pairs)  # 8 ints, implied s=1
        perm.append(I(qm(qm(g5, v), g6)))

    OUT.mkdir(exist_ok=True)
    with (OUT / "vertices.hex").open("w") as f:
        for row in verts:
            f.write(" ".join(hex32(n) for n in row) + "\n")
    with (OUT / "perm.hex").open("w") as f:
        for d in perm:
            f.write(f"{d:02x}\n")
    with (OUT / "tick1_expected.hex").open("w") as f:
        for d in perm:
            f.write(" ".join(hex32(4 * n) for n in verts[d]) + "\n")
    # 1080-word file image: 8 lanes + s=1 per node. 16-bit hex for W=16 load.
    with (OUT / "machine_init.hex").open("w") as f:
        for row in verts:
            for n in row:
                f.write(f" {n & 0xFFFF:04x}")
            f.write(" 0001\n")
    with (OUT / "machine_I0.hex").open("w") as f:
        f.write("0001 " + " ".join(["0000"] * 8) + "\n")  # I at node 0, s=0
        for _ in range(119):
            f.write(" ".join(["0000"] * 9) + "\n")
    print(f"wrote 120 vertices, perm unique={len(set(perm))} -> {OUT}")


if __name__ == "__main__":
    main()
