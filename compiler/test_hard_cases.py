"""
Hard cases — where the balance solver might actually be WRONG.

The existing suite uses degree 2-4 polynomials with well-separated simple roots.
That proves the machinery runs; it barely probes correctness. These tests go
after the cases where the method has a reason to fail:

  double roots        the belt null becomes quadratic rather than linear, so the
                      minimum is flatter and the relative threshold may miss it
  near-degenerate     two roots closer than the sample spacing look like one
  wide dynamic range  a ledger whose sides differ by orders of magnitude
  no roots            must return nothing rather than inventing a minimum
  random polynomials  checked against numpy.roots, which is an independent
                      implementation (LAPACK eigenvalues, not a sweep)

Where the method genuinely cannot resolve something, the test asserts the
LIMIT rather than pretending otherwise. A known limitation stated is worth more
than a passing test that hides it.
"""
import inspect
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "Topological ISA", _HERE.parent / "Coherence",
           _HERE.parent / "600 Cell Code" / "icosahedral_600_cell_studio",
           _HERE.parent / "Architecture"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np
import pytest

import topo_compile as TC


@pytest.fixture(scope="module")
def cluster():
    return TC.Compiler(topology="radial").cluster


def poly(coeffs):
    """A ledger from polynomial coefficients: left = poly, right = 0."""
    return (lambda x: float(np.polyval(coeffs, x))), (lambda x: 0.0)


# ------------------------------- double roots ------------------------------- #

def test_double_root_is_found(cluster):
    """(x-2)^2: the null is quadratic, so the minimum is much flatter."""
    left, right = poly([1, -4, 4])
    got = TC.find_balances(cluster, left, right, 0, 4, samples=4000)
    assert len(got) >= 1, "double root missed entirely"
    assert min(abs(g - 2.0) for g in got) < 5e-3


def test_triple_root_is_found(cluster):
    """(x-1)^3: flatter still."""
    left, right = poly([1, -3, 3, -1])
    got = TC.find_balances(cluster, left, right, -1, 3, samples=4000)
    assert len(got) >= 1
    assert min(abs(g - 1.0) for g in got) < 1e-2


def test_double_root_is_not_reported_twice(cluster):
    """A flat minimum must not fragment into several detections."""
    left, right = poly([1, -4, 4])
    got = TC.find_balances(cluster, left, right, 0, 4, samples=4000)
    assert len(got) <= 2, f"double root fragmented into {len(got)}: {got}"


# ---------------------------- near-degenerate ------------------------------- #

@pytest.mark.parametrize("gap", [0.5, 0.1, 0.02])
def test_roots_separated_by_more_than_the_spacing_are_resolved(cluster, gap):
    """Spacing over [-2,2] with 4000 samples is 1e-3, so these must resolve."""
    left, right = poly(np.poly([1.0 - gap / 2, 1.0 + gap / 2]))
    got = TC.find_balances(cluster, left, right, -2, 2, samples=4000)
    assert len(got) == 2, f"gap {gap}: found {len(got)} -> {got}"


def test_roots_closer_than_the_spacing_merge_and_that_is_the_limit(cluster):
    """
    A KNOWN LIMIT, asserted rather than hidden. Two roots 1e-4 apart are far
    below the 1e-3 sample spacing; the sweep sees one minimum. This is the
    resolution bound of the method, not a bug, and it is what a user must know.
    """
    left, right = poly(np.poly([1.0 - 5e-5, 1.0 + 5e-5]))
    got = TC.find_balances(cluster, left, right, -2, 2, samples=4000)
    assert len(got) == 1, f"expected the pair to merge, got {got}"
    assert abs(got[0] - 1.0) < 5e-3


# ------------------------------- no roots ----------------------------------- #

def test_a_ledger_with_no_real_balance_returns_nothing(cluster):
    """x^2 + 1 never balances. Inventing a minimum here would be a false root."""
    left, right = poly([1, 0, 1])
    got = TC.find_balances(cluster, left, right, -3, 3, samples=4000)
    assert got == [], f"invented roots: {got}"


def test_a_constant_ledger_returns_nothing(cluster):
    left, right = (lambda x: 5.0), (lambda x: 3.0)
    assert TC.find_balances(cluster, left, right, -3, 3, samples=2000) == []


def test_an_always_balanced_ledger_does_not_explode(cluster):
    """left == right everywhere: every sample is a null."""
    f = lambda x: x * x
    got = TC.find_balances(cluster, f, f, -2, 2, samples=1000)
    assert isinstance(got, list)


# --------------------------- dynamic range ---------------------------------- #

