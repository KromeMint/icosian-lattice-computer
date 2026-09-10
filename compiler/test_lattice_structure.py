"""
Regression tests for the derived structure of the 2I carrier.

These assert the Prime Framework corpus numbers against a cold computation
from the 120 vertices, so a change to the geometry or the tick search that
breaks the documented structure fails here rather than silently.
"""
import numpy as np
import pytest

from carrier_geometry import build_600_cell_vertices, build_edges
from lattice_structure import Lattice, cycles, qmul, quaternion_order


@pytest.fixture(scope="module")
def lattice():
    vertices = build_600_cell_vertices()
    return Lattice(vertices, build_edges(vertices))


def test_carrier_is_twelve_regular(lattice):
    assert lattice.n == 120
    assert {len(a) for a in lattice.adjacency} == {12}
    assert sum(len(a) for a in lattice.adjacency) // 2 == 720


def test_group_orders_are_those_of_2I(lattice):
    # The binary icosahedral group has elements of orders 1,2,3,4,5,6,10.
    assert sorted(set(lattice.orders.tolist())) == [1, 2, 3, 4, 5, 6, 10]
    assert (lattice.orders > 0).all()


def test_antipodes_are_negation(lattice):
    for i in range(lattice.n):
        j = int(lattice.antipode[i])
        assert j >= 0
        assert np.allclose(lattice.vertices[j], -lattice.vertices[i])
    # antipode is an involution without fixed points
    assert np.array_equal(lattice.antipode[lattice.antipode], np.arange(lattice.n))
    assert not (lattice.antipode == np.arange(lattice.n)).any()


def test_latitude_ladder(lattice):
    pole = int(np.argmax(lattice.vertices[:, 0]))
    sizes = [len(m) for _, m in lattice.latitude_shells(pole)]
    assert sizes == [1, 12, 20, 12, 30, 12, 20, 12, 1]


def test_causal_ladder_and_diameter(lattice):
    pole = int(np.argmax(lattice.vertices[:, 0]))
    shells = lattice.causal_shells(pole)
    assert [len(s) for s in shells] == [1, 12, 32, 42, 32, 1]
    assert len(shells) - 1 == 5
    # the unique vertex at full depth is the antipode
    assert shells[5] == [int(lattice.antipode[pole])]


def test_causal_ladder_is_vertex_transitive(lattice):
    # The carrier is vertex-transitive, so every vertex sees the same ladder.
    for source in (0, 37, 99):
        assert [len(s) for s in lattice.causal_shells(source)] == [1, 12, 32, 42, 32, 1]


def test_belt_and_cell_centres(lattice):
    pole = int(np.argmax(lattice.vertices[:, 0]))
    assert len(lattice.belt(pole)) == 30
    assert len(lattice.cell_centres(pole)) == 12


def test_tick_is_four_free_loops_of_thirty(lattice):
    assert lattice.tick is not None, "no valid tick permutation was found"
    loops = lattice.clock_loops
    assert len(loops) == 4
    assert {len(c) for c in loops} == {30}
    # free action: no fixed vertex
    assert not (lattice.tick == np.arange(lattice.n)).any()
    # the four loops partition the carrier
    assert sorted(i for c in loops for i in c) == list(range(lattice.n))


def test_tick_generators_have_orders_five_and_six(lattice):
    assert lattice.orders[lattice.g5_index] == 5
    assert lattice.orders[lattice.g6_index] == 6


def test_fold_at_fifteen_and_return_at_thirty(lattice):
    """C^15 = -I (antipode), C^30 = +I — the spinor double cover."""
    step = np.arange(lattice.n)
    for _ in range(15):
        step = lattice.tick[step]
    assert np.array_equal(step, lattice.antipode)
    for _ in range(15):
        step = lattice.tick[step]
    assert np.array_equal(step, np.arange(lattice.n))


def test_apply_tick_matches_loop_traversal(lattice):
    source = 0
    loop = lattice.loop_of(source)
    assert len(loop) == 30
    for t in range(30):
        assert lattice.apply_tick([source], t)[0] == loop[t]


def test_quaternion_helpers():
    identity = np.array([1.0, 0.0, 0.0, 0.0])
    minus_one = np.array([-1.0, 0.0, 0.0, 0.0])
    assert quaternion_order(identity) == 1
    assert quaternion_order(minus_one) == 2
    # i*j = k with the real part in index 0
    i = np.array([0.0, 1.0, 0.0, 0.0])
    j = np.array([0.0, 0.0, 1.0, 0.0])
    k = np.array([0.0, 0.0, 0.0, 1.0])
    assert np.allclose(qmul(i, j), k)


def test_cycles_decomposition():
    perm = np.array([1, 2, 0, 4, 3])
    assert cycles(perm) == [[0, 1, 2], [3, 4]]
