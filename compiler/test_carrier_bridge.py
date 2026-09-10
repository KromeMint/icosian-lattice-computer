"""Contract and negative-control tests for the ledger/carrier bridge."""
from fractions import Fraction as Fr

import carrier_bridge as B


G = B.Golden


def _ledger(left: str, right: str):
    return B.Ledger(B.PE.make_expr(left), B.PE.make_expr(right), "test")


def test_balanced_candidate_survives_actual_carrier_tick_as_exact_zero():
    ledger = _ledger("x^2", "1 + x")
    result = B.run_candidate(ledger, G(0, 1), ticks=17)
    assert result.imbalance.is_zero()
    assert result.balanced


def test_nonroot_cannot_become_balanced_under_invertible_C():
    ledger = _ledger("x^2", "1 + x")
    for ticks in range(31):
        result = B.run_candidate(ledger, G(2), ticks=ticks)
        assert not result.imbalance.is_zero()
        assert not result.balanced


def test_C30_returns_an_arbitrary_ledger_datum_exactly():
    q = (G(Fr(3, 2), Fr(-2, 3)), G(-7, 4), G(5, -2), G(0, 3))
    assert B.carrier_evolve(q, 30) == q


def test_seam_is_involutive_and_preserves_the_verdict():
    q = (G(3, 5), G(-2, 7), G(Fr(1, 3), Fr(2, 5)), G(0))
    assert B.seam(B.seam(q)) == q
    ledger = _ledger("x^2 + 6", "5*x")
    assert B.run_candidate(ledger, G(2), ticks=7, seams=3).balanced
    assert not B.run_candidate(ledger, G(4), ticks=7, seams=3).balanced


def test_multiple_exact_candidates_cross_the_same_contract_independently():
    ledger = _ledger("x^2 + 6", "5*x")
    results = B.run_candidates(ledger, [G(2), G(3), G(4)], ticks=5, seams=1)
    assert [r.balanced for r in results] == [True, True, False]


def test_wrong_operator_control_does_not_define_the_bridge():
    """The bridge source names C directly; it never imports adjacency/TOPO."""
    assert "C=g5*q*g6" in B.bridge_scope()
    assert "does not solve" in B.bridge_scope()


def test_prime_ledger_lowers_to_golden_ALU_then_actual_C():
    plan = B.compile_ledger("x^2", "1 + x")
    opcodes = [row[0] for row in plan.instructions]
    assert "GMUL" in opcodes and "GSUB" in opcodes
    assert "TICK" not in opcodes  # the old ISA opcode is not holonomic C
    assert B.execute_plan(plan, G(0, 1), ticks=11).balanced
    assert B.execute_plan(plan, G(1, -1), ticks=11).balanced
    assert not B.execute_plan(plan, G(2), ticks=11).balanced


def test_lowering_handles_general_polynomial_and_phi_coefficients():
    integer = B.compile_ledger("x^3 - 2*x", "5")
    assert B.execute_plan(integer, G(-1), ticks=3).balanced is False

    golden = B.compile_ledger("phi*x", "1 + x")
    assert B.execute_plan(golden, G(0, 1), ticks=3).balanced


def test_lowering_refuses_operations_the_current_ISA_cannot_execute():
    import pytest

    with pytest.raises(ValueError, match="unsupported ledger syntax"):
        B.compile_ledger("1 / x", "2")
    with pytest.raises(ValueError, match="negative powers"):
        B.compile_ledger("x^-1", "2")
