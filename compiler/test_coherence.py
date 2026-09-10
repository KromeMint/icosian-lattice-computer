"""
Tests for the provable part of coherence.

These test closure — that the machine's operations cannot leave the structure
they act on. They deliberately do NOT test the normative claim of Part IV.2,
because that claim has no definition to test against; see coherence.py.
"""
import numpy as np
import pytest

import coherence as C


@pytest.fixture(scope="module")
def carrier():
    return C.carrier()


@pytest.fixture(scope="module")
def prims(carrier):
    lat, _edges = carrier
    return C.primitives(lat)


# ------------------------------- primitives --------------------------------- #

def test_every_primitive_preserves_every_invariant(carrier, prims):
    lat, edges = carrier
    for p in prims:
        results = C.check(p.perm, lat, edges)
        assert all(results.values()), f"{p.name} violated {results}"


def test_tick_is_a_graph_automorphism(carrier):
    lat, edges = carrier
    mapped = {tuple(sorted((int(lat.tick[a]), int(lat.tick[b])))) for a, b in edges}
    assert mapped == edges
    assert len(edges) == 720


def test_scale_link_is_an_automorphism_of_order_six(carrier, prims):
    lat, edges = carrier
    link = next(p for p in prims if p.name.startswith("scale-link"))
    assert C.inv_arrangement(link.perm, lat, edges)
    cur = np.arange(120)
    for k in range(1, 13):
        cur = C.compose(cur, link.perm)
        if np.array_equal(cur, np.arange(120)):
            assert k == 6
            break
    else:
        pytest.fail("scale-link did not return to identity within 12 steps")


def test_scale_link_cubed_is_the_antipode(carrier, prims):
    """S^3 = -I, the corpus's parity flip."""
    lat, _edges = carrier
    link = next(p for p in prims if p.name.startswith("scale-link"))
    cur = np.arange(120)
    for _ in range(3):
        cur = C.compose(cur, link.perm)
    assert np.array_equal(cur, lat.antipode)


# ------------------------------- the invariants ------------------------------ #

def test_a_deliberately_broken_map_is_caught(carrier):
    """
    The predicates must be able to fail, or they prove nothing.
    A map that collapses two nodes destroys information and scrambles edges.
    """
    lat, edges = carrier
    broken = np.arange(120)
    broken[5] = broken[6]                    # non-injective: an erasure
    assert not C.inv_bijective(broken, lat, edges)

    swapped = np.arange(120)
    swapped[[0, 60]] = swapped[[60, 0]]      # a bijection, but not a symmetry
    assert C.inv_bijective(swapped, lat, edges)
    assert not C.inv_arrangement(swapped, lat, edges)


def test_random_permutation_is_not_an_automorphism(carrier):
    lat, edges = carrier
    rng = np.random.default_rng(3)
    hits = 0
    for _ in range(20):
        perm = rng.permutation(120)
        if C.inv_arrangement(perm, lat, edges):
            hits += 1
    assert hits == 0, "a random permutation should essentially never be a symmetry"


# ------------------------------ closure theorem ------------------------------ #

def test_no_composition_violates_any_invariant(carrier):
    lat, edges = carrier
    failures = C.closure_report(lat, edges, rounds=300, length=14, seed=1)
    assert failures == [], f"closure violated by {failures[:2]}"


def test_closure_holds_for_several_seeds(carrier):
    lat, edges = carrier
    for seed in (0, 2, 5, 11):
        assert C.closure_report(lat, edges, rounds=80, length=10, seed=seed) == []


def test_primitives_generate_the_rotation_group(carrier):
    """
    |2I x 2I| / {+-(1,1)} = 120*120/2 = 7200, the rotation group of the
    600-cell. The machine's reachable operations are exactly that group.
    """
    lat, _edges = carrier
    assert C.generated_group_size(lat) == 7200
    assert 7200 == 120 * 120 // 2


def test_generated_elements_are_all_automorphisms(carrier):
    """Spot-check the closure claim against the actual generated set."""
    lat, edges = carrier
    prims = [p.perm for p in C.primitives(lat)]
    rng = np.random.default_rng(9)
    for _ in range(40):
        perm = np.arange(120)
        for _ in range(int(rng.integers(1, 9))):
            perm = C.compose(perm, prims[int(rng.integers(0, len(prims)))])
        assert C.inv_arrangement(perm, lat, edges)
        assert C.inv_bijective(perm, lat, edges)


