"""
Assert the chip model reproduces the tables in
`PrimeFramework_ComputeArchitecture_FULL` — Parts I, II and III.

If a derivation drifts, these fail rather than the UI quietly showing a
different chip.
"""
import math

import numpy as np
import pytest

import chip_model as CM
from lattice_structure import Lattice
from carrier_geometry import build_600_cell_vertices, build_edges


@pytest.fixture(scope="module")
def lattice():
    v = build_600_cell_vertices()
    return Lattice(v, build_edges(v))


@pytest.fixture(scope="module")
def pole(lattice):
    return int(np.argmax(lattice.vertices[:, 0]))


# ------------------------------ Part I: group ------------------------------ #

def test_group_role_shell_sizes(lattice, pole):
    sizes = [len(m) for _n, m in CM.group_roles(lattice, pole)]
    assert sizes == [1, 12, 20, 12, 30, 12, 20, 12, 1]
    assert sum(sizes) == CM.GROUP_NODES


def test_corpus_role_grouping(lattice, pole):
    """Poles 2, belt 30, compute shells 88 (4x12 icosahedral + 2x20 dodecahedral)."""
    roles = dict((n, len(m)) for n, m in CM.group_roles(lattice, pole))
    poles = roles["Centre (injection)"] + roles["Fold (edge / readout)"]
    belt = roles["Equatorial belt (bus)"]
    icosahedral = (roles["Cell centres (seam)"] + roles["Inner transport"]
                   + roles["Outer transport"] + roles["Mirror anchors"])
    dodecahedral = roles["Inner body"] + roles["Outer body"]
    assert poles == 2
    assert belt == 30
    assert icosahedral == 48 and dodecahedral == 40
    assert icosahedral + dodecahedral == 88
    assert poles + belt + icosahedral + dodecahedral == 120


def test_group_capacity(lattice, pole):
    summary = CM.role_summary(lattice, pole)
    base = CM.GROUP_NODES * CM.BITS_PER_NODE
    assert base == 840
    enriched = sum(r["bits"] for r in summary)
    assert enriched == pytest.approx(957, abs=1.0)      # corpus: ~957 bits


def test_kernel_split():
    assert CM.KERNEL_PER_GROUP + CM.WRITABLE_PER_GROUP == CM.GROUP_NODES


# ------------------------------ Part II: tower ----------------------------- #

def test_tower_node_and_bit_counts():
    t = CM.Tower(scales=12)
    assert t.distinct_nodes == 1308          # 120 + 11*108
    assert t.bits == 9156                    # 1308 * 7
    assert t.seam_bits == 84                 # 12 * 7
    assert t.kernel_dims == 300              # 12 * 25
    assert t.node_updates_per_tick == 1440   # 12 * 120
    assert t.node_ops_per_cycle == 86_400    # 1440 * 60


def test_tower_config_space_exponent():
    t = CM.Tower(scales=12)
    assert t.config_space_log10 == pytest.approx(2756, abs=1.0)   # ~10^2756


def test_single_group_config_space():
    t = CM.Tower(scales=1)
    assert t.distinct_nodes == 120
    assert t.bits == 840
    assert t.config_space_log10 == pytest.approx(253, abs=1.0)    # ~10^253


def test_injection_ports():
    t = CM.Tower(scales=12)
    assert t.injection_ports == 156          # 13 per scale
    assert t.injection_bits == 1092          # 156 * 7


@pytest.mark.parametrize("band_name,expected_group,expected_tower", [
    ("aggressive", 9_840, 107_256),
    ("moderate", 18_000, 196_200),
    ("conservative", 48_000, 523_200),
])
def test_transistor_budget(band_name, expected_group, expected_tower):
    band = CM.BANDS[band_name]
    assert band.tx_per_group == expected_group
    assert CM.Tower(scales=12).transistors(band) == expected_tower


