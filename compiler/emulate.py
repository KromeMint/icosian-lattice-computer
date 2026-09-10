"""
End-to-end cluster emulator.

Runs a problem the way the hardware would: one candidate per plate, batched into
rounds, every plate in a round advancing together under one holonomic step.

This is not `find_balances` with a progress bar. That helper evaluates every
sample sequentially on the host. This executes ROUNDS: it loads `width`
candidates into `width` plates, propagates the whole cluster at once, reads each
plate's own equator, and moves to the next batch — which is the only schedule
the measured crosstalk permits (per-plate width is 1; see test_topo_compile).

    problem -> compile -> load plates -> propagate -> read equators -> roots
                              |                                          |
                              +-------- repeat per round -----------------+
"""
from __future__ import annotations

import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "Topological ISA", _HERE.parent / "Coherence",
           _HERE.parent / "600 Cell Code" / "icosahedral_600_cell_studio",
           _HERE.parent / "Architecture"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np

import topo_compile as TC
import topo_isa as T

NODES = 120
BELT = 30
BANDS = {"conservative": 1.0e9, "moderate": 2.0e9, "aggressive": 3.0e9}
TOPOLOGIES = {"linear tower": 12, "radial depth 1": 13, "radial depth 2": 157}


@dataclass
class RunStats:
    rounds: int = 0
    plate_loads: int = 0
    node_updates: int = 0
    belt_reads: int = 0
    wall_seconds: float = 0.0
    hops_per_round: int = 3
    round_io: int = 0

    def simulated_seconds(self, clock_hz: float) -> float:
        """
        Holonomic timing: a round advances EVERY plate in the same clock, so a
        propagation step costs one tick no matter how many nodes it touches.

        Charging node_updates serially — as an earlier version did — reports the
        same time for 26 rounds and 334 rounds, which erases the only thing the
        topology changes. The machine serialises ROUNDS, not node-updates.
        """
        steps = self.rounds * self.hops_per_round
        return (steps + self.round_io) / clock_hz

    def as_dict(self) -> dict:
        return {"rounds": self.rounds, "plate_loads": self.plate_loads,
                "node_updates": self.node_updates, "belt_reads": self.belt_reads}


@dataclass
class Emulator:
    """A cluster of `width` plates, each able to host one balance channel."""
    topology: str = "radial depth 2"
    hops: int = 3

    def __post_init__(self):
        self.width = TOPOLOGIES[self.topology]
        self.cluster = T.Cluster(topology="radial")
        self.pole = self.cluster.pole
        self.edge = self.cluster.edge
        self.belt = np.asarray(TC.belt_of(self.cluster))
        self.A = TC._adjacency(self.cluster)

    # ------------------------------ one round ----------------------------- #

    def run_round(self, batch, stats: RunStats) -> list[float]:
        """
        Load one candidate per plate and propagate the whole cluster together.

        State is (plates, 120): every plate advances under the same operator in
        the same step, which is what 'holonomic' buys — no per-plate sequencing.
        """
        n = len(batch)
        state = np.zeros((n, NODES))
        for k, (left, right) in enumerate(batch):
            state[k, self.pole] = left
            state[k, self.edge] = -right
        stats.plate_loads += n

        for _ in range(self.hops):
            state = state @ self.A.T           # all plates, one step
            stats.node_updates += n * NODES

        stats.rounds += 1
        stats.belt_reads += n * BELT
        stats.round_io += 2          # load + read, one cycle each per round
        return [float(np.sum(state[k, self.belt] ** 2)) for k in range(n)]

    # ------------------------------- a sweep ------------------------------ #

    def sweep(self, left_fn, right_fn, lo: float, hi: float,
              samples: int = 4000, relative: float = 1e-3):
        """Batch a sweep into rounds and return (roots, stats)."""
        stats = RunStats(hops_per_round=self.hops)
        t0 = time.perf_counter()

        xs = np.linspace(lo, hi, samples)
        pairs = [(left_fn(x), right_fn(x)) for x in xs]
        vals = []
        for start in range(0, samples, self.width):
            vals.extend(self.run_round(pairs[start:start + self.width], stats))
        vals = np.asarray(vals)

        scale = float(np.median(vals)) or 1.0
        roots = []
        for k in range(1, samples - 1):
            a, b, c = vals[k - 1], vals[k], vals[k + 1]
            if not (b <= a and b <= c) or b > scale * relative:
                continue
            denom = a - 2.0 * b + c
            shift = 0.5 * (a - c) / denom if abs(denom) > 1e-300 else 0.0
            roots.append(float(xs[k] + float(np.clip(shift, -1, 1))
                               * (xs[1] - xs[0])))
        merged = []
        for x in sorted(roots):
            if not merged or abs(x - merged[-1]) > 10 * (xs[1] - xs[0]):
                merged.append(x)

        stats.wall_seconds = time.perf_counter() - t0
        return merged, stats


PROBLEMS = [
    ("x^2 = 1 + x", lambda x: x * x, lambda x: 1 + x, -3, 3, 2),
    ("x^3 = x", lambda x: x ** 3, lambda x: x, -2, 2, 3),
    ("x^4 = 5x^2 - 4", lambda x: x ** 4, lambda x: 5 * x * x - 4, -3, 3, 4),
    ("x^3 = 2x + 5", lambda x: x ** 3, lambda x: 2 * x + 5, -3, 4, 1),
]


def main() -> None:
    samples = 4000
    print("=" * 78)
    print(f"CLUSTER EMULATION — {samples:,} candidates per problem")
    print("=" * 78)

    for topology in TOPOLOGIES:
        emu = Emulator(topology=topology)
        print(f"\n{topology}  (width {emu.width} plates, "
              f"1 balance channel each)")
        print(f"  {'ledger':<17}{'roots':>6}{'rounds':>8}{'node-upd':>12}"
              f"{'sim @2GHz':>12}{'emu wall':>11}")
        for name, l, r, lo, hi, expect in PROBLEMS:
            roots, st = emu.sweep(l, r, lo, hi, samples)
            ok = "" if len(roots) == expect else "  <- MISCOUNT"
            print(f"  {name:<17}{len(roots):>6}{st.rounds:>8}"
                  f"{st.node_updates:>12,}"
                  f"{st.simulated_seconds(2e9)*1e6:>11.1f}us"
                  f"{st.wall_seconds*1e3:>10.1f}ms{ok}")

    print()
    print("=" * 78)
    print("SIMULATED HARDWARE TIME, one 4,000-candidate sweep")
    print("=" * 78)
    print(f"  {'topology':<18}{'rounds':>8}" +
          "".join(f"{b:>15}" for b in BANDS))
    for topology in TOPOLOGIES:
        emu = Emulator(topology=topology)
        _roots, st = emu.sweep(lambda x: x * x, lambda x: 1 + x, -3, 3, samples)
        print(f"  {topology:<18}{st.rounds:>8}" +
              "".join(f"{st.simulated_seconds(hz)*1e6:>13.1f}us"
                      for hz in BANDS.values()))

    print()
    print("  Rounds are the latency figure — they are what the machine actually")
    print("  serialises. Node-updates barely change with topology because the")
    print("  work is identical; only how much of it happens at once differs.")


if __name__ == "__main__":
    main()