# --------------------------- arithmetic closure ------------------------------ #

def test_alu_never_leaves_the_ring():
    assert C.alu_stays_in_ring(trials=500, seed=4)


def test_ring_closure_is_the_literal_analogy():
    """
    'Q(sqrt5) operations cannot emit a non-Q(sqrt5) number' — true, and this is
    the whole of what the analogy establishes.
    """
    import prime_exact as PE
    from fractions import Fraction as Fr
    G = PE.Golden
    x, y = G(Fr(2), Fr(3)), G(Fr(-1), Fr(5))
    for z in (x + y, x - y, x * y, -x, PE.conjugate(x)):
        assert z.a.denominator == 1 and z.b.denominator == 1
    # and the norm/trace land in Q, as the field theory requires
    assert isinstance(PE.norm(x), Fr)
    assert isinstance(PE.trace(x), Fr)


# ------------------- the order-2 transform (the involution) ------------------ #

def test_sigma_exchanges_the_two_goldens():
    """'A 2-order transform, along both goldens.'"""
    phi_half, psi_half = C.PHI / 2, (C.PHI - 1) / 2
    assert C.sigma_scalar(phi_half) == pytest.approx(-psi_half, abs=1e-12)
    assert C.sigma_scalar(psi_half) == pytest.approx(-phi_half, abs=1e-12)
    # the non-golden coordinates are untouched
    for fixed in (0.0, 0.5, -0.5, 1.0, -1.0):
        assert C.sigma_scalar(fixed) == pytest.approx(fixed, abs=1e-12)


def test_sigma_is_order_two(carrier):
    lat, _edges = carrier
    assert C.is_involution(lat)


def test_sigma_fixes_exactly_the_non_golden_vertices(carrier):
    """8 axis + 16 half-integer = 24: those with no golden coordinate to swap."""
    lat, _edges = carrier
    assert len(C.sigma_fixed_points(lat)) == 24


def test_sigma_image_is_the_same_arrangement(carrier):
    """
    The image is a different vertex set but an identical arrangement:
    120 unit points, 720 edges, 12-regular. Adjacency is preserved exactly.
    """
    lat, _edges = carrier
    m = C.mirror_is_isomorphic(lat)
    assert m["distinct_points"] == 120
    assert m["all_unit"]
    assert m["edges"] == 720
    assert m["regular_degree"] == [12]


def test_tick_commutes_with_sigma(carrier):
    lat, _edges = carrier
    assert C.tick_commutes_with_sigma(lat) < 1e-12


def test_alu_commutes_with_sigma():
    assert C.alu_commutes_with_sigma(trials=800, seed=3)


def test_norm_and_trace_are_the_sigma_invariants():
    assert C.sigma_invariants(trials=800, seed=5)


def test_a_non_commuting_operation_would_be_detectable():
    """
    The definition must be able to fail, or the theorem is vacuous.
    Squaring only the b-component does not commute with sigma, and the
    discrepancy is exactly what would expose chirality from inside.
    """
    import prime_exact as PE
    from fractions import Fraction as Fr
    G = PE.Golden

    def bad(x):
        return G(x.a, x.b * x.b)          # not a ring homomorphism

    x = G(Fr(1), Fr(3))
    assert bad(PE.conjugate(x)) != PE.conjugate(bad(x))


def test_commuting_is_closed_under_composition():
    """f.sigma = sigma.f and g.sigma = sigma.g  =>  (g.f) commutes too."""
    import prime_exact as PE
    from fractions import Fraction as Fr
    G = PE.Golden
    k = G(Fr(2), Fr(-1))

    def f(x):
        return x + k

    def g(x):
        return x * k

    for a, b in ((1, 2), (-3, 5), (0, 7)):
        x = G(Fr(a), Fr(b))
        composed = g(f(x))
        # sigma applied to the composite equals the composite in the mirror
        mirrored = PE.conjugate(k) * (PE.conjugate(x) + PE.conjugate(k))
        assert PE.conjugate(composed) == mirrored


# ---------------------- chirality: kappa, not sigma -------------------------- #

def test_kappa_is_an_anti_automorphism_not_an_automorphism():
    """
    The distinction the earlier analysis missed. sigma preserves products and is
    therefore undetectable; kappa reverses them and is therefore detectable.
    """
    anti, auto = C.kappa_is_anti_automorphism(trials=600, seed=1)
    assert anti is True
    assert auto is False


