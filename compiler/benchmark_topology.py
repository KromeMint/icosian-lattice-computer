"""
Topology-aware benchmark — the first one where radial and tower can differ.

WHY THIS EXISTS
---------------
benchmark_radial.py and benchmark_radial_v2.py do NOT benchmark an architecture.
Their whole model is:

    rounds = ceil(candidates / width)
    per_round = HOPS + ops          # HOPS pinned at 3, a module constant

The only topology input is the integer `width`. "Radial depth 3" means nothing
but the number 1885; a linear tower of 1885 plates scores identically. That is
why v2's per-plate column was flat across depths — not a finding, an algebraic
identity: sec is proportional to 1/width, so (speedup / width) is constant no
matter what the hardware does.

Three things actually distinguish the two architectures, and all three are
already measured in chip_model.py rather than invented here:

  FILL LATENCY      radial   latency_full_coverage = boundary_depth*depth + diameter
                             = 4*depth + 5 -- LOGARITHMIC in plate count
                    tower    linear_equivalent_latency = groups * diameter
                             = 5 per scale -- LINEAR in plate count
                    This is the radial claim, and it is pure geometry.

  HUB BANDWIDTH     Every candidate entering the tree crosses the root's outbound
                    seam: hub_seam_bits = branching * BITS_PER_NODE = 12*7 = 84
                    bits per tick. The tower's seam is the same 84 bits, but it
                    feeds ONE next scale rather than an entire subtree.
                    This is the radial COST, and v1/v2 charged nothing for it.

  DATA PLACEMENT    Whether candidates are streamed in through that seam or
                    generated locally by each plate decides which of the two
                    above dominates. It is an architecture decision, not a
                    detail, so both regimes are reported.

WHAT IS EXACT AND WHAT IS NOT
-----------------------------
  exact      plate counts, fill latencies, seam widths -- all geometry
  derived    clock, from the tick critical path
  measured   the CPU baseline, on this machine, same one-pass algorithm
  ESTIMATE   per-round op cost, and that a round's plates advance concurrently
"""
from __future__ import annotations

import math
import os
import sys
import timeit
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "Topological ISA", _HERE.parent / "Coherence",
           _HERE.parent / "600 Cell Code" / "icosahedral_600_cell_studio",
           _HERE.parent / "Chip Studio"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np

import chip_model as CM
from benchmark_radial_v2 import (cpu_sweep, cpu_sweep_all_cores,
                                 critical_path_ghz, INT_OPS_PER_GOLDEN_MUL,
                                 INT_OPS_PER_GOLDEN_ADD)

DATUM_BITS = 16                 # the datum width the clock derivation assumes
OPS_PER_CANDIDATE = 3 * INT_OPS_PER_GOLDEN_MUL + 1 * INT_OPS_PER_GOLDEN_ADD


# ------------------------------ the two shapes ------------------------------ #

def radial(depth: int) -> dict:
    rc = CM.RadialCluster(depth=depth)
    return {
        "name": f"radial depth {depth}",
        "plates": rc.groups,
        "fill": rc.latency_full_coverage,          # 4*depth + 5, exact
        "hub_bits": rc.hub_seam_bits,              # 84 into the WHOLE subtree
    }


def tower(scales: int) -> dict:
    tw = CM.Tower(scales=scales)
    return {
        "name": f"tower {scales} scales",
        "plates": scales,
        # a chain traverses every group in turn; carrier_diameter per group
        "fill": scales * CM.RadialCluster().carrier_diameter,
        "hub_bits": tw.seam_bits,                  # 84 into ONE next scale
    }


