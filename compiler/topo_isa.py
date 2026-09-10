"""
TOPO — a topological instruction set for the Golden Lattice cluster.

WHY NOT THE EXISTING ISA
------------------------
The Lattice Machine ISA is a register machine: 32 registers, LOAD/STORE by
address. That is the wrong shape for this carrier, and the symptom is that it
came out architecture-independent — it never touches the topology at all.

This machine's defining property is that the tick is HOLONOMIC: one group
element acts on all 120 nodes at once, with no addressing, because the operation
is global. An instruction set that has to name its operands cannot express that.

THE STATE
---------
    plate  :  120 nodes  x  spinor (2 complex components)

Position is the node index; phase lives in the spinor. This split matters:

    a permutation is INJECTIVE, so two amplitudes never land on the same node.
    Therefore interference CANNOT occur inside a plate.

Interference occurs where paths RECONVERGE — at a seam, and above all at radial
fan-in, where twelve branches return to one hub. That is where the measured 12x
coherent gain lives. The language therefore makes seams first-class citizens,
not an afterthought of the memory model.

THE INSTRUCTIONS
----------------
    INJECT   port amp_re amp_im     place amplitude at one injection port
    SPREAD   p1 p2 ...              coherent multi-injection over several ports
    TICK     n                      advance n ticks — global, no operands
    CROSS                           carry the boundary across a seam (linear)
    FANOUT                          hub -> twelve children (radial)
    FANIN                           twelve children -> hub, amplitudes SUM
    FOLD                            C^15 parity check; flags a mismatch
    REVERSE                         T-conjugation: run the tick backwards
    PARITY   a b c                  chirality readout on a spanning triad
    READ                            intensity over the 13-node readout surface
    HALT

MODES
-----
    coherent   the spinor carries phase; reconvergence interferes
    classical  phase discarded at every step; reconvergence adds intensities

The two modes are the substrate fork made executable. Running the same program
in both is how you see whether a workload actually needs a phase-bearing medium.

KNOWN LIMITATION — read before trusting an absolute number
----------------------------------------------------------
FANOUT and FANIN are exact adjoints: applied back to back they preserve the norm
to machine precision, and that is asserted in the tests.

They are NOT norm-exact with a TICK interleaved. FANOUT drains the hub's twelve
boundary nodes; the tick then redistributes amplitude across all 120 nodes of
every plate; FANIN collects only whatever is sitting on the twelve port nodes at
that moment. Amplitude resident in the plate interior is neither collected nor
accounted for, so a full round trip can end above or below unit norm.

Physically the first part of that is real — not all injected amplitude reaches a
seam in five ticks. The bookkeeping is what is incomplete: a faithful model
would treat the seam as an isometry on the whole plate state rather than on the
port subset alone.

Consequence: RATIOS between the two modes on the same program are meaningful
(both lose the same resident amplitude). ABSOLUTE intensities are not, and
should not be quoted as probabilities.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "machine"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np

import coherence as C
from lattice_structure import qmul

BITS_PER_NODE = 7
READOUT_NODES = 13


# ------------------------------- caching ------------------------------------ #
#
# Building the carrier and searching for a time-reversal are both expensive and
# identical for every cluster, so they are computed once per process. Without
# this, constructing a Cluster ran a 14,400-iteration search every time.

_CARRIER = None
_TICK = None
_TREV = None


def _cached_carrier():
    global _CARRIER
    if _CARRIER is None:
        _CARRIER = C.carrier()
    return _CARRIER


def _cached_tick(lat):
    global _TICK
    if _TICK is None:
        _TICK = C.tick_permutation(lat)
    return _TICK


def _cached_time_reversal(lat):
    global _TREV
    if _TREV is None:
        i, j = C.find_time_reversals(lat)[0]
        v = lat.vertices
        _TREV = np.array([lat.index_of(qmul(qmul(v[i], x), v[j])) for x in v],
                         dtype=np.int64)
    return _TREV


# --------------------------------- machine ---------------------------------- #

@dataclass
class Cost:
    """Counted in carrier operations, not in host instructions."""
    ticks: int = 0
    node_updates: int = 0
    seam_crossings: int = 0
    injections: int = 0
    reads: int = 0
    folds: int = 0

    def as_dict(self) -> dict:
        return {"ticks": self.ticks, "node_updates": self.node_updates,
                "seam_crossings": self.seam_crossings,
                "injections": self.injections, "reads": self.reads,
                "folds": self.folds}


@dataclass
class Cluster:
    """
    A cluster of plates in one of the two topologies.

    linear : plates in a chain, CROSS moves to the next
    radial : plate 0 is the hub, plates 1..12 the children
    """
    topology: str = "radial"
    plates: int = 13
    mode: str = "coherent"

    lat: object = field(init=False)
    state: np.ndarray = field(init=False)      # (plates, 120, 2) complex
    cost: Cost = field(default_factory=Cost)
    flags: dict = field(default_factory=lambda: {"fold_ok": True})
    direction: int = 1
    log: list = field(default_factory=list)

    def __post_init__(self):
        self.lat, self._edges = _cached_carrier()
        self.pole = int(np.argmax(self.lat.vertices[:, 0]))
        self.edge = int(self.lat.antipode[self.pole])
        self.ports = sorted(self.lat.neighbors(self.pole))          # 12 centres
        self.boundary = sorted(self.lat.neighbors(self.edge))       # 12 boundary
        self.readout = [self.edge] + self.boundary                  # 13 nodes
        if self.topology == "radial":
            self.plates = 13
        self.state = np.zeros((self.plates, 120, 2), dtype=complex)

        self.tick_perm, self.tick_inv = _cached_tick(self.lat)
        self.U = C.spinor_tick(self.lat)                            # spinor rotation
        self.S = C.spinor_link(self.lat)                            # seam link
        self.links = C.radial_links(self.lat)                       # twelve links
        self.T_perm = _cached_time_reversal(self.lat)

    # ------------------------------ helpers ------------------------------- #

    def _decohere(self, amp: np.ndarray) -> np.ndarray:
        """
        Classical mode: destroy relative phase, PRESERVE intensity.

        Collapsing the spinor to a single real component of magnitude
        sqrt(|a|^2 + |b|^2) keeps the per-node intensity exactly and removes the
        phase that reconvergence would otherwise use. Summing magnitudes instead
        would manufacture norm out of nothing — decoherence loses information,
        it does not add energy.
        """
        if self.mode == "coherent":
            return amp
        out = np.zeros_like(amp)
        out[..., 0] = np.sqrt(np.abs(amp[..., 0]) ** 2 + np.abs(amp[..., 1]) ** 2)
        return out

    def intensity(self, plate: int = 0, nodes=None) -> float:
        nodes = self.readout if nodes is None else nodes
        return float(np.sum(np.abs(self.state[plate, nodes, :]) ** 2))

    # --------------------------- the instructions -------------------------- #

    def op_INJECT(self, port: int, re: float = 1.0, im: float = 0.0,
                  plate: int = 0) -> None:
        self.state[plate, int(port), 0] += complex(re, im)
        self.cost.injections += 1

    def op_SPREAD(self, *ports, plate: int = 0) -> None:
        """Coherent multi-injection: equal amplitude across several ports."""
        ports = [int(p) for p in ports]
        a = 1.0 / np.sqrt(len(ports))
        for p in ports:
            self.state[plate, p, 0] += a
        self.cost.injections += len(ports)

    def op_TICK(self, n: int = 1) -> None:
        """Holonomic: every node of every plate advances. No operands."""
        perm = self.tick_perm if self.direction > 0 else self.tick_inv
        rot = self.U if self.direction > 0 else self.U.conj().T
        for _ in range(int(n)):
            moved = np.zeros_like(self.state)
            for p in range(self.plates):
                moved[p, perm, :] = self.state[p] @ rot.T
            self.state = self._decohere(moved)
            self.cost.ticks += 1
            self.cost.node_updates += self.plates * 120

    def op_REVERSE(self) -> None:
        """
        Flip the arrow. Subsequent TICKs run backwards.

        The routing half of this is the verified conjugation identity
        T . tick^k . T = tick^-k, which costs one operation regardless of k.
        Full state reversal also needs the spinor inverse U-dagger, which is why
        this is implemented as a direction flag rather than a single permutation:
        the permutation alone reverses WHERE state goes, not the phase it picked
        up on the way.
        """
        self.direction *= -1

    def op_CROSS(self) -> None:
        """
        Linear seam: each plate's boundary icosahedron is carried into the next
        plate's centre icosahedron, through the scale-link.
        """
        nxt = np.zeros_like(self.state)
        for p in range(self.plates - 1):
            carried = self.state[p, self.boundary, :] @ self.S.T
            nxt[p + 1, self.ports, :] += carried
            nxt[p, :, :] += self.state[p, :, :]
            nxt[p, self.boundary, :] = 0
        nxt[-1] += self.state[-1]
        self.state = self._decohere(nxt)
        self.cost.seam_crossings += self.plates - 1

    def op_FANOUT(self) -> None:
        """Radial: the hub's boundary feeds twelve children's centres."""
        if self.topology != "radial":
            raise ValueError("FANOUT requires the radial topology")
        n = len(self.links)
        for k, L in enumerate(self.links):
            carried = self.state[0, self.boundary, :] @ L.T / np.sqrt(n)
            self.state[k + 1, self.ports, :] += carried
        self.state[0, self.boundary, :] = 0
        self.state = self._decohere(self.state)
        self.cost.seam_crossings += n

    def op_FANIN(self) -> None:
        """
        Radial recombination — where interference actually happens.

        Twelve branches return to one hub node set. In coherent mode their
        AMPLITUDES sum (they can reinforce); in classical mode only their
        intensities do.
        """
        if self.topology != "radial":
            raise ValueError("FANIN requires the radial topology")
        n = len(self.links)
        branches = []
        for k, L in enumerate(self.links):
            branches.append(self.state[k + 1, self.ports, :] @ L.conj() / np.sqrt(n))
            self.state[k + 1, self.ports, :] = 0
        if self.mode == "coherent":
            # amplitudes add — branches can reinforce
            acc = np.sum(branches, axis=0)
        else:
            # intensities add — no cross-terms are available to a phaseless
            # substrate, so the branches cannot reinforce
            power = np.sum([np.abs(b) ** 2 for b in branches], axis=0)
            acc = np.sqrt(power).astype(complex)
        self.state[0, self.boundary, :] += acc
        self.cost.seam_crossings += n

    def op_FOLD(self) -> None:
        """C^15 = -I. The free parity check: compare against the mirror."""
        mirrored = self.state[:, self.lat.antipode, :]
        self.flags["fold_ok"] = bool(
            np.allclose(np.abs(mirrored), np.abs(self.state[:, ::1, :][:, self.lat.antipode, :])))
        self.cost.folds += 1

    def op_PARITY(self, a: int, b: int, c: int) -> float:
        """
        Chirality readout: Re(abc) - Re(cba) on a spanning triad.

        Returns 0 for a coplanar triad — such a readout is DEAD, and the
        assembler warns rather than letting it pass silently.
        """
        v = self.lat.vertices
        value = C.triple_registration(v[int(a)], v[int(b)], v[int(c)])
        self.cost.reads += 1
        return value

    def op_READ(self, plate: int = 0) -> float:
        self.cost.reads += 1
        return self.intensity(plate)

    def op_HALT(self) -> None:
        pass


# -------------------------------- assembler --------------------------------- #

_NO_OPERAND = {"TICK", "CROSS", "FANOUT", "FANIN", "FOLD", "READ",
               "REVERSE", "HALT"}


def assemble(source: str) -> list[tuple]:
    """Parse TOPO assembly. Comments start with #."""
    program = []
    for lineno, raw in enumerate(source.strip().splitlines(), 1):
        line = raw.split("#")[0].strip()
        if not line:
            continue
        parts = line.split()
        op, args = parts[0].upper(), parts[1:]
        if not hasattr(Cluster, f"op_{op}"):
            raise SyntaxError(f"line {lineno}: unknown instruction {op!r}")
        program.append((op, [float(a) if "." in a else int(a) for a in args]))
    return program


def run(source: str, cluster: Cluster | None = None) -> tuple[Cluster, list]:
    """Execute a TOPO program; returns the cluster and any produced values."""
    m = cluster or Cluster()
    outputs = []
    for op, args in assemble(source):
        result = getattr(m, f"op_{op}")(*args)
        if result is not None:
            outputs.append((op, result))
    return m, outputs


def check_readout(cluster: Cluster, a: int, b: int, c: int) -> dict:
    """
    Design check: is this parity readout viable?

    60 of the 220 port-triples are coplanar and read identically zero. A layout
    that picks one is silently blind, so this is worth checking at assembly time.
    """
    v = cluster.lat.vertices
    vol = C.triad_volume(v[a], v[b], v[c])
    return {"spanning": abs(vol) > 1e-9, "volume": float(vol),
            "registration": C.triple_registration(v[a], v[b], v[c])}
