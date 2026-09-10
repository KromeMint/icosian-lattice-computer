"""Tests for the end-to-end cluster emulator."""
import pytest

import emulate as E


@pytest.fixture(scope="module")
def emu():
    return E.Emulator(topology="radial depth 2")


@pytest.mark.parametrize("name,left,right,lo,hi,expect", [
    ("x^2 = 1 + x", lambda x: x * x, lambda x: 1 + x, -3, 3, 2),
    ("x^3 = x", lambda x: x ** 3, lambda x: x, -2, 2, 3),
    ("x^4 = 5x^2 - 4", lambda x: x ** 4, lambda x: 5 * x * x - 4, -3, 3, 4),
])
def test_emulated_sweep_finds_every_root(emu, name, left, right, lo, hi, expect):
    roots, _st = emu.sweep(left, right, lo, hi, 4000)
    assert len(roots) == expect, name


def test_golden_roots_are_accurate(emu):
    phi = (1 + 5 ** 0.5) / 2
    roots, _st = emu.sweep(lambda x: x * x, lambda x: 1 + x, -3, 3, 4000)
    for got, want in zip(sorted(roots), sorted([1 - phi, phi])):
        assert got == pytest.approx(want, abs=1e-4)


def test_rounds_track_width_not_sample_count(emu):
    """The machine serialises rounds; width is what topology buys."""
    for topology, width in E.TOPOLOGIES.items():
        e = E.Emulator(topology=topology)
        _roots, st = e.sweep(lambda x: x * x, lambda x: 1 + x, -3, 3, 4000)
        assert st.rounds == -(-4000 // width)          # ceil division


def test_holonomic_timing_is_per_round_not_per_node():
    """
    Regression: charging node-updates serially reported identical times for
    26 rounds and 334 rounds, erasing the only thing topology changes.
    """
    wide = E.Emulator(topology="radial depth 2")
    narrow = E.Emulator(topology="linear tower")
    _r1, s1 = wide.sweep(lambda x: x * x, lambda x: 1 + x, -3, 3, 4000)
    _r2, s2 = narrow.sweep(lambda x: x * x, lambda x: 1 + x, -3, 3, 4000)
    assert s1.node_updates == s2.node_updates          # same total work
    assert s1.rounds < s2.rounds                       # fewer serial steps
    assert s1.simulated_seconds(2e9) < s2.simulated_seconds(2e9) / 5


def test_all_topologies_agree_on_the_answer(emu):
    """Width changes latency, never the result."""
    ref = None
    for topology in E.TOPOLOGIES:
        roots, _st = E.Emulator(topology=topology).sweep(
            lambda x: x ** 3, lambda x: x, -2, 2, 4000)
        if ref is None:
            ref = roots
        else:
            assert len(roots) == len(ref)
            for a, b in zip(sorted(roots), sorted(ref)):
                assert a == pytest.approx(b, abs=1e-6)