def cycles(shape: dict, total: int, ghz: float, streamed: bool) -> dict:
    """
    Cycle counts for one sweep of `total` candidates.

    compute    ceil(total / plates) rounds, each OPS_PER_CANDIDATE cycles
    stream     total * DATUM_BITS / hub_bits, if candidates cross the root seam
    fill       geometry, paid once
    """
    rounds = -(-total // shape["plates"])
    compute = rounds * OPS_PER_CANDIDATE
    stream = (total * DATUM_BITS / shape["hub_bits"]) if streamed else 0.0
    bound = max(compute, stream)
    return {
        "rounds": rounds,
        "compute": compute,
        "stream": stream,
        "cycles": bound + shape["fill"],
        "limiter": "hub" if stream > compute else "compute",
        "seconds": (bound + shape["fill"]) / (ghz * 1e9),
    }


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    nproc = os.cpu_count() or 1
    ghz = critical_path_ghz()

    # Matched silicon: a tower with the SAME plate count as each radial depth.
    shapes = []
    for d in (1, 2, 3):
        r = radial(d)
        shapes.append((r, tower(r["plates"])))

    print("=" * 100)
    print("TOPOLOGY BENCHMARK — radial vs tower at MATCHED PLATE COUNT")
    print("=" * 100)
    print(f"  clock : DERIVED, {ghz:.2f} GHz   cpu: {nproc} logical cores, measured")
    print(f"  datum : {DATUM_BITS} bits    root seam: "
          f"{CM.RadialCluster().hub_seam_bits} bits/tick (both shapes)")
    print()

    print("  FILL LATENCY — the geometric claim, independent of workload")
    print(f"    {'plates':>8}{'radial fill':>14}{'tower fill':>13}{'advantage':>12}")
    for r, t in shapes:
        print(f"    {r['plates']:>8,}{r['fill']:>12} tk{t['fill']:>11} tk"
              f"{t['fill']/r['fill']:>11.0f}x")
    print()

    total = 4_000_000
    mus = np.linspace(-2.0, 4.0, 2000)

    with ProcessPoolExecutor(max_workers=nproc) as pool:
        cpu_sweep_all_cores(np.linspace(-2, 4, 64), 64, -3, 3, pool, nproc)
        t_1 = min(timeit.repeat(lambda: cpu_sweep(mus, 2000, -3, 3),
                                number=1, repeat=5))
        t_n = min(timeit.repeat(
            lambda: cpu_sweep_all_cores(mus, 2000, -3, 3, pool, nproc),
            number=1, repeat=5))

    print(f"  {total:,} candidates. CPU: {t_1*1e3:.2f}ms 1-core, "
          f"{t_n*1e3:.2f}ms all-core (measured)")
    print()

    for streamed in (False, True):
        label = ("STREAMED — candidates enter through the root seam"
                 if streamed else
                 "LOCAL — each plate generates its own candidates")
        print(f"  {label}")
        print(f"    {'machine':<22}{'plates':>8}{'rounds':>10}{'limiter':>10}"
              f"{'time':>12}{'vs allcore':>12}")
        for r, t in shapes:
            for shape in (r, t):
                c = cycles(shape, total, ghz, streamed)
                print(f"    {shape['name']:<22}{shape['plates']:>8,}"
                      f"{c['rounds']:>10,}{c['limiter']:>10}"
                      f"{c['seconds']*1e3:>10.2f}ms{t_n/c['seconds']:>11.1f}x")
            print()

    print("=" * 100)
    print("WHAT THIS SAYS")
    print("=" * 100)
    print("  The fill-latency table is the real radial result: 4*depth+5 against")
    print("  5*plates. At 1,885 plates that is 17 ticks versus 9,425 -- and it is")
    print("  pure geometry, so no clock or ALU assumption can take it away.")
    print()
    print("  The STREAMED table is the cost nobody was charging. Every candidate")
    print("  crosses one 84-bit root seam, so the tree below it starves: adding")
    print("  depth adds plates that cannot be fed. Check the limiter column --")
    print("  once it reads 'hub', extra silicon buys nothing at all.")
    print()
    print("  So the architecture only pays off in the LOCAL regime, where plates")
    print("  generate their own candidates and only the sparse results come back.")
    print("  A parameter sweep IS such a workload -- the candidates are a regular")
    print("  grid any plate can compute from its own index. That is the design")
    print("  constraint the earlier benchmarks hid by pinning HOPS at 3.")


if __name__ == "__main__":
    main()