@pytest.mark.parametrize("budget,band_name,towers,nodes", [
    (20e9, "conservative", 38_226, 50_000_000),
    (20e9, "moderate", 101_937, 133_333_333),
    (20e9, "aggressive", 186_470, 243_902_439),
    (50e9, "moderate", 254_842, 333_333_333),
    (80e9, "aggressive", 745_879, 975_609_756),
])
def test_towers_and_nodes_per_die(budget, band_name, towers, nodes):
    die = CM.Die(budget, CM.BANDS[band_name], CM.Tower(12))
    # The corpus rounds tower counts to nearest; we floor, because a partial
    # tower does not exist on silicon. That differs by at most one tower
    # (e.g. 50 B / moderate: 254,841.998 -> we say 254,841, corpus 254,842).
    assert die.towers == pytest.approx(towers, abs=1)
    assert die.nodes == pytest.approx(nodes, rel=1e-5)


@pytest.mark.parametrize("budget,band_name,ops,watts,btu", [
    (20e9, "conservative", 5.00e16, 50, 171),
    (50e9, "moderate", 6.67e17, 67, 227),
    (80e9, "aggressive", 2.93e18, 29, 100),
])
def test_die_throughput_power_thermal(budget, band_name, ops, watts, btu):
    die = CM.Die(budget, CM.BANDS[band_name], CM.Tower(12))
    assert die.node_ops_per_sec == pytest.approx(ops, rel=2e-3)
    assert die.watts == pytest.approx(watts, rel=2e-2)
    assert die.btu_per_hour == pytest.approx(btu, rel=2e-2)


# --------------------------- Part III: inter-chip --------------------------- #

def test_edge_split_gives_540_crossings(lattice, pole):
    lateral = CM.lateral_edge_count(lattice, pole)
    crossing = CM.crossing_edge_count(lattice, pole)
    assert lateral == 180
    assert crossing == 540
    assert lateral + crossing == 720


def test_architecture_a_vs_b():
    assert CM.architecture_a_crossing_bits() == 3780     # 540 * 7
    assert CM.architecture_b_seam_bits() == 84           # 12 * 7
    ratio = CM.architecture_a_crossing_bits() / CM.architecture_b_seam_bits()
    assert ratio == pytest.approx(45.0)


# NOTE on tolerance. The corpus's 2-chip and 12-chip rows match its stated
# efficiencies (0.98, 0.80) exactly. Its 6-chip rows do not: across all three
# bands they imply ~0.904 rather than the stated 0.90, a systematic ~0.5%
# overshoot in that one row. This model follows the STATED efficiency, so the
# tolerance below accommodates the corpus table rather than the reverse.
CLUSTER_TOL = 1e-2


@pytest.mark.parametrize("chips,ops,watts", [
    (2, 9.80e16, 100),
    (6, 2.71e17, 300),
    (12, 4.80e17, 600),
])
def test_conservative_cluster_scaling(chips, ops, watts):
    die = CM.Die(20e9, CM.BANDS["conservative"], CM.Tower(12))
    cluster = CM.Cluster(die, chips)
    assert cluster.node_ops_per_sec == pytest.approx(ops, rel=CLUSTER_TOL)
    assert cluster.watts == pytest.approx(watts, rel=2e-2)


@pytest.mark.parametrize("chips,ops", [(2, 1.31e18), (6, 3.62e18), (12, 6.41e18)])
def test_moderate_cluster_scaling(chips, ops):
    die = CM.Die(50e9, CM.BANDS["moderate"], CM.Tower(12))
    assert CM.Cluster(die, chips).node_ops_per_sec == pytest.approx(ops, rel=CLUSTER_TOL)


def test_six_chip_row_is_the_corpus_outlier():
    """
    Pin the discrepancy so it stays visible rather than being absorbed by a
    loose tolerance: 2 and 12 chips reproduce exactly, 6 does not.
    """
    die = CM.Die(20e9, CM.BANDS["conservative"], CM.Tower(12))
    exact = {2: 9.80e16, 12: 4.80e17}
    for chips, published in exact.items():
        assert CM.Cluster(die, chips).node_ops_per_sec == pytest.approx(published, rel=2e-3)
    six = CM.Cluster(die, 6).node_ops_per_sec
    assert six == pytest.approx(2.70e17, rel=2e-3)      # what 0.90 actually gives
    assert not (six == pytest.approx(2.71e17, rel=1e-3))  # what the table prints


