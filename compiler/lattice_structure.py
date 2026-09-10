"""
Structural analysis of the 2I / 600-cell carrier.

Pure computation — no Qt, no VTK — so it can be tested on its own and reused by
the Architecture scripts. Everything here is derived cold from the 120 vertices
that main.build_600_cell_vertices() produces; nothing is hard-coded, and the
self-test at the bottom checks the results against the Prime Framework corpus:

    latitude ladder   1-12-20-12-30-12-20-12-1   (nine shells from a pole)
    causal ladder     1-12-32-42-32-1            (BFS, diameter 5)
    tick C = g5.q.g6  4 disjoint loops of 30, C^15 = -I, C^30 = +I

Vertices are unit quaternions with the real part in column 0.
"""
from __future__ import annotations

import math
from collections import deque

import numpy as np

PHI = (1.0 + math.sqrt(5.0)) / 2.0
TOL = 1e-9


# ------------------------------- quaternions ------------------------------- #

def qmul(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Hamilton product; real part in index 0."""
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return np.array([
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
    ])


def quaternion_order(v: np.ndarray, limit: int = 60) -> int:
    """Smallest k with v^k == 1, or 0 if none within `limit`."""
    identity = np.array([1.0, 0.0, 0.0, 0.0])
    x = v.copy()
    for k in range(1, limit + 1):
        if np.allclose(x, identity, atol=TOL):
            return k
        x = qmul(x, v)
    return 0


class Lattice:
    """The 120-vertex carrier with its derived structure."""

    def __init__(self, vertices: np.ndarray, edges: np.ndarray):
        self.vertices = np.asarray(vertices, dtype=float)
        self.edges = np.asarray(edges, dtype=np.int64)
        self.n = len(self.vertices)

        self._index = {self._key(v): i for i, v in enumerate(self.vertices)}
        self.adjacency = self._build_adjacency()
        self.orders = np.array([quaternion_order(v) for v in self.vertices])
        self.antipode = self._build_antipodes()

        self.g5_index, self.g6_index, self.tick = self._find_tick()
        self.clock_loops = cycles(self.tick) if self.tick is not None else []

    # -- lookup -- #

    @staticmethod
    def _key(v: np.ndarray) -> tuple:
        return tuple(np.round(v, 6) + 0.0)   # +0.0 normalises -0.0 to 0.0

    def index_of(self, v: np.ndarray) -> int | None:
        return self._index.get(self._key(v))

    # -- structure -- #

    def _build_adjacency(self) -> list[list[int]]:
        adj: list[list[int]] = [[] for _ in range(self.n)]
        for a, b in self.edges:
            adj[int(a)].append(int(b))
            adj[int(b)].append(int(a))
        return [sorted(row) for row in adj]

    def _build_antipodes(self) -> np.ndarray:
        out = np.full(self.n, -1, dtype=np.int64)
        for i, v in enumerate(self.vertices):
            j = self.index_of(-v)
            if j is not None:
                out[i] = j
        return out

    def _find_tick(self):
        """
        The tick is C : q -> g5 . q . g6 with ord(g5)=5, ord(g6)=6.

        Not every such pair gives the corpus tick, so we search in index order
        for the first pair whose permutation acts freely as 4 loops of 30 with
        the antipodal fold at step 15 (C^15 = -I). Deterministic for a given
        vertex ordering.
        """
        fives = [i for i in range(self.n) if self.orders[i] == 5]
        sixes = [i for i in range(self.n) if self.orders[i] == 6]
        for i in fives:
            g5 = self.vertices[i]
            for j in sixes:
                g6 = self.vertices[j]
                perm = np.empty(self.n, dtype=np.int64)
                ok = True
                for k, v in enumerate(self.vertices):
                    t = self.index_of(qmul(qmul(g5, v), g6))
                    if t is None:
                        ok = False
                        break
                    perm[k] = t
                if not ok:
                    continue
                loops = cycles(perm)
                if len(loops) != 4 or any(len(c) != 30 for c in loops):
                    continue
                if not self._folds_at_15(perm):
                    continue
                return i, j, perm
        return None, None, None

    def _folds_at_15(self, perm: np.ndarray) -> bool:
        """C^15 must send every vertex to its antipode."""
        step = np.arange(self.n)
        for _ in range(15):
            step = perm[step]
        return bool(np.array_equal(step, self.antipode))

    # -- queries -- #

    def neighbors(self, i: int) -> list[int]:
        return self.adjacency[i]

    def causal_shells(self, source: int) -> list[list[int]]:
        """BFS levels from `source`. Corpus: 1-12-32-42-32-1, diameter 5."""
        depth = {source: 0}
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for w in self.adjacency[u]:
                if w not in depth:
                    depth[w] = depth[u] + 1
                    queue.append(w)
        shells: list[list[int]] = [[] for _ in range(max(depth.values()) + 1)]
        for v, d in depth.items():
            shells[d].append(v)
        return [sorted(s) for s in shells]

    def latitude_shells(self, pole: int) -> list[tuple[float, list[int]]]:
        """
        Shell by inner product with `pole`. The nine overlaps are
        {+1, +phi/2, +1/2, +psi/2, 0, -psi/2, -1/2, -phi/2, -1},
        with multiplicities 1-12-20-12-30-12-20-12-1.
        """
        overlaps = self.vertices @ self.vertices[pole]
        buckets: dict[float, list[int]] = {}
        for i, o in enumerate(overlaps):
            key = round(float(o), 6)
            buckets.setdefault(key, []).append(i)
        return [(k, sorted(buckets[k])) for k in sorted(buckets, reverse=True)]

    def belt(self, pole: int) -> list[int]:
        """The 30 vertices orthogonal to the pole — the exchange bus."""
        overlaps = self.vertices @ self.vertices[pole]
        return sorted(int(i) for i in np.where(np.abs(overlaps) < TOL)[0])

    def cell_centres(self, pole: int) -> list[int]:
        """The 12 nearest neighbours of the pole — the icosahedron of centres."""
        return list(self.adjacency[pole])

    def loop_of(self, i: int) -> list[int]:
        """The clock loop containing vertex i, in traversal order."""
        for loop in self.clock_loops:
            if i in loop:
                k = loop.index(i)
                return loop[k:] + loop[:k]
        return []

    def apply_tick(self, indices, times: int = 1):
        """Advance a set of vertex indices along the tick permutation."""
        out = np.asarray(list(indices), dtype=np.int64)
        for _ in range(times):
            out = self.tick[out]
        return out.tolist()


def cycles(perm: np.ndarray) -> list[list[int]]:
    """Decompose a permutation into cycles, each starting at its lowest index."""
    n = len(perm)
    seen = [False] * n
    out: list[list[int]] = []
    for start in range(n):
        if seen[start]:
            continue
        cycle = [start]
        seen[start] = True
        j = int(perm[start])
        while j != start:
            cycle.append(j)
            seen[j] = True
            j = int(perm[j])
        out.append(cycle)
    return out


# --------------------------------- self-test -------------------------------- #

if __name__ == "__main__":
    import main as M

    V = M.build_600_cell_vertices()
    E = M.build_edges(V)
    L = Lattice(V, E)

    print("vertices          :", L.n)
    degs = {len(a) for a in L.adjacency}
    print("degree            :", degs, "(expect {12})")
    print("orders present    :", sorted(set(L.orders.tolist())))

    pole = int(np.argmax(V[:, 0]))          # the (1,0,0,0) vertex
    print(f"pole index        : {pole}  {V[pole]}")
    print("antipode of pole  :", L.antipode[pole], V[L.antipode[pole]])

    lat = L.latitude_shells(pole)
    print("latitude ladder   :", "-".join(str(len(m)) for _, m in lat))
    print("  corpus          : 1-12-20-12-30-12-20-12-1")

    causal = L.causal_shells(pole)
    print("causal ladder     :", "-".join(str(len(s)) for s in causal),
          f" diameter {len(causal) - 1}")
    print("  corpus          : 1-12-32-42-32-1, diameter 5")

    print("belt (30)         :", len(L.belt(pole)))
    print("cell centres (12) :", len(L.cell_centres(pole)))

    if L.tick is None:
        print("tick              : NOT FOUND")
    else:
        print(f"tick g5/g6 index  : {L.g5_index} / {L.g6_index}")
        print("clock loops       :", len(L.clock_loops), "x",
              sorted({len(c) for c in L.clock_loops}))
        step = np.arange(L.n)
        for _ in range(15):
            step = L.tick[step]
        print("C^15 == antipode  :", bool(np.array_equal(step, L.antipode)))
        for _ in range(15):
            step = L.tick[step]
        print("C^30 == identity  :", bool(np.array_equal(step, np.arange(L.n))))
