"""
Tests for the carrier-targeting compiler.

Two halves: the constraint checks (which must REFUSE bad layouts, since those
fail silently in hardware), and the balance encoding (the two-pole ledger).
"""
import itertools

import pytest

import topo_compile as TC
import topo_isa as T

PHI = (1 + 5 ** 0.5) / 2


@pytest.fixture(scope="module")
def compiler():
    return TC.Compiler(topology="radial")


@pytest.fixture(scope="module")
def cluster(compiler):
    return compiler.cluster


def _spanning(compiler):
    return next(t for t in itertools.combinations(compiler.ports, 3)
                if T.check_readout(compiler.cluster, *t)["spanning"])


def _coplanar(compiler):
    return next(t for t in itertools.combinations(compiler.ports, 3)
                if not T.check_readout(compiler.cluster, *t)["spanning"])


# ----------------------------- constraint checks ---------------------------- #

def test_valid_problem_compiles_and_runs(compiler):
    prob = TC.Problem("ok", [0, 1, -1, 2], ticks=15,
                      parity_triad=_spanning(compiler))
    plan = compiler.compile(prob)
    assert "SPREAD" in plan.source and "HALT" in plan.source
    _cl, out = compiler.run(plan)
    assert any(op == "READ" for op, _v in out)


def test_coplanar_parity_triad_is_refused(compiler):
    with pytest.raises(TC.CompileError, match="coplanar"):
        compiler.compile(TC.Problem("bad", [0, 1], ticks=15,
                                    parity_triad=_coplanar(compiler)))


def test_non_port_is_refused(compiler):
    with pytest.raises(TC.CompileError, match="not an injection port"):
        compiler.compile(TC.Problem("bad", [0, 1], ticks=15,
                                    parity_triad=(0, 1, 2)))


def test_over_capacity_is_refused_with_the_required_depth(compiler):
    with pytest.raises(TC.CompileError, match="fractal injection|Fractal"):
        compiler.compile(TC.Problem("big", list(range(500)), ticks=15))


def test_clock_period_schedule_warns(compiler):
    plan = compiler.compile(TC.Problem("p", [0, 1], ticks=TC.TICK_PERIOD))
    assert any("clock period" in w for w in plan.warnings)


def test_every_candidate_is_actually_injected(compiler):
    """
    Regression: plate-1 placements once produced only a note, silently
    dropping every candidate past the first plate.
    """
    prob = TC.Problem("multi", list(range(24)), ticks=15)
    plan = compiler.compile(prob)
    emitted = [l for l in plan.source.splitlines()
               if l.startswith("SPREAD") or l.startswith("INJECT")]
    placed = sum(len(l.split()) - 1 if l.startswith("SPREAD") else 1
                 for l in emitted)
    assert placed == len(prob.candidates)


# ------------------------------ the +-1 grid -------------------------------- #

def test_belt_is_the_balance_locus(cluster):
    """Centre is +1, edge is -1, and the belt is the equator between them."""
    belt = TC.belt_of(cluster)
    assert len(belt) == 30
    v = cluster.lat.vertices
    ov = v @ v[cluster.pole]
    assert abs(float(ov[cluster.pole]) - 1.0) < 1e-9
    assert abs(float(ov[cluster.edge]) + 1.0) < 1e-9
    assert all(abs(float(ov[i])) < 1e-9 for i in belt)


def test_overlaps_are_symmetric_about_zero(cluster):
    v = cluster.lat.vertices
    vals = sorted({round(float(x), 6) for x in v @ v[cluster.pole]})
    assert vals == sorted(-x for x in vals)


# ---------------------------- balance encoding ------------------------------ #

def test_equal_sides_annihilate_at_the_belt(cluster):
    """left == right reads an exact null. That is what balance IS here."""
    assert TC.balance_readout(cluster, 2.618, 2.618) < 1e-20
    assert TC.balance_readout(cluster, 1.0, 1.0) < 1e-20
    assert TC.balance_readout(cluster, 1.0, 0.0) > 1e-9


def test_golden_ledger_balances_exactly(cluster):
    """phi^2 -> 0 <- phi + 1, on the carrier."""
    assert TC.balance_readout(cluster, PHI ** 2, 1 + PHI) < 1e-20