def test_trilinear_identity():
    """Re(abc) - Re(cba) = -2 det[Im a, Im b, Im c] — Handedness Lemma 7.2."""
    assert C.trilinear_identity_holds(trials=600, seed=2)


def test_representative_basis_triple():
    """Re(ijk) = -1, Re(kji) = +1, difference -2 = -2 det(I3)."""
    i, j, k = np.eye(4)[1], np.eye(4)[2], np.eye(4)[3]
    assert C.triple_registration(i, j, k) == pytest.approx(-2.0, abs=1e-12)
    assert C.triad_volume(i, j, k) == pytest.approx(1.0, abs=1e-12)


def test_three_is_the_minimum_quorum():
    """One and two witnesses are blind; a spanning three is not."""
    q = C.witness_quorum(trials=600)
    assert q["one_witness_blind"]
    assert q["two_witness_blind"]
    assert abs(q["three_witness_spanning"]) > 1e-9


def test_spanning_is_necessary():
    """A coplanar triad has zero volume and reads zero — it cannot see the hand."""
    q = C.witness_quorum(trials=100)
    assert q["three_witness_coplanar"] == pytest.approx(0.0, abs=1e-12)


def test_sigma_and_kappa_are_different_maps(carrier):
    """
    The correction, pinned: sigma is a field automorphism on Q(sqrt5)
    coordinates; kappa negates the imaginary part. They are not the same map,
    and only kappa carries chirality.
    """
    lat, _edges = carrier
    v = lat.vertices[37]
    assert not np.allclose(C.sigma_vertex(v), C.kappa(v))
    # sigma commutes with multiplication, kappa does not
    a, b = lat.vertices[7], lat.vertices[19]
    from lattice_structure import qmul
    assert np.allclose(C.kappa(qmul(a, b)), qmul(C.kappa(b), C.kappa(a)))
    assert not np.allclose(C.kappa(qmul(a, b)), qmul(C.kappa(a), C.kappa(b)))


# ------------------------------ C, P, T -------------------------------------- #

def test_v4_closes_with_the_fold(carrier):
    """{I, C, P, fold} is a genuine Klein four-group. This part of the
    Keystone chapter stands."""
    lat, _edges = carrier
    r = C.v4_closes(lat)
    assert all(r.values()), r


def test_CP_is_the_raw_fold(carrier):
    """C.P = (x -> -x). This is what forces T = fold in the chapter's table."""
    lat, _edges = carrier
    m = C.cpt_maps(lat)
    assert np.array_equal(m["P"][m["C"]], m["fold"])


def test_the_fold_does_not_reverse_the_arrow(carrier):
    """
    The chapter's section 2 correction is mathematically right: fold.tick.fold
    equals tick, not tick^-1. So the fold is not time reversal — and therefore
    the table's CP = T cannot hold with T meaning time reversal.
    """
    lat, _edges = carrier
    assert C.fold_reverses_arrow(lat) is False


def test_backward_screw_is_not_an_involution(carrier):
    """tick has order 30, so tick^-1 squared is not the identity."""
    lat, _edges = carrier
    _fwd, inv = C.tick_permutation(lat)
    assert not np.array_equal(inv[inv], np.arange(120))


def test_genuine_time_reversals_exist(carrier):
    """
    Constructive: 60 involutions DO conjugate the tick to its inverse.
    They are built from order-4 elements and are graph automorphisms.
    """
    lat, edges = carrier
    found = C.find_time_reversals(lat)
    assert len(found) == 60
    i, j = found[0]
    assert lat.orders[i] == 4 and lat.orders[j] == 4
    v = lat.vertices
    from lattice_structure import qmul
    T = np.array([lat.index_of(qmul(qmul(v[i], x), v[j])) for x in v])
    assert C.inv_arrangement(T, lat, edges)
    assert not np.array_equal(T, lat.antipode)      # not the fold


# ------------------- coherence across the assembly --------------------------- #

@pytest.mark.parametrize("plates", [2, 6, 12])
def test_linear_assembly_is_unitary(carrier, plates):
    """Coherence cannot leak at a seam: the whole chain is one unitary."""
    lat, _edges = carrier
    assert C.is_unitary(C.linear_assembly(lat, plates))


