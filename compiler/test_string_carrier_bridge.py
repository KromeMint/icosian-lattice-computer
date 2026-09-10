"""Tests that the carrier permutation really supplies String Math's E."""
from fractions import Fraction as Fr

import pytest

import string_carrier_bridge as S


G = S.Golden
R = S.Relationship


def vals(row):
    return [(x.a, x.b) for x in row]


def test_carrier_E_minus_I_builds_the_cubic_difference_lineage():
    cubes = [n ** 3 for n in range(7)]
    levels = S.lineage([cubes], R.DIFFERENCE, levels=4)
    assert vals(S.decode(levels[1])) == [(1, 0), (7, 0), (19, 0),
                                         (37, 0), (61, 0), (91, 0)]
    root = S.read_row(levels[3], R.DIFFERENCE)
    assert root.constant and not root.identity_row
    assert vals(root.values) == [(6, 0)] * 4
    assert S.read_row(levels[4], R.DIFFERENCE).identity_row


def test_validity_field_shortens_instead_of_wrapping_the_30_cycle():
    levels = S.lineage([[4, 1, 7]], R.DIFFERENCE, levels=2)
    assert vals(S.decode(levels[1])) == [(-3, 0), (6, 0)]
    assert vals(S.decode(levels[2])) == [(9, 0)]
    assert not S.read_row(levels[2], R.DIFFERENCE).constant


def test_full_30_cell_loop_drops_the_boundary_instead_of_wrapping():
    parent = [G(n) for n in range(30)]
    child = S.lineage([parent], R.DIFFERENCE, levels=1)[1]
    assert child.lengths[0] == 29
    assert S.decode(child) == tuple(G(1) for _ in range(29))
    # The physical edge from the final carrier cell back to the first exists,
    # but the finite-string mask must reject its synthetic 0-29 comparison.
    assert sum(child.valid) == 29


def test_phi_normalized_language_closes_all_29_valid_relations_exactly():
    phi = G(0, 1)
    row = [G(1)]
    for _ in range(29):
        row.append(row[-1] * phi)
    child = S.lineage([row], R.TUNED, tuning=phi, levels=1)[1]
    assert child.lengths[0] == 29
    assert all(term == G(0) for term in S.decode(child))
    assert S.read_row(child, R.TUNED, tuning=phi).equality_row


def test_wrong_golden_tuning_refuses_the_phi_relation():
    phi = G(0, 1)
    row = [G(1)]
    for _ in range(5):
        row.append(row[-1] * phi)
    child = S.lineage([row], R.TUNED, tuning=G(1), levels=1)[1]
    assert not S.read_row(child, R.TUNED, tuning=G(1)).equality_row


def test_mixed_lane_lengths_exhaust_without_cross_lane_or_wrap_artifacts():
    rows = [[1], [1, 3], [1, 4, 9], list(range(30))]
    child = S.lineage(rows, R.DIFFERENCE, levels=1)[1]
    assert child.lengths == (0, 1, 2, 29)
    assert S.decode(child, 0) == ()
    assert S.decode(child, 1) == (G(2),)
    assert S.decode(child, 2) == (G(3), G(5))
    assert S.decode(child, 3) == tuple(G(1) for _ in range(29))
    assert sum(child.valid) == 32


def test_ratio_reads_a_geometric_root_then_multiplicative_identity():
    levels = S.lineage([[3, 6, 12, 24, 48]], R.RATIO, levels=2)
    ratio_root = S.read_row(levels[1], R.RATIO)
    assert ratio_root.constant
    assert vals(ratio_root.values) == [(2, 0)] * 4
    assert S.read_row(levels[2], R.RATIO).identity_row


def test_ratio_lineage_keeps_its_structural_partiality():
    with pytest.raises(ZeroDivisionError, match="partial"):
        S.lineage([[0, 1, 2]], R.RATIO, levels=1)


