"""Tests for observables actually defined on the holonomic carrier datum."""
import native_state_observables as N


G = N.Golden


def test_all_120_carrier_vertices_have_exact_unit_physical_norm():
    states = N.carrier_states()
    assert len(states) == 120
    assert all(N.numerator_norm(q) == G(4) for q in states)
    assert all(N.physical_norm(q) == G(1) for q in states)


def test_seam_changes_native_norm_by_exact_phi_four_and_is_involutive():
    states = N.carrier_states()
    across = tuple(N.seam(q) for q in states)
    assert all(N.physical_norm(q) == G(2, 3) for q in across)
    assert {N.phi_part(N.physical_norm(q)) for q in across} == {3}
    assert tuple(N.seam(q) for q in across) == states


def test_dyadic_normalization_changes_encoding_not_physical_norm():
    state = N.NativeState((G(2, 4), G(-6, 2), G(0), G(8, -2)), 3)
    normalized = N.dyadic_normalize_once(state)
    assert normalized.s == 2
    assert normalized.q != state.q
    assert N.physical_norm(normalized) == N.physical_norm(state)


def test_phi_is_native_to_carrier_coordinates_even_at_unit_norm():
    states = N.carrier_states()
    assert any(any(component.b != 0 for component in q.q) for q in states)
    assert all(N.physical_norm(q) == G(1) for q in states)
