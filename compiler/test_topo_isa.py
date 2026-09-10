"""
Tests for the TOPO topological instruction set.

These pin the properties the language depends on. Where the model is known to be
incomplete (see the KNOWN LIMITATION note in topo_isa) the tests assert what is
actually true rather than what would be convenient.
"""
import itertools

import numpy as np
import pytest

import topo_isa as T


@pytest.fixture
def radial():
    return T.Cluster(topology="radial", mode="coherent")


# --------------------------------- assembler -------------------------------- #

def test_assembler_accepts_the_instruction_set():
    prog = T.assemble("""
        # a comment
        INJECT 119 1 0
        TICK 5
        FANOUT
        FANIN
        READ
        HALT
    """)
    assert [op for op, _ in prog] == ["INJECT", "TICK", "FANOUT", "FANIN",
                                      "READ", "HALT"]


def test_assembler_rejects_unknown_instructions():
    with pytest.raises(SyntaxError):
        T.assemble("FROTZ 1 2")


# ------------------------------- the machine -------------------------------- #

def test_tick_is_holonomic_no_operands(radial):
    """One TICK updates every node of every plate — 13 x 120."""
    radial.op_INJECT(radial.pole, 1.0)
    radial.op_TICK(1)
    assert radial.cost.node_updates == 13 * 120
    assert radial.cost.ticks == 1


def test_tick_conserves_norm(radial):
    radial.op_SPREAD(*radial.ports)
    before = float(np.sum(np.abs(radial.state) ** 2))
    radial.op_TICK(7)
    after = float(np.sum(np.abs(radial.state) ** 2))
    assert after == pytest.approx(before, abs=1e-12)


def test_fanout_fanin_are_exact_adjoints(radial):
    """Back to back, the seam round trip is norm-exact."""
    radial.state[0, radial.boundary, 0] = 1 / np.sqrt(12)
    before = float(np.sum(np.abs(radial.state) ** 2))
    radial.op_FANOUT()
    mid = float(np.sum(np.abs(radial.state) ** 2))
    radial.op_FANIN()
    after = float(np.sum(np.abs(radial.state) ** 2))
    assert mid == pytest.approx(before, abs=1e-12)
    assert after == pytest.approx(before, abs=1e-12)


def test_reversibility_recovers_the_state():
    """N ticks forward then N reversed returns exactly."""
    m = T.Cluster(topology="linear", plates=4, mode="coherent")
    m.op_INJECT(m.pole, 1.0)
    before = m.state.copy()
    m.op_TICK(23)
    assert not np.allclose(m.state, before)
    m.op_REVERSE()
    m.op_TICK(23)
    assert np.allclose(m.state, before, atol=1e-12)


def test_classical_mode_never_gains_norm_from_decoherence():
    """
    Decoherence loses information; it must not manufacture amplitude.
    (An earlier implementation summed magnitudes and inflated the norm.)
    """
    m = T.Cluster(topology="radial", mode="classical")
    m.op_SPREAD(*m.ports)
    before = float(np.sum(np.abs(m.state) ** 2))
    m.op_TICK(9)
    after = float(np.sum(np.abs(m.state) ** 2))
    assert after <= before + 1e-12


def test_coherent_beats_classical_at_reconvergence():
    """
    The architectural claim, as an executable program: twelve branches
    recombining coherently deliver more to the readout than the same branches
    recombining as intensities.
    """
    src = """
        SPREAD 75 76 77 78 79 80 81 82 83 84 85 86
        TICK 5
        FANOUT
        TICK 5
        FANIN
        READ
        HALT
    """
    out = {}
    for mode in ("coherent", "classical"):
        _m, res = T.run(src, T.Cluster(topology="radial", mode=mode))
        out[mode] = res[0][1]
    assert out["coherent"] > out["classical"]
    assert out["coherent"] / out["classical"] > 2.0


def test_interference_needs_reconvergence_not_just_ticking(radial):
    """
    Inside a plate the tick is a permutation, so no two amplitudes share a node
    and nothing can interfere. Coherent and classical must agree until a seam.
    """
    src = "SPREAD 75 76 77\nTICK 5\nREAD\nHALT"
    vals = []
    for mode in ("coherent", "classical"):
        _m, res = T.run(src, T.Cluster(topology="radial", mode=mode))
        vals.append(res[0][1])
    assert vals[0] == pytest.approx(vals[1], rel=1e-9)


# -------------------------------- readout ----------------------------------- #

def test_parity_readout_needs_a_spanning_triad(radial):
    spanning = [t for t in itertools.combinations(radial.ports, 3)
                if T.check_readout(radial, *t)["spanning"]]
    coplanar = [t for t in itertools.combinations(radial.ports, 3)
                if not T.check_readout(radial, *t)["spanning"]]
    assert len(spanning) == 160
    assert len(coplanar) == 60
    assert abs(radial.op_PARITY(*spanning[0])) > 1e-9
    assert radial.op_PARITY(*coplanar[0]) == pytest.approx(0.0, abs=1e-12)


def test_check_readout_flags_a_dead_layout(radial):
    coplanar = next(t for t in itertools.combinations(radial.ports, 3)
                    if not T.check_readout(radial, *t)["spanning"])
    r = T.check_readout(radial, *coplanar)
    assert r["spanning"] is False
    assert r["registration"] == pytest.approx(0.0, abs=1e-12)


def test_readout_surface_is_thirteen_nodes(radial):
    assert len(radial.readout) == T.READOUT_NODES
    assert len(radial.readout) * T.BITS_PER_NODE == 91


# --------------------------------- cost ------------------------------------- #

def test_cost_is_counted_in_carrier_operations():
    src = """
        SPREAD 75 76 77
        TICK 5
        FANOUT
        FANIN
        READ
        HALT
    """
    m, _out = T.run(src, T.Cluster(topology="radial"))
    c = m.cost.as_dict()
    assert c["injections"] == 3
    assert c["ticks"] == 5
    assert c["node_updates"] == 5 * 13 * 120
    assert c["seam_crossings"] == 24            # twelve out, twelve in
    assert c["reads"] == 1
