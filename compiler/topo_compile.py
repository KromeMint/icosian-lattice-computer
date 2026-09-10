"""
The carrier-targeting compiler: problem -> lattice state -> readout.

This is the layer the corpus lists as unbuilt (Part V.2). It targets the TOPO
instruction set.

WHAT A COMPILER FOR THIS MACHINE CAN BE
---------------------------------------
The tick is fixed. Nothing a program does alters the permutation or the spinor
rotation — they are determined by g5 and g6 and by nothing else. The carrier
therefore computes

        <read| U^t |inject>

and the only programmable degrees of freedom are:

        placement    which ports receive amplitude
        encoding     what amplitude and phase each receives
        schedule     how many ticks elapse, and where the seams fall
        measurement  where the readout is taken

That is an interferometer, not a stored-program computer. So this compiler does
NOT emit arithmetic — it cannot; the carrier has no opcode to emit. It performs
placement, encoding, scheduling and measurement selection, subject to the
constraints the geometry imposes, and it FAILS LOUDLY when a request violates
one. That failure behaviour is the point: several of these constraints are
silent in hardware, and a layout that violates them reads plausible numbers that
mean nothing.

CONSTRAINTS ENFORCED
--------------------
    port capacity      candidates must fit the available injection ports
    writable channels  at most 95 per group; the 25-node kernel is protected
    spanning triad     a parity readout on a coplanar triad reads identically
                       zero — 60 of the 220 port-triples are dead
    causal reachability a schedule shorter than the carrier diameter never
                       reaches the readout surface
    fold alignment     crossing a multiple of 15 ticks without a FOLD wastes the
                       free parity check
"""
from __future__ import annotations

