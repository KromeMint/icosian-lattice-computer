
import numpy as np

from carrier_geometry import build_600_cell_vertices, build_edges, build_triangular_faces


def test_geometry():
    vertices = build_600_cell_vertices()
    edges = build_edges(vertices)
    faces = build_triangular_faces(len(vertices), edges)

    assert vertices.shape == (120, 4)
    assert edges.shape == (720, 2)
    assert faces.shape == (1200, 3)
    assert np.allclose(np.linalg.norm(vertices, axis=1), 1.0)

    degrees = np.zeros(120, dtype=int)
    for a, b in edges:
        degrees[a] += 1
        degrees[b] += 1
    assert np.all(degrees == 12)