def test_tuned_lineage_reports_geometric_row_and_then_terminates():
    # W_n = n*2^n.  h_2 passes through 2^n and differences n.
    row = [n * 2 ** n for n in range(7)]
    levels = S.lineage([row], R.TUNED, tuning=2, levels=2)
    assert vals(S.decode(levels[1])) == [(2 ** (n + 1), 0) for n in range(6)]
    signature = S.read_row(levels[1], R.TUNED, tuning=2)
    assert signature.common_ratio == G(2)
    terminal = S.read_row(levels[2], R.TUNED, tuning=2)
    assert terminal.equality_row
    assert terminal.equality_statement == "E(W) = (2)*W on valid pairs"


def test_sum_and_product_use_the_identity_of_their_own_arithmetic():
    summed = S.lineage([[3, -3, 3, -3, 3]], R.SUM, levels=1)
    assert S.read_row(summed[1], R.SUM).identity_row

    reciprocating = [G(2), G(Fr(1, 2)), G(2), G(Fr(1, 2))]
    product = S.lineage([reciprocating], R.PRODUCT, levels=1)
    assert S.read_row(product[1], R.PRODUCT).identity_row


def test_four_carrier_loops_derive_four_strings_without_crosstalk():
    rows = [[n ** k for n in range(6)] for k in (1, 2, 3, 4)]
    levels = S.lineage(rows, R.DIFFERENCE, levels=1)
    expected = [
        [1, 1, 1, 1, 1],
        [1, 3, 5, 7, 9],
        [1, 7, 19, 37, 61],
        [1, 15, 65, 175, 369],
    ]
    for lane, want in enumerate(expected):
        assert vals(S.decode(levels[1], lane)) == [(x, 0) for x in want]


@pytest.mark.parametrize("relationship,parent", [
    (R.DIFFERENCE, [1, 4, 9, 16]),
    (R.SUM, [1, 4, 9, 16]),
    (R.RATIO, [1, 2, 8, 64]),
    (R.PRODUCT, [2, 3, 5, 7]),
])
def test_all_four_relationships_reconstruct_from_one_anchor(relationship, parent):
    level = S.lineage([parent], relationship, levels=1)[1]
    rebuilt = S.reconstruct_parent(S.decode(level), parent[0], relationship)
    assert vals(rebuilt) == [(Fr(x), Fr(0)) for x in parent]


def test_nonterminating_claim_is_not_faked_by_singleton_exhaustion():
    levels = S.lineage([[0, 1, 8, 27, 64, 125]], R.SUM)
    assert not any(S.read_row(level, R.SUM).identity_row for level in levels)


@pytest.mark.parametrize("relationship,statement", [
    (R.DIFFERENCE, "E(W) = W on valid pairs"),
    (R.SUM, "E(W) = -W on valid pairs"),
    (R.RATIO, "E(W) = W on valid pairs"),
    (R.PRODUCT, "E(W) = inverse(W) on valid pairs"),
])
def test_terminators_are_relationship_specific_equality_certificates(
        relationship, statement):
    assert S.equality_statement(relationship) == statement


def test_oracle_loops_really_enumerate_the_generated_tick_direction():
    assert all(S.TICK[loop[k]] == loop[(k + 1) % 30]
               for loop in S.LOOPS for k in range(30))


def test_reference_comparison_over_all_loops_and_relationships():
    parents = [
        [G(1), G(2), G(4), G(7), G(11)],
        [G(2), G(3), G(5), G(8), G(13)],
        [G(1, 1), G(2, -1), G(3, 2), G(5, -2), G(8, 3)],
        [G(3), G(4), G(6), G(9), G(14)],
    ]
    for lane, parent in enumerate(parents):
        for relationship in R:
            tuning = G(2) if relationship is R.TUNED else None
            field = S.lineage([[]] * lane + [parent], relationship,
                              tuning=tuning, levels=1)[1]
            expected = []
            for a, b in zip(parent, parent[1:]):
                if relationship is R.DIFFERENCE:
                    expected.append(b - a)
                elif relationship is R.SUM:
                    expected.append(a + b)
                elif relationship is R.RATIO:
                    expected.append(b * a.recip())
                elif relationship is R.PRODUCT:
                    expected.append(a * b)
                else:
                    expected.append(b - tuning * a)
            assert S.decode(field, lane) == tuple(expected)