def test_interference_survives_the_seam(carrier):
    """A superposition injected in plate 0 still interferes after crossing."""
    lat, _edges = carrier
    plates = 12
    W = C.linear_assembly(lat, plates)
    a = np.zeros(2 * plates, dtype=complex); a[0] = 1
    b = np.zeros(2 * plates, dtype=complex); b[1] = 1
    sup = (a + b) / np.sqrt(2)
    crosses = []
    for k in (1, 2, 3, 6, 11):
        Wk = np.linalg.matrix_power(W, k)
        node = 2 * (k % plates)
        coh = abs((Wk @ sup)[node]) ** 2
        cls = (abs((Wk @ a)[node]) ** 2 + abs((Wk @ b)[node]) ** 2) / 2
        crosses.append(coh - cls)
    assert max(abs(c) for c in crosses) > 0.4       # survives, strongly
    assert min(abs(c) for c in crosses) < 1e-9      # and oscillates to nulls


def test_radial_fanout_is_norm_preserving(carrier):
    lat, _edges = carrier
    links = C.radial_links(lat)
    assert len(links) == 12
    assert all(C.is_unitary(L) for L in links)
    M, _c, _k = C.radial_roundtrip(lat, 5)
    sv = np.linalg.svd(M, compute_uv=False)
    assert np.all(sv <= 1 + 1e-9)                   # a contraction, no leak


def test_radial_recombination_gives_twelvefold_gain(carrier):
    """
    The architectural payoff: when the spinor cycle closes (U^5 = I) the twelve
    branches recombine coherently to 12x the power-splitting baseline.
    """
    lat, _edges = carrier
    for ticks in (5, 15):
        _M, coherent, classical = C.radial_roundtrip(lat, ticks)
        assert coherent == pytest.approx(1.0, abs=1e-9)
        assert classical == pytest.approx(1.0 / 12.0, abs=1e-9)
        assert coherent / classical == pytest.approx(12.0, rel=1e-6)


def test_radial_interferes_at_every_tick_tested(carrier):
    """Unlike the linear chain, the radial fan-in has no null in this range."""
    lat, _edges = carrier
    for ticks in (1, 3, 5, 7, 15):
        _M, coherent, classical = C.radial_roundtrip(lat, ticks)
        assert abs(coherent - classical) > 1e-9


def test_phaseless_assembly_shows_no_gain(carrier):
    """Control: a permutation assembly cannot interfere, so no gain at all."""
    lat, _edges = carrier
    fwd, _inv = C.tick_permutation(lat)
    P = np.zeros((120, 120))
    for i, t in enumerate(fwd):
        P[int(t), i] = 1.0
    pole = int(np.argmax(lat.vertices[:, 0]))
    ports = lat.neighbors(pole)
    v = np.zeros(120); v[[ports[0], ports[1]]] = 1 / np.sqrt(2)
    out = np.linalg.matrix_power(P, 5) @ v
    assert float(out[np.argmax(np.abs(out))] ** 2) == pytest.approx(0.5, abs=1e-12)


# ---------------- operational entanglement witness ------------------------- #

def test_radial_fanout_reaches_rank_two_spinor_path_state(carrier):
    """The permitted twelve-link FANOUT produces Schmidt rank two."""
    lat, _edges = carrier
    r = C.radial_entanglement_witness(lat)
    assert r["coefficient_matrix"].shape == (2, 12)
    assert r["schmidt_rank"] == 2
    assert r["entropy_bits"] == pytest.approx(0.7785820662, rel=1e-9)


def test_twelve_link_twirl_gives_exact_rank_one_envelope(carrier):
    """The separable optimization is global, not a sampled optimizer result."""
    lat, _edges = carrier
    b = C.radial_separable_readout_bound(lat)
    shrink = (1 + np.sqrt(5)) / 6
    assert b["is_isotropic"]
    assert b["transfer"] == pytest.approx(shrink * np.eye(3), abs=1e-12)
    assert b["bound"] == pytest.approx((7 + np.sqrt(5)) / 12, abs=1e-12)


def test_existing_fanin_read_witnesses_nonseparability(carrier):
    """Same preparation/evolution/readout rules: reachable 1, rank-one < 1."""
    lat, _edges = carrier
    r = C.radial_entanglement_witness(lat)
    assert r["actual_readout"] == pytest.approx(1.0, abs=1e-12)
    assert r["separable_bound"] == pytest.approx(
        (7 + np.sqrt(5)) / 12, abs=1e-12)
    assert r["witness_gap"] == pytest.approx(
        (5 - np.sqrt(5)) / 12, abs=1e-12)
    assert r["is_witnessed"]