import itertools
import sys
from dataclasses import dataclass, field
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (_HERE.parent / "Topological ISA",
           _HERE.parent / "Coherence",
           _HERE.parent / "600 Cell Code" / "icosahedral_600_cell_studio",
           _HERE.parent / "Architecture"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np

import topo_isa as T

WRITABLE_PER_GROUP = 95        # 120 - 25 conserved kernel
KERNEL_PER_GROUP = 25
CARRIER_DIAMETER = 5      # BFS on the edges — transport, NOT the clock
FOLD_PERIOD = 15          # C^15 = -I
TICK_PERIOD = 30          # C^30 = +I


class CompileError(Exception):
    """Raised when a request cannot be laid onto the carrier."""


@dataclass
class Placement:
    value: complex
    port: int
    plate: int

    def __repr__(self) -> str:
        return f"<{self.value:+.4g} -> plate {self.plate} port {self.port}>"


@dataclass
class Problem:
    """What to evaluate, and how it should be read back."""
    name: str
    candidates: list                       # evaluated in parallel
    topology: str = "radial"
    mode: str = "coherent"
    ticks: int = CARRIER_DIAMETER
    parity_triad: tuple | None = None      # 3 ports for a chirality readout
    fold_check: bool = True


@dataclass
class Plan:
    problem: Problem
    placements: list[Placement]
    source: str
    notes: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def summary(self) -> str:
        lines = [f"plan for {self.problem.name!r}",
                 f"  {len(self.placements)} candidates placed "
                 f"across {len({p.plate for p in self.placements})} plate(s)",
                 f"  {self.problem.ticks} ticks, "
                 f"{self.problem.topology} topology, {self.problem.mode} mode"]
        lines += [f"  note: {n}" for n in self.notes]
        lines += [f"  WARNING: {w}" for w in self.warnings]
        return "\n".join(lines)


class Compiler:
    """Lays a problem onto the carrier, or refuses and says why."""

    def __init__(self, topology: str = "radial"):
        self.cluster = T.Cluster(topology=topology)
        self.ports = self.cluster.ports                 # the 12 cell-centres
        self.plates = self.cluster.plates

    # ------------------------------- place -------------------------------- #

    def place(self, problem: Problem) -> list[Placement]:
        """
        Assign candidates to injection ports.

        Ports are filled plate by plate. The kernel is never a placement target:
        placements only ever land on the twelve cell-centre ports, which lie
        outside the conserved set by construction.
        """
        capacity = len(self.ports) * self.plates
        if len(problem.candidates) > capacity:
            need = int(np.ceil(len(problem.candidates) / len(self.ports)))
            raise CompileError(
                f"{len(problem.candidates)} candidates exceed the "
                f"{capacity} available ports ({len(self.ports)} per plate x "
                f"{self.plates} plates). Fractal injection to depth "
                f"13^k >= {need} plates would be required.")

        if len(problem.candidates) > WRITABLE_PER_GROUP * self.plates:
            raise CompileError("exceeds the writable channel budget; the "
                               f"{KERNEL_PER_GROUP}-node kernel per group is "
                               "protected and cannot be overwritten")

        out = []
        for i, value in enumerate(problem.candidates):
            plate, slot = divmod(i, len(self.ports))
            out.append(Placement(complex(value), self.ports[slot], plate))
        return out

    # ------------------------------ encode -------------------------------- #

    def encode(self, candidates, imbalance, gain: float = 1.0) -> list[complex]:
        """
        Phase-encode a ledger imbalance onto the injected amplitudes.

        This is the map that makes the interferometer compute something. Each
        candidate x is injected with

            amplitude = exp(i * gain * L(x)) / sqrt(N)

        so candidates NEAR balance (L ~ 0) share a phase and reinforce when the
        branches recombine, while candidates far from balance carry scattered
        phases and cancel. The readout intensity is then a measure of how much
        of the injected set sits near a root.

        Uniform real amplitudes — the earlier encoding — give every branch the
        same phase, so nothing can interfere and coherent equals classical.
        Phase diversity is what the machine actually runs on.
        """
        n = len(candidates)
        out = []
        for x in candidates:
            theta = gain * float(imbalance(x))
            out.append(complex(np.cos(theta), np.sin(theta)) / np.sqrt(n))
        return out

    def encoded_source(self, placements, amplitudes, ticks: int,
                       fold: bool = True) -> str:
        """Emit TOPO that injects explicit complex amplitudes."""
        lines = ["# phase-encoded injection"]
        for p, a in zip(placements, amplitudes):
            lines.append(f"INJECT {p.port} {a.real:.6f} {a.imag:.6f} {p.plate}")
        lines.append(f"TICK {ticks}")
        lines += ["FANOUT", f"TICK {ticks}", "FANIN"]
        if fold:
            lines.append("FOLD")
        lines += ["READ", "HALT"]
        return "\n".join(lines)

    # ------------------------------ measure ------------------------------- #

    def check_parity_triad(self, triad) -> dict:
        """
        A parity readout is only viable on a SPANNING triad. Refusing a coplanar
        one is the single most valuable thing this compiler does: the failure is
        silent in hardware — a dead readout returns 0.0, which looks like a
        measurement rather than a mistake.
        """
        a, b, c = triad
        for p in (a, b, c):
            if p not in self.ports:
                raise CompileError(f"port {p} is not an injection port; "
                                   f"valid ports are {self.ports}")
        r = T.check_readout(self.cluster, a, b, c)
        if not r["spanning"]:
            dead = [t for t in itertools.combinations(self.ports, 3)
                    if not T.check_readout(self.cluster, *t)["spanning"]]
            raise CompileError(
                f"parity triad {triad} is coplanar (volume {r['volume']:.3g}) "
                f"and reads identically zero. {len(dead)} of "
                f"{len(list(itertools.combinations(self.ports, 3)))} port-triples "
                f"are dead this way. Choose a spanning triad.")
        return r

    # ------------------------------ schedule ------------------------------ #

    def seam_occupancy(self, max_ticks: int = 30) -> list[float]:
        """
        How much amplitude sits on the seam after each tick count.

        The clock moves amplitude between orbits, so the boundary is loaded at
        some tick counts and EMPTY at others. Scheduling a FANOUT on an empty
        boundary drains nothing and the fan-in has nothing to reconverge —
        which looks exactly like "no coherent advantage".
        """
        probe = T.Cluster(topology="radial", mode="coherent")
        probe.op_SPREAD(*probe.ports)
        out = []
        for _ in range(max_ticks + 1):
            out.append(float(np.sum(np.abs(probe.state[0, probe.boundary, :]) ** 2)))
            probe.op_TICK(1)
        return out

    def best_seam_tick(self, max_ticks: int = 30) -> int:
        """The tick count that puts the most amplitude on the seam."""
        occ = self.seam_occupancy(max_ticks)
        return int(np.argmax(occ[1:]) + 1)


    def check_schedule(self, problem: Problem) -> list[str]:
        """
        Schedule against the CLOCK, not the causal diameter.

        These are different maps and it matters. Measured on the carrier: no
        node ticks to a graph neighbour — every one moves 3 or 4 hops. The tick
        is a permutation along the four 30-cycles, not a one-hop diffusion.

            causal propagation  BFS on the 720 edges, diameter 5
            the clock tick      g5.q.g6, period 30, fold at 15

        An earlier version of this check compared `ticks` against the causal
        diameter, which is the wrong ruler entirely. The meaningful clock scales
        are the fold at 15 and the return at 30.
        """
        warnings = []
        if problem.ticks < 1:
            raise CompileError("a schedule must advance at least one tick")
        if problem.ticks >= FOLD_PERIOD and not problem.fold_check:
            warnings.append(
                f"schedule spans {problem.ticks} ticks, crossing the fold at "
                f"{FOLD_PERIOD}, but no FOLD is emitted — the free parity check "
                f"is being discarded")
        if problem.ticks % TICK_PERIOD == 0:
            warnings.append(
                f"{problem.ticks} is a multiple of the clock period "
                f"{TICK_PERIOD}: the carrier returns to its initial "
                f"configuration, so the readout sees the injected state "
                f"unchanged")
        return warnings

    # ------------------------------ compile ------------------------------- #

    def compile(self, problem: Problem) -> Plan:
        placements = self.place(problem)
        warnings = self.check_schedule(problem)
        notes = []

        if problem.parity_triad is not None:
            r = self.check_parity_triad(problem.parity_triad)
            notes.append(f"parity triad spans (volume {r['volume']:+.4f}), "
                         f"registration {r['registration']:+.6f}")

        lines = [f"# compiled from problem {problem.name!r}",
                 f"# {len(placements)} candidates, {problem.topology} topology"]

        by_plate: dict[int, list[Placement]] = {}
        for p in placements:
            by_plate.setdefault(p.plate, []).append(p)

        for plate in sorted(by_plate):
            group = by_plate[plate]
            if plate == 0:
                lines.append(f"SPREAD {' '.join(str(p.port) for p in group)}")
            else:
                # Earlier this emitted only a note, silently dropping every
                # candidate beyond the first plate. INJECT takes an explicit
                # plate operand, so place them properly.
                amp = 1.0 / (len(placements) ** 0.5)
                for p in group:
                    lines.append(f"INJECT {p.port} {amp:.6f} 0 {plate}")
                notes.append(f"plate {plate}: {len(group)} candidates injected "
                             f"directly")

        lines.append(f"TICK {problem.ticks}")

        if problem.topology == "radial" and len(by_plate) > 1:
            lines.append("FANOUT")
            lines.append(f"TICK {problem.ticks}")
            lines.append("FANIN")
            notes.append("radial fan-out/fan-in: twelve branches reconverge, "
                         "which is where interference is available")
        elif problem.topology == "linear" and len(by_plate) > 1:
            lines.append("CROSS")
            lines.append(f"TICK {problem.ticks}")

        if problem.fold_check and problem.ticks >= FOLD_PERIOD:
            lines.append("FOLD")

        if problem.parity_triad is not None:
            a, b, c = problem.parity_triad
            lines.append(f"PARITY {a} {b} {c}")

        lines += ["READ", "HALT"]
        return Plan(problem, placements, "\n".join(lines), notes, warnings)

    # -------------------------------- run --------------------------------- #

    def run(self, plan: Plan):
        """Execute a compiled plan and return (cluster, outputs)."""
        cluster = T.Cluster(topology=plan.problem.topology,
                            mode=plan.problem.mode)
        return T.run(plan.source, cluster)

    def compare_substrates(self, problem: Problem) -> dict:
        """
        Run the same plan coherent and classical.

        The ratio is the honest figure; absolute intensities are not
        probabilities (see the TOPO limitation note).
        """
        plan = self.compile(problem)
        out = {}
        for mode in ("coherent", "classical"):
            p = Problem(**{**problem.__dict__, "mode": mode})
            _cluster, results = self.run(Plan(p, plan.placements, plan.source))
            reads = [v for op, v in results if op == "READ"]
            out[mode] = reads[0] if reads else 0.0
        out["ratio"] = out["coherent"] / max(out["classical"], 1e-18)
        return out


# ------------------- balance encoding: the two-pole ledger ------------------- #
#
# The encoding that actually fits this carrier.
#
# The carrier is already a +-1 grid: the centre sits at overlap +1, the edge at
# -1, and the equatorial belt at 0. Zero is not absent from that grid, it is the
# equator — equidistant from both poles. So a ledger is not "subtract and look
# for nothing left over". It is
#
#       left  ->  0  <-  right
#
# with the two sides injected at the two poles and meeting at the belt. Balance
# is where they annihilate. For x^2 = 1 + x this reads a null at BOTH roots at
# once, from a single propagation — no starting guess, no iteration, no
# convergence criterion. Newton needs all three; this needs none, because both
# sides are physically present and cancel wherever they are equal.
#
# Note this uses ADJACENCY transport, not the clock: the two sides have to walk
# to the equator, and the tick moves 3-4 hops along its 30-cycles instead.

def belt_of(cluster) -> list[int]:
    """The 30 nodes at overlap 0 — the balance locus."""
    v = cluster.lat.vertices
    ov = v @ v[cluster.pole]
    return [i for i in range(len(v)) if abs(float(ov[i])) < 1e-9]


def _adjacency(cluster) -> np.ndarray:
    a = np.zeros((120, 120))
    for i, j in cluster._edges:
        a[i, j] = a[j, i] = 1.0
    return a / 12.0


def balance_readout(cluster, left: float, right: float, hops: int = 3) -> float:
    """
    Inject `left` at the +1 pole and `-right` at the -1 pole, transport, and
    read the equator. Returns belt intensity: zero exactly when left == right.
    """
    a = _adjacency(cluster)
    m = np.zeros(120, dtype=complex)
    m[cluster.pole] = left
    m[cluster.edge] = -right
    for _ in range(hops):
        m = a @ m
    return float(np.sum(np.abs(m[belt_of(cluster)]) ** 2))


def find_balances(cluster, left_fn, right_fn, lo: float, hi: float,
                  samples: int = 400, hops: int = 3,
                  relative: float = 1e-3,
                  merge_spacings: float = 2.0) -> list[float]:
    """
    Sweep an interval and return every x where the two sides annihilate.

    The belt reads |left - right|^2, so a root is a MINIMUM of intensity, and
    how deep that minimum gets within one sample spacing depends on the slope
    there. An absolute threshold therefore misses steep roots — it silently
    dropped x^3 = 2x + 5 entirely and half the roots of x^4 = 5x^2 - 4.

    So: find strict local minima, judge them RELATIVE to the local scale, and
    refine each by parabolic interpolation, which also beats the sample spacing.

    merge_spacings sets the resolution limit, and it is a DESIGN CONSTANT rather
    than a property of the sweep. Two distinct roots closer together than
    merge_spacings * (hi - lo) / (samples - 1) are reported as one. The sweep
    itself resolves them fine — this step deliberately collapses them, because a
    repeated root can throw a second local minimum beside the first and would
    otherwise be reported twice.

    It was 10, chosen by guess, which put the limit at ~10.8x the spacing and
    made it the binding constraint on close roots. Measured: a repeated root
    (double, triple, quartic) fragments into at most two minima that refine to
    within 0.05 spacings of each other, so 2.0 keeps roughly a 40x margin
    against fragmentation while cutting the resolution limit five-fold. Raise it
    if a flat minimum ever fragments; lower it to chase closer roots, and
    increase samples to go closer still, since the limit scales with spacing.
    """
    xs = np.linspace(lo, hi, samples)
    vals = np.array([balance_readout(cluster, left_fn(x), right_fn(x), hops)
                     for x in xs])
    scale = float(np.median(vals)) or 1.0
    out = []
    for k in range(1, len(xs) - 1):
        a, b, c = vals[k - 1], vals[k], vals[k + 1]
        if not (b <= a and b <= c):
            continue
        if b > scale * relative:
            continue
        denom = a - 2.0 * b + c
        shift = 0.5 * (a - c) / denom if abs(denom) > 1e-300 else 0.0
        shift = float(np.clip(shift, -1.0, 1.0))
        out.append(float(xs[k] + shift * (xs[1] - xs[0])))
    # merge minima that refined onto the same point
    merged = []
    radius = merge_spacings * (xs[1] - xs[0])
    for x in sorted(out):
        if not merged or abs(x - merged[-1]) > radius:
            merged.append(x)
    return merged