def test_lattice_scales_better_than_gpu_reference():
    """The defensible structural claim: our curve stays flat, theirs bends."""
    die = CM.Die(50e9, CM.BANDS["moderate"], CM.Tower(12))
    for chips in (2, 6, 12):
        c = CM.Cluster(die, chips)
        assert c.efficiency > c.gpu_reference_efficiency
    assert CM.Cluster(die, 12).efficiency == 0.80


# ----------------------------- radial topology ------------------------------ #

def test_boundary_icosahedron_is_twelve_at_depth_four(lattice, pole):
    members = CM.boundary_icosahedron(lattice, pole)
    assert len(members) == 12
    # all sit on the mirror-anchor latitude, one step in from the edge
    overlaps = {round(float(lattice.vertices[m] @ lattice.vertices[pole]), 4)
                for m in members}
    assert len(overlaps) == 1
    assert CM.boundary_depth(lattice, pole) == 4


def test_cell_directions_are_icosahedral(lattice, pole):
    """
    The corpus signature: pairwise cosines {-1, +-1/sqrt5}, centroid zero.
    This is what makes the radial layout genuinely symmetric rather than
    twelve arbitrary directions.
    """
    members, dirs = CM.cell_directions(lattice, pole)
    assert len(members) == 12 and dirs.shape == (12, 3)
    assert np.allclose(np.linalg.norm(dirs, axis=1), 1.0)
    cos = dirs @ dirs.T
    off = sorted({round(float(cos[i, j]), 4)
                  for i in range(12) for j in range(12) if i != j})
    assert off == [-1.0, -0.4472, 0.4472]
    assert np.allclose(dirs.mean(axis=0), 0.0, atol=1e-9)
    inv_sqrt5 = 1.0 / math.sqrt(5.0)
    assert off[2] == pytest.approx(inv_sqrt5, abs=1e-4)


@pytest.mark.parametrize("depth,groups,nodes", [
    (0, 1, 120),
    (1, 13, 1_548),          # 120 + 12*119
    (2, 157, 18_684),        # + 144*119
])
def test_radial_group_and_node_counts(depth, groups, nodes):
    r = CM.RadialCluster(depth=depth)
    assert r.groups == groups
    assert r.distinct_nodes == nodes
    assert r.bits == nodes * CM.BITS_PER_NODE


def test_radial_hub_fanout_equals_linear_seam():
    """
    Twelve children at one shared node each is 12 x 7 = 84 bits — exactly the
    width of the linear tower's single 12-node seam. The radial arrangement
    fans out twelvefold at no extra interface cost.
    """
    r = CM.RadialCluster(depth=1)
    assert r.seam_bits_per_child == 7
    assert r.hub_seam_bits == 84
    assert r.hub_seam_bits == CM.Tower(12).seam_bits


@pytest.mark.parametrize("depth,latency,chain", [
    (0, 5, 5),
    (1, 9, 65),
    (2, 13, 785),
])
def test_radial_latency_beats_a_chain(depth, latency, chain):
    r = CM.RadialCluster(depth=depth)
    assert r.latency_full_coverage == latency
    assert r.linear_equivalent_latency() == chain
    assert chain >= latency


def test_radial_speedup_grows_with_depth():
    ratios = []
    for d in (1, 2):
        r = CM.RadialCluster(depth=d)
        ratios.append(r.linear_equivalent_latency() / r.latency_full_coverage)
    assert ratios[0] == pytest.approx(65 / 9, rel=1e-3)      # ~7.2x
    assert ratios[1] == pytest.approx(785 / 13, rel=1e-3)    # ~60.4x
    assert ratios[1] > ratios[0]


def test_radial_shares_exactly_one_node_per_child():
    r = CM.RadialCluster(depth=1)
    assert r.shared_nodes == 12
    # 13 independent groups would be 13*120; sharing removes one node each
    assert r.distinct_nodes == 13 * CM.GROUP_NODES - r.shared_nodes


