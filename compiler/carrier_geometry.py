"""Pure 600-cell geometry used by the compiler and reproducibility tests.

This module deliberately contains no GUI imports. It is the computational
subset of the original 600-cell studio needed to rebuild the 120 unit
icosians, their 720 edges, and their 1,200 triangular faces.
"""

from __future__ import annotations

import itertools
import math

import numpy as np


PHI = (1.0 + math.sqrt(5.0)) / 2.0


def permutation_parity(permutation: tuple[int, ...]) -> int:
    inversions = 0
    for i in range(len(permutation)):
        for j in range(i + 1, len(permutation)):
            inversions += permutation[i] > permutation[j]
    return inversions & 1


def build_600_cell_vertices() -> np.ndarray:
    """Return the 120 unit quaternions of the binary icosahedral group 2I."""
    vertices: list[tuple[float, float, float, float]] = []

    for axis in range(4):
        for sign in (-1.0, 1.0):
            vertex = [0.0, 0.0, 0.0, 0.0]
            vertex[axis] = sign
            vertices.append(tuple(vertex))

    vertices.extend(itertools.product((-0.5, 0.5), repeat=4))

    base = (0.0, 0.5, PHI / 2.0, 1.0 / (2.0 * PHI))
    seen_permutations: set[tuple[float, ...]] = set()
    for permutation in itertools.permutations(range(4)):
        if permutation_parity(permutation):
            continue
        permuted = tuple(base[i] for i in permutation)
        if permuted in seen_permutations:
            continue
        seen_permutations.add(permuted)
        nonzero = [i for i, value in enumerate(permuted) if value != 0.0]
        for signs in itertools.product((-1.0, 1.0), repeat=3):
            vertex = list(permuted)
            for index, sign in zip(nonzero, signs):
                vertex[index] *= sign
            vertices.append(tuple(vertex))

    unique: list[tuple[float, float, float, float]] = []
    seen: set[tuple[float, ...]] = set()
    for vertex in vertices:
        key = tuple(round(value, 12) for value in vertex)
        if key not in seen:
            unique.append(vertex)
            seen.add(key)

    result = np.asarray(unique, dtype=float)
    if result.shape != (120, 4):
        raise RuntimeError(f"expected 120 vertices, generated {result.shape[0]}")
    if not np.allclose(np.linalg.norm(result, axis=1), 1.0):
        raise RuntimeError("generated 2I vertices are not all unit quaternions")
    return result


def build_edges(vertices: np.ndarray) -> np.ndarray:
    """Derive the 720 edges from the minimum pairwise distance."""
    deltas = vertices[:, None, :] - vertices[None, :, :]
    distance_squared = np.einsum("ijk,ijk->ij", deltas, deltas)
    upper = np.triu_indices(len(vertices), 1)
    edge_distance_squared = float(np.min(distance_squared[upper]))
    mask = np.triu(np.isclose(distance_squared, edge_distance_squared, atol=1e-9), 1)
    edges = np.argwhere(mask).astype(np.int64)
    if edges.shape != (720, 2):
        raise RuntimeError(f"expected 720 edges, generated {edges.shape[0]}")
    return edges


def build_triangular_faces(vertex_count: int, edges: np.ndarray) -> np.ndarray:
    """Enumerate the 1,200 triangular faces as graph 3-cliques."""
    neighbors = [set() for _ in range(vertex_count)]
    for a, b in edges:
        neighbors[int(a)].add(int(b))
        neighbors[int(b)].add(int(a))

    faces: list[tuple[int, int, int]] = []
    for a in range(vertex_count):
        for b in (value for value in neighbors[a] if value > a):
            shared = neighbors[a].intersection(neighbors[b])
            for c in (value for value in shared if value > b):
                faces.append((a, b, c))

    result = np.asarray(faces, dtype=np.int64)
    if result.shape != (1200, 3):
        raise RuntimeError(f"expected 1,200 faces, generated {result.shape[0]}")
    return result
