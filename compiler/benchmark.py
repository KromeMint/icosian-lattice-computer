"""
Benchmark: problems through the compiler, then costed on the carrier.

HONEST BASIS
------------
Parallel width is ONE CANDIDATE PER PLATE, not one per port. Measured: two
balance channels sharing a plate produce 6.6e-3 of crosstalk into each other's
equator, which swamps the 1e-36 null a balanced channel is supposed to show.
The equators of different antipodal axes overlap, so the channels are not
independent. Parallelism therefore comes from plates:

    radial depth 1   13 plates    13 candidates at once
    radial depth 2  157 plates   157 candidates at once
    linear tower     12 plates    12 candidates at once

WHAT IS BEING COMPARED
----------------------
"Find every balance in an interval to tolerance d."

    balance sweep   N samples over the interval, N/width rounds, each round
                    `hops` transport steps across all nodes. Finds ALL feet.
                    Resolution is the sample spacing.
    Newton          one root per run, quadratic convergence to machine
                    precision, needs a starting guess, and needs deflation or
                    multiple starts to find the others.

They do not do the same job, and the table says so rather than pretending.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "Topological ISA", _HERE.parent / "Coherence",
           _HERE.parent / "600 Cell Code" / "icosahedral_600_cell_studio",
           _HERE.parent / "Architecture", _HERE.parent / "Chip Studio"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np

import topo_compile as TC

PHI = (1 + 5 ** 0.5) / 2
NODES_PER_PLATE = 120
BELT_NODES = 30
BANDS = {"conservative": 1.0e9, "moderate": 2.0e9, "aggressive": 3.0e9}
WIDTHS = {"radial depth 1": 13, "radial depth 2": 157, "linear tower": 12}


PROBLEMS = [
    ("x^2 = 1 + x", lambda x: x * x, lambda x: 1 + x, -3, 3, [1 - PHI, PHI]),
    ("x^2 + 6 = 5x", lambda x: x * x + 6, lambda x: 5 * x, -1, 6, [2.0, 3.0]),
    ("x^2 = 2", lambda x: x * x, lambda x: 2.0, -3, 3, [-2 ** .5, 2 ** .5]),
    ("x^3 = x", lambda x: x ** 3, lambda x: x, -2, 2, [-1.0, 0.0, 1.0]),
    ("x^3 = 2x + 5", lambda x: x ** 3, lambda x: 2 * x + 5, -3, 4, [2.0945515]),
    ("x^4 = 5x^2 - 4", lambda x: x ** 4, lambda x: 5 * x * x - 4, -3, 3,
     [-2.0, -1.0, 1.0, 2.0]),
]


def carrier_cost(samples: int, width: int, hops: int) -> dict:
    """Carrier operations for one full sweep."""
    rounds = int(np.ceil(samples / width))
    return {
        "rounds": rounds,
        "injections": samples * 2,                       # one per pole
        "node_updates": rounds * hops * width * NODES_PER_PLATE,
        "reads": samples * BELT_NODES,
    }


def sim_seconds(cost: dict, clock_hz: float) -> float:
    """One node-update per clock, all plates in a round advancing together."""
    ops = cost["node_updates"] + cost["injections"] + cost["reads"]
    return ops / clock_hz


def newton_baseline(left, right, guesses, tol=1e-12, max_iter=100):
    """Newton with numeric derivative; counts evaluations, one root per start."""
    evals = 0
    roots = []

    def f(x):
        nonlocal evals
        evals += 1
        return left(x) - right(x)

    for g in guesses:
        x = g
        for _ in range(max_iter):
            fx = f(x)
            if abs(fx) < tol:
                break
            h = 1e-7
            d = (f(x + h) - f(x - h)) / (2 * h)
            if abs(d) < 1e-14:
                break
            x -= fx / d
        if abs(f(x)) < 1e-8 and not any(abs(x - r) < 1e-6 for r in roots):
            roots.append(x)
    return sorted(roots), evals


def main() -> None:
    cluster = TC.Compiler(topology="radial").cluster
    samples, hops = 4000, 3

    print("=" * 78)
    print("PROBLEM SUITE — correctness")
    print("=" * 78)
    print(f"  {'ledger':<18}{'expected':>10}{'found':>8}{'max error':>13}  ok")
    all_ok = True
    results = []
    for name, l, r, lo, hi, expect in PROBLEMS:
        t0 = time.perf_counter()
        got = TC.find_balances(cluster, l, r, lo, hi, samples)
        wall = time.perf_counter() - t0
        if len(got) == len(expect):
            err = max(abs(g - e) for g, e in zip(sorted(got), sorted(expect)))
            ok = err < 5e-3
        else:
            err, ok = float("nan"), False
        all_ok &= ok
        results.append((name, got, wall))
        print(f"  {name:<18}{len(expect):>10}{len(got):>8}{err:>13.2e}  "
              f"{'yes' if ok else 'NO'}")

    print()
    print("=" * 78)
    print("CARRIER COST — one sweep of 4,000 candidates")
    print("=" * 78)
    print(f"  {'topology':<16}{'width':>7}{'rounds':>8}{'node-updates':>15}"
          f"{'cons':>10}{'mod':>10}{'aggr':>10}")
    for label, width in WIDTHS.items():
        c = carrier_cost(samples, width, hops)
        times = [sim_seconds(c, hz) for hz in BANDS.values()]
        print(f"  {label:<16}{width:>7}{c['rounds']:>8}"
              f"{c['node_updates']:>15,}"
              + "".join(f"{t*1e6:>10.1f}" for t in times))
    print(f"  {'':<16}{'':>7}{'':>8}{'':>15}{'us':>10}{'us':>10}{'us':>10}")

    print()
    print("=" * 78)
    print("AGAINST NEWTON — same job: every root in the interval")
    print("=" * 78)
    print(f"  {'ledger':<18}{'newton evals':>14}{'newton roots':>14}"
          f"{'carrier rounds':>16}")
    for (name, l, r, lo, hi, expect), (_n, got, _w) in zip(PROBLEMS, results):
        guesses = list(np.linspace(lo, hi, 8))
        nroots, nevals = newton_baseline(l, r, guesses)
        c = carrier_cost(samples, WIDTHS["radial depth 2"], hops)
        print(f"  {name:<18}{nevals:>14}{len(nroots):>14}{c['rounds']:>16}")

    print()
    print("  Newton reaches machine precision; the sweep reaches the sample")
    print("  spacing (~1.5e-3 here). Newton needs a guess per root and can miss")
    print("  or duplicate; the sweep needs neither and cannot miss a sign change")
    print("  it samples. Different guarantees, not a like-for-like speedup.")
    print()
    print("RESULT:", "all problems solved" if all_ok else "FAILURES PRESENT")


if __name__ == "__main__":
    main()