def test_radial_works_with_die_model():
    """RadialCluster must be usable wherever Tower is (Die takes either)."""
    band = CM.BANDS["moderate"]
    die = CM.Die(50e9, band, CM.RadialCluster(depth=1))
    assert die.towers > 0
    assert die.nodes == die.towers * 1548
    assert die.watts > 0


# ------------------------------- scale sweep -------------------------------- #

@pytest.mark.parametrize("scales,nodes", [
    (1, 120), (2, 228), (3, 336), (6, 660), (12, 1308),
])
def test_tower_scales_linearly_in_new_nodes(scales, nodes):
    assert CM.Tower(scales).distinct_nodes == nodes


# -------------------------------- economics ---------------------------------- #

def test_area_and_cost_assumptions():
    assert CM.DIE_AREA_MM2 == 800.0
    assert CM.DIE_COST_USD == 100.0
    # 1 sq ft = 92903.04 mm^2
    assert CM.cluster_area_sqft(1) == pytest.approx(800.0 / 92903.04, rel=1e-9)
    assert CM.cluster_cost_usd(12) == 1200.0


@pytest.mark.parametrize("chips,cost,ops,per_dollar,per_sqft", [
    (2, 200, 1.31e18, 6.5e15, 7.6e19),
    (6, 600, 3.62e18, 6.0e15, 7.0e19),
    (12, 1200, 6.41e18, 5.3e15, 6.2e19),
])
def test_matches_corpus_cost_and_density_table(chips, cost, ops, per_dollar,
                                               per_sqft):
    """Part III.3, moderate band on a 50 B die."""
    die = CM.Die(50e9, CM.BANDS["moderate"], CM.Tower(12))
    e = CM.economics(die, chips)
    assert e["silicon_cost_usd"] == cost
    assert e["node_ops_per_sec"] == pytest.approx(ops, rel=1e-2)
    assert e["ops_per_dollar"] == pytest.approx(per_dollar, rel=2e-2)
    assert e["ops_per_sqft"] == pytest.approx(per_sqft, rel=2e-2)


def test_ops_per_dollar_falls_as_chips_are_added():
    """Scaling efficiency below 1 means each added chip buys slightly less."""
    die = CM.Die(50e9, CM.BANDS["moderate"], CM.Tower(12))
    series = [CM.economics(die, n)["ops_per_dollar"] for n in (2, 6, 12)]
    assert series == sorted(series, reverse=True)


def test_aggressive_band_is_denser_and_cooler_per_sqft():
    tower = CM.Tower(12)
    cons = CM.economics(CM.Die(80e9, CM.BANDS["conservative"], tower), 6)
    aggr = CM.economics(CM.Die(80e9, CM.BANDS["aggressive"], tower), 6)
    assert aggr["ops_per_sqft"] > cons["ops_per_sqft"]
    assert aggr["watts_per_sqft"] < cons["watts_per_sqft"]
    assert aggr["ops_per_watt"] > cons["ops_per_watt"]


def test_a_unit_larger_than_a_die_does_not_zero_the_economics():
    """
    Regression: a depth-6 radial cluster needs 58 B transistors against a 50 B
    budget, so `towers` floors to zero and every economics figure silently
    became 0 — the Studio showed an empty table rather than a multi-die one.
    """
    band = CM.BANDS["moderate"]
    r6 = CM.RadialCluster(depth=6)
    die = CM.Die(50e9, band, r6)
    assert die.towers == 0                 # does not fit one die
    assert die.dies_per_unit == 2          # spans two
    assert die.nodes > 0                   # but still has nodes
    e = CM.economics(die, 12)
    for key in ("node_ops_per_sec", "watts", "ops_per_dollar", "ops_per_sqft"):
        assert e[key] > 0, f"{key} zeroed for a multi-die unit"


def test_single_die_unit_is_unaffected():
    band = CM.BANDS["moderate"]
    die = CM.Die(50e9, band, CM.RadialCluster(depth=5))
    assert die.dies_per_unit == 1
    assert die.towers == 10
    assert die.nodes == 10 * CM.RadialCluster(depth=5).distinct_nodes
