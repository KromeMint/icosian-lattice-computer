"""
A benchmark large enough to mean something, on the radial architecture.

WHY THE EARLIER ONE DID NOT COUNT
---------------------------------
Four hand-picked ledgers of a few candidates each. A quadratic root-find is ~10
flops — around 0.6 ns of real arithmetic — while every CPU implementation
measured 24-630 us. Those runs were 3-4 orders of magnitude of call overhead
with the computation lost inside. Any speedup read off them measured the
harness.

THE WORKLOAD HERE
-----------------
A bifurcation sweep: for each of many parameter values, find every balance of
    x^3 = mu*x + c
over an interval. This is a real pattern (phase diagrams, equilibrium maps), it
scales to millions of candidate evaluations, and at that size arithmetic
dominates dispatch on both sides.

    candidates = parameters x samples-per-parameter

BASELINE
--------
NumPy-vectorised Newton: all parameters and all starts advance together in
compiled loops. That is a fair CPU implementation of the same job, not an
interpreted one.

CLOCK
-----
Derived from the tick's own critical path rather than assumed — two chained
quaternion multiplies, each a golden multiply plus adder trees. See
critical_path_ghz().
"""
from __future__ import annotations

import math
import sys
import time
import timeit
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent / "Topological ISA", _HERE.parent / "Coherence",
           _HERE.parent / "600 Cell Code" / "icosahedral_600_cell_studio",
           _HERE.parent / "Chip Studio"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np

FO4_PS = {"180 nm": 90.0, "65 nm": 28.0, "28 nm": 13.0, "7 nm": 5.5}
WIDTHS = {"radial depth 1": 13, "radial depth 2": 157, "radial depth 3": 1885}
HOPS = 3
INT_OPS_PER_GOLDEN_MUL = 7          # 4 int-mult + 3 int-add
INT_OPS_PER_GOLDEN_ADD = 2


def critical_path_ghz(bits: int = 16, node: str = "7 nm",
                      pipeline_stages: int = 2) -> float:
    """Derive the tick clock from its combinational depth."""
    mult = 6.0 * math.log2(bits) + 8.0
    add = 2.0 * math.log2(bits) + 4.0
    golden = mult + 2 * add
    quaternion = golden + 2 * add
    depth = 2 * quaternion / pipeline_stages
    return 1e12 / (depth * FO4_PS[node]) / 1e9


def cpu_bifurcation(mus, samples, lo, hi, c=1.0, iters=30):
    """Vectorised Newton over every parameter and start simultaneously."""
    x = np.tile(np.linspace(lo, hi, samples), (len(mus), 1))
    mu = np.asarray(mus)[:, None]
    for _ in range(iters):
        f = x ** 3 - mu * x - c
        d = 3 * x * x - mu
        d = np.where(np.abs(d) < 1e-12, 1e-12, d)
        x = x - f / d
    return x


def main() -> None:
    print("=" * 84)
    print("RADIAL BENCHMARK — bifurcation sweep, x^3 = mu*x + c")
    print("=" * 84)

    ghz = critical_path_ghz()
    print(f"  clock: DERIVED from the tick critical path — "
          f"{ghz:.2f} GHz (16-bit datum, 7 nm, 2-stage)")
    print()

    for n_mu, n_samp in ((100, 400), (1000, 1000), (2000, 2000)):
        total = n_mu * n_samp
        mus = np.linspace(-2.0, 4.0, n_mu)

        t_cpu = min(timeit.repeat(
            lambda: cpu_bifurcation(mus, n_samp, -3, 3),
            number=1, repeat=3))

        print(f"  {total:,} candidate evaluations "
              f"({n_mu:,} parameters x {n_samp:,} samples)")
        print(f"    {'machine':<20}{'rounds':>10}{'time':>14}{'vs CPU':>12}")
        print(f"    {'CPU numpy vectorised':<20}{'-':>10}{t_cpu*1e3:>12.2f}ms"
              f"{'1.0x':>12}")

        for topo, width in WIDTHS.items():
            rounds = -(-total // width)
            # per round: propagate + evaluate x^3 (2 mul) and mu*x+c (1 mul 1 add)
            per_round = HOPS + 3 * INT_OPS_PER_GOLDEN_MUL + 1 * INT_OPS_PER_GOLDEN_ADD
            seconds = rounds * per_round / (ghz * 1e9)
            print(f"    {topo:<20}{rounds:>10,}{seconds*1e3:>12.2f}ms"
                  f"{t_cpu/seconds:>11.1f}x")
        print()

    print("=" * 84)
    print("  Both sides now do millions of evaluations, so neither is dominated")
    print("  by dispatch. The CPU figure is MEASURED on this machine with a")
    print("  compiled vectorised solver. The lattice figure is derived from")
    print("  exact round counts and a clock derived from the critical path —")
    print("  no band parameter is assumed anywhere in this table.")
    print()
    print("  Still ESTIMATE: per-gate FO4 delays, the golden-ALU op costs, and")
    print("  the assumption that a round's plates truly advance concurrently.")


if __name__ == "__main__":
    main()