@pytest.mark.parametrize("left,right,lo,hi,expected", [
    (lambda x: x * x, lambda x: 1 + x, -3, 3, [1 - PHI, PHI]),
    (lambda x: x * x + 6, lambda x: 5 * x, -1, 6, [2.0, 3.0]),
    (lambda x: x * x, lambda x: 2.0, -3, 3, [-2 ** 0.5, 2 ** 0.5]),
])
def test_finds_every_balance_in_one_sweep(cluster, left, right, lo, hi, expected):
    got = TC.find_balances(cluster, left, right, lo, hi, samples=4000)
    assert len(got) == len(expected)
    for g, e in zip(sorted(got), sorted(expected)):
        assert g == pytest.approx(e, abs=2e-3)


def test_cubic_returns_all_three_feet(cluster):
    """No iteration, no restart: every balance arrives from one propagation."""
    got = TC.find_balances(cluster, lambda x: x ** 3, lambda x: x, -2, 2,
                           samples=4000)
    assert len(got) == 3
    for g, e in zip(sorted(got), [-1.0, 0.0, 1.0]):
        assert g == pytest.approx(e, abs=2e-3)


def test_locates_roots_outside_the_ring(cluster):
    """
    sqrt(2) is not in Q(phi) — prime_exact correctly refuses to name it. The
    balance sweep still LOCATES it, because locating is continuous and
    recovering is algebraic. The two layers do different jobs.
    """
    got = TC.find_balances(cluster, lambda x: x * x, lambda x: 2.0, 0, 3,
                           samples=4000)
    assert len(got) == 1
    assert got[0] == pytest.approx(2 ** 0.5, abs=2e-3)


# --------------------- crosstalk: why width is 1 per plate ------------------- #

def _axes_and_belts(cluster):
    import numpy as np
    v = cluster.lat.vertices
    anti = cluster.lat.antipode
    axes, seen = [], set()
    for i in range(120):
        if i in seen:
            continue
        j = int(anti[i])
        axes.append((i, j))
        seen.update((i, j))
    belts = [np.array([k for k in range(120)
                       if abs(float(v[k] @ v[p])) < 1e-9]) for p, _e in axes]
    return axes, belts


def _field(cluster, p, e, hops=3):
    import numpy as np
    a = TC._adjacency(cluster)
    m = np.zeros(120)
    m[p], m[e] = 1.0, -1.0
    for _ in range(hops):
        m = a @ m
    return m


def test_balanced_channel_nulls_only_on_its_own_equator(cluster):
    """
    The null is a SYMMETRY: equator nodes are equidistant from both poles, so an
    antisymmetric field cancels there exactly. It does not cancel anywhere else,
    which is the whole crosstalk problem in one sentence.
    """
    import numpy as np
    axes, belts = _axes_and_belts(cluster)
    f = _field(cluster, *axes[0])
    assert float(np.sum(f[belts[0]] ** 2)) < 1e-30      # own equator: null
    assert float(np.sum(f ** 2)) > 1e-3                 # elsewhere: not null


def test_no_pair_of_axes_is_independent(cluster):
    """
    Measured over a sample of axis pairs: crosstalk never approaches the signal.
    Per-plate parallel width is therefore 1, and no choice of axes changes it —
    parallelism has to come from plates.
    """
    import numpy as np
    axes, belts = _axes_and_belts(cluster)
    worst = 1.0
    for j in range(1, 12):
        leak = float(np.sum(_field(cluster, *axes[j])[belts[0]] ** 2))
        worst = min(worst, leak)
    own = float(np.sum(_field(cluster, *axes[0])[belts[0]] ** 2))
    assert own < 1e-30
    assert worst > 1e-4
    assert worst / max(own, 1e-300) > 1e20     # signal buried by ~30 orders


def test_hop_count_does_not_separate_signal_from_crosstalk(cluster):
    """The null is exact at every distance; crosstalk is generic. No knob."""
    import numpy as np
    axes, belts = _axes_and_belts(cluster)
    for hops in (3, 4, 5):
        own = float(np.sum(_field(cluster, *axes[0], hops)[belts[0]] ** 2))
        leak = min(float(np.sum(_field(cluster, *axes[j], hops)[belts[0]] ** 2))
                   for j in range(1, 8))
        assert own < 1e-30 and leak > 1e-4
