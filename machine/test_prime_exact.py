"""
Tests for exact root recovery in Z[phi].

The property under test is not "close enough" — it is that every root reported
as exact satisfies its ledger under exact substitution in the ring, and that
ledgers with no representable root say so instead of returning an approximant.
"""
from fractions import Fraction as Fr

import pytest

import prime_exact as PE

G = PE.Golden


# --------------------------- the Galois structure --------------------------- #

def test_conjugate_is_an_involution():
    for x in (G(0, 1), G(1, -1), G(3, 5), G(Fr(1, 2), Fr(-7, 3))):
        assert PE.conjugate(PE.conjugate(x)) == x


def test_conjugate_of_phi_is_one_minus_phi():
    phi = G(0, 1)
    assert PE.conjugate(phi) == G(1, -1)
    assert PE.conjugate(phi).val() == pytest.approx(1 - PE.PHI, abs=1e-12)


def test_trace_and_norm_are_rational_and_correct():
    x = G(3, 5)                       # 3 + 5phi
    assert PE.trace(x) == 2 * 3 + 5           # 2a + b
    assert PE.norm(x) == 3 * 3 + 3 * 5 - 5 * 5  # a^2 + ab - b^2
    # norm really is x * conj(x)
    prod = x * PE.conjugate(x)
    assert prod.b == 0
    assert prod.a == PE.norm(x)


def test_phi_satisfies_its_own_identity_exactly():
    phi = G(0, 1)
    assert (phi * phi) == (G(1, 0) + phi)     # phi^2 == 1 + phi, exactly


# ------------------------------ exact solving ------------------------------- #

def _ledger(left: str, right: str):
    return PE.Ledger(PE.make_expr(left), PE.make_expr(right), "t")


def test_rational_root_is_exact():
    res = PE.solve(_ledger("3*x", "12"), [Fr(0)], PE.make_expr("3"))
    assert len(res) == 1
    assert res[0].exact
    assert res[0].value == G(4, 0)


def test_golden_ledger_returns_phi_exactly():
    """
    The case that motivated all of this: relax() alone returns a 14-digit
    rational, is_zero() False. Recovery must return the ring element.
    """
    led = _ledger("x^2", "1 + x")
    res = PE.solve(led, [Fr(1), Fr(-1)], PE.make_expr("2*x - 1"))
    assert all(r.exact for r in res)
    values = {(r.value.a, r.value.b) for r in res}
    assert (Fr(0), Fr(1)) in values          # phi
    assert (Fr(1), Fr(-1)) in values         # 1 - phi
    for r in res:
        assert led.imbalance(r.value).is_zero()      # exact, no tolerance


def test_recovered_roots_are_a_conjugate_pair():
    """The ledger's two feet are Galois conjugates — the fold pair."""
    led = _ledger("x^2", "1 + x")
    res = PE.solve(led, [Fr(1), Fr(-1)], PE.make_expr("2*x - 1"))
    a, b = res[0].value, res[1].value
    assert PE.conjugate(a) == b
    assert PE.trace(a) == 1        # coefficients say the roots sum to 1
    assert PE.norm(a) == -1        # and multiply to -1


def test_integer_roots_are_exact_not_giant_rationals():
    """x^2 + 6 = 5x has roots 2 and 3; relax() alone returned 200+ digit fractions."""
    led = _ledger("x^2 + 6", "5*x")
    res = PE.solve(led, [Fr(0), Fr(1), Fr(4), Fr(10)], PE.make_expr("2*x - 5"))
    assert all(r.exact for r in res)
    found = {int(r.value.val() + 0.5) for r in res}
    assert found == {2, 3}
    for r in res:
        assert r.value.b == 0
        assert r.value.a.denominator == 1
        assert led.imbalance(r.value).is_zero()


def test_root_outside_the_field_is_reported_honestly():
    """
    sqrt2 generates Q(sqrt2), not Q(sqrt5). The solver must say 'approximate'
    rather than return a rational dressed up as balanced.
    """
    led = _ledger("x^2", "2")
    res = PE.solve(led, [Fr(1), Fr(-1)], PE.make_expr("2*x"))
    assert res, "solver returned nothing"
    assert all(not r.exact for r in res)
    assert all(r.status == "approximate" for r in res)
    assert res[0].approx == pytest.approx(2 ** 0.5, abs=1e-9)


def test_no_exact_result_ever_fails_substitution():
    """The central guarantee, swept over several ledgers."""
    cases = [
        ("3*x", "12", "3", [Fr(0)]),
        ("x^2", "1 + x", "2*x - 1", [Fr(1), Fr(-1)]),
        ("x^2 + 6", "5*x", "2*x - 5", [Fr(0), Fr(10)]),
        ("x^2", "2", "2*x", [Fr(1), Fr(-1)]),
        ("x^2 + x", "1", "2*x + 1", [Fr(0), Fr(-2)]),
    ]
    for left, right, deriv, inj in cases:
        led = _ledger(left, right)
        for r in PE.solve(led, inj, PE.make_expr(deriv)):
            if r.exact:
                assert led.imbalance(r.value).is_zero(), f"{left}={right} -> {r.value!r}"


def test_verify_rejects_a_wrong_candidate():
    led = _ledger("x^2", "1 + x")
    assert PE.verify(led, G(0, 1))       # phi is a root
    assert not PE.verify(led, G(1, 1))   # 1 + phi is not


def test_source_level_entry_point():
    res = PE.solve_source("""
        ledger gold : x^2 = 1 + x
        deriv : 2*x - 1
        inject 1, -1
    """)
    assert len(res) == 2
    assert all(r.exact for r in res)


# --------------------------- candidate generation --------------------------- #

def test_conjugate_pair_recovery_closed_form():
    """b = (r1 - r2)/sqrt5,  a = ((r1 + r2) - b)/2."""
    phi, psi = PE.PHI, 1 - PE.PHI
    got = PE.from_conjugate_pair(phi, psi)
    assert got is not None
    assert (got.a, got.b) == (Fr(0), Fr(1))


def test_single_value_sweep_finds_small_elements():
    cands = PE.from_single_value(PE.PHI)
    assert any((c.a, c.b) == (Fr(0), Fr(1)) for c in cands)
    # smallest height first
    assert abs(cands[0].b) <= abs(cands[-1].b)