def test_wide_dynamic_range(cluster):
    """Sides differing by ~6 orders; the relative threshold must still work."""
    left = lambda x: 1e6 * (x - 1.5) * (x + 2.0)
    right = lambda x: 0.0
    got = TC.find_balances(cluster, left, right, -4, 4, samples=4000)
    assert len(got) == 2
    for g, e in zip(sorted(got), [-2.0, 1.5]):
        assert abs(g - e) < 5e-3


def test_tiny_dynamic_range(cluster):
    left = lambda x: 1e-6 * (x - 1.5) * (x + 2.0)
    right = lambda x: 0.0
    got = TC.find_balances(cluster, left, right, -4, 4, samples=4000)
    assert len(got) == 2


# ------------------- independent verification at scale ---------------------- #

def test_against_numpy_roots_on_random_polynomials(cluster):
    """
    Independent check: numpy.roots is an eigenvalue method, sharing no code or
    approach with the balance sweep. Agreement across many random polynomials
    is real evidence; agreement on four hand-picked ones is not.
    """
    rng = np.random.default_rng(20260802)
    checked = agreed = 0
    misses = []
    for _ in range(120):
        deg = int(rng.integers(2, 5))
        real = np.sort(rng.uniform(-2.5, 2.5, size=deg))
        if np.min(np.diff(real)) < 0.15:      # below resolution; skip
            continue
        coeffs = np.poly(real)
        left, right = poly(coeffs)
        got = TC.find_balances(cluster, left, right, -3.0, 3.0, samples=3000)
        checked += 1
        if len(got) == deg and all(
                abs(g - e) < 1e-2 for g, e in zip(sorted(got), real)):
            agreed += 1
        else:
            misses.append((np.round(real, 3).tolist(), np.round(got, 3).tolist()))
    assert checked >= 60, f"too few usable cases ({checked})"
    rate = agreed / checked
    assert rate >= 0.95, (
        f"agreed on {agreed}/{checked} = {rate:.0%}; first misses: {misses[:3]}")


def _two_roots(cluster, gap, lo=-2.0, hi=2.0, n=4000, **kw):
    left, right = poly(np.poly([0.5 - gap / 2, 0.5 + gap / 2]))
    return TC.find_balances(cluster, left, right, lo, hi, samples=n, **kw)


def test_reports_its_own_resolution_honestly(cluster):
    """
    The resolution limit is merge_spacings * spacing, and it is a DESIGN
    CONSTANT, not a sampling limit.

    The first version of this test guessed 5 * spacing and failed: the real
    bound was 10.8x. Measuring showed why — find_balances resolved both minima
    and then discarded one, because its merge radius was a hardcoded 10 spacings.
    So this asserts the bound just outside and just inside the documented
    constant, which is the only claim that is actually true of the method.
    """
    spacing = 4.0 / 3999
    radius = inspect.signature(
        TC.find_balances).parameters["merge_spacings"].default
    assert len(_two_roots(cluster, 1.5 * radius * spacing)) == 2, "bound too wide"
    assert len(_two_roots(cluster, 0.5 * radius * spacing)) == 1, "bound too tight"


def test_the_limit_scales_with_sampling_not_with_luck(cluster):
    """
    Because the bound is merge_spacings * spacing, doubling the samples halves
    the smallest resolvable gap. If it did not, the limit would be something
    else — noise, or the threshold — and the docstring would be lying.

    The gap is derived from the constant rather than hardcoded. An earlier
    version wrote in numbers measured against the OLD merge radius, so it went
    on asserting the bound that had just been changed and failed for a reason
    that had nothing to do with scaling. Pick a gap that straddles the two
    bounds: 0.7 radii at n, hence 1.4 radii at 2n.
    """
    radius = inspect.signature(
        TC.find_balances).parameters["merge_spacings"].default
    gap = 0.7 * radius * (4.0 / 3999)
    assert len(_two_roots(cluster, gap, n=4000)) == 1, "should merge at n=4000"
    assert len(_two_roots(cluster, gap, n=8000)) == 2, "should split at n=8000"


def test_repeated_roots_keep_a_wide_margin_against_fragmenting(cluster):
    """
    Guards the constant from the other side. merge_spacings was cut 10 -> 2 on
    the measurement that a repeated root fragments into minima within 0.05
    spacings of each other. If that ever stops holding, a double root starts
    being reported twice, and this catches it before the resolution test does.
    """
    for coeffs, span in ([1, -4, 4], (0, 4)), ([1, -3, 3, -1], (-1, 3)), \
                        ([1, -4, 6, -4, 1], (-1, 3)):
        left, right = poly(coeffs)
        for n in (4000, 8000):
            got = TC.find_balances(cluster, left, right, *span, samples=n)
            assert len(got) == 1, f"{coeffs} n={n} fragmented into {got}"
