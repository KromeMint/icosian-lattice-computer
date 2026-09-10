"""
Radial benchmark, v2 — same algorithm on both sides, and normalised for silicon.

WHY v2 EXISTS
-------------
v1 (benchmark_radial.py) reported up to 179,268x. That number is not usable, for
three reasons found by reading its own tables:

  1. ALGORITHM MISMATCH. v1's CPU baseline ran 30 Newton iterations over every
     candidate, while the lattice was charged for ONE evaluation per candidate.
     The sweep genuinely needs only one pass — but then the CPU must be allowed
     to run one pass too. Comparing a 30-pass CPU to a 1-pass lattice puts a
     bare factor of ~30 into the ratio that has nothing to do with architecture.

  2. SINGLE-CORE BASELINE. numpy elementwise work is single-threaded, so v1
     compared a whole lattice against one core of a six-core part.

  3. NO AREA NORMALISATION. rounds = ceil(total / width), so the speedup is
     EXACTLY linear in plate count by construction. Depth 3 has 145x the plates
     of depth 1 and scores 145x more. Reporting that as an architectural win
     is reporting "I bought more silicon" as though it were a discovery.

This file fixes all three and reports latency and throughput separately, because
they answer different questions and only one of them is exact.

WHAT IS EXACT AND WHAT IS NOT
-----------------------------
  exact      round counts (pure geometry: ceil(candidates / width))
  derived    clock, from the tick critical path — not a free band parameter
  measured   every CPU number here, on this machine
  ESTIMATE   per-gate FO4 delay, golden-ALU op costs, and above all the
             assumption that a round's plates truly advance concurrently

That last assumption is what the throughput column rests on. It is unverified.
The latency column does not depend on it.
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


# --------------------------- the same algorithm ----------------------------- #

def cpu_sweep(mus, samples, lo, hi, c=1.0):
    """
    THE SAME JOB THE LATTICE DOES: evaluate the ledger at every candidate and
    locate every sign change. One pass, no iteration — exactly what the carrier
    sweep performs, so the two sides are now comparable.
    """
    x = np.linspace(lo, hi, samples)[None, :]
    mu = np.asarray(mus)[:, None]
    f = x ** 3 - mu * x - c                      # one evaluation per candidate
    return np.count_nonzero(np.signbit(f[:, :-1]) != np.signbit(f[:, 1:]))


def cpu_newton(mus, samples, lo, hi, c=1.0, iters=30):
    """v1's baseline, kept so the inflation is visible rather than asserted."""
    x = np.tile(np.linspace(lo, hi, samples), (len(mus), 1))
    mu = np.asarray(mus)[:, None]
    for _ in range(iters):
        f = x ** 3 - mu * x - c
        d = 3 * x * x - mu
        d = np.where(np.abs(d) < 1e-12, 1e-12, d)
        x = x - f / d
    return x


def _chunk(a):
    mus, samples, lo, hi = a
    return cpu_sweep(mus, samples, lo, hi)


def cpu_sweep_all_cores(mus, samples, lo, hi, pool, nproc):
    """The same one-pass sweep, split across every core the machine has."""
    parts = np.array_split(np.asarray(mus), nproc)
    return sum(pool.map(_chunk, [(p, samples, lo, hi) for p in parts]))


def lattice_seconds(total, width, ghz):
    """Exact round count; the only ESTIMATE is the per-round op cost."""
    rounds = -(-total // width)
    per_round = HOPS + 3 * INT_OPS_PER_GOLDEN_MUL + 1 * INT_OPS_PER_GOLDEN_ADD
    return rounds, rounds * per_round / (ghz * 1e9)


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    nproc = os.cpu_count() or 1
    ghz = critical_path_ghz()

    print("=" * 92)
    print("RADIAL BENCHMARK v2 — bifurcation sweep, x^3 = mu*x + c")
    print("=" * 92)
    print(f"  clock : DERIVED from the tick critical path — {ghz:.2f} GHz "
          f"(16-bit datum, 7 nm, 2-stage)")
    print(f"  cpu   : {nproc} logical cores, measured, same one-pass algorithm")
    print()

    with ProcessPoolExecutor(max_workers=nproc) as pool:
        # warm the workers so process startup is not charged to the first timing
        cpu_sweep_all_cores(np.linspace(-2, 4, 64), 64, -3, 3, pool, nproc)

        for n_mu, n_samp in ((100, 400), (1000, 1000), (2000, 2000)):
            total = n_mu * n_samp
            mus = np.linspace(-2.0, 4.0, n_mu)

            t_1 = min(timeit.repeat(lambda: cpu_sweep(mus, n_samp, -3, 3),
                                    number=1, repeat=5))
            t_n = min(timeit.repeat(
                lambda: cpu_sweep_all_cores(mus, n_samp, -3, 3, pool, nproc),
                number=1, repeat=5))
            t_newton = min(timeit.repeat(lambda: cpu_newton(mus, n_samp, -3, 3),
                                         number=1, repeat=3))

            print(f"  {total:,} candidate evaluations "
                  f"({n_mu:,} parameters x {n_samp:,} samples)")
            print(f"    {'machine':<26}{'plates':>8}{'rounds':>10}"
                  f"{'time':>12}{'vs 1core':>10}{'vs allcore':>12}{'per plate':>11}")
            print(f"    {'CPU sweep, 1 core':<26}{'-':>8}{'-':>10}"
                  f"{t_1*1e3:>10.2f}ms{'1.0x':>10}{'':>12}{'':>11}")
            print(f"    {'CPU sweep, all cores':<26}{'-':>8}{'-':>10}"
                  f"{t_n*1e3:>10.2f}ms{t_1/t_n:>9.1f}x{'1.0x':>12}{'':>11}")

            for topo, width in WIDTHS.items():
                rounds, sec = lattice_seconds(total, width, ghz)
                per_plate = (t_n / sec) / width
                print(f"    {topo:<26}{width:>8,}{rounds:>10,}"
                      f"{sec*1e3:>10.2f}ms{t_1/sec:>9.1f}x{t_n/sec:>11.1f}x"
                      f"{per_plate:>10.2f}x")

            print(f"    {'(v1 baseline, 30x Newton)':<26}{'-':>8}{'-':>10}"
                  f"{t_newton*1e3:>10.2f}ms  <- v1 divided by THIS, not the sweep")
            print()

    print("=" * 92)
    print("HOW TO READ THIS")
    print("=" * 92)
    print("  LATENCY is the exact claim. Round count is pure geometry:")
    print("  ceil(candidates / width). Wider carrier, fewer serialised rounds.")
    print("  Nothing about the clock or the ALU can change it.")
    print()
    print("  THROUGHPUT ('vs allcore') is the ESTIMATE. It assumes every plate")
    print("  in a round advances concurrently. That is exactly the assumption")
    print("  no measurement here tests, and the whole column scales with it.")
    print()
    print("  PER PLATE is the number that says whether the ARCHITECTURE wins.")
    print("  Speedup is linear in width by construction, so a bigger depth")
    print("  scoring bigger is arithmetic, not evidence. If per-plate is flat")
    print("  across depths, extra depth is buying silicon and not insight.")
    print()
    print("  The v1 headline (up to 179,268x) came from dividing by the 30x")
    print("  Newton row against a single core. Both sides of that ratio were")
    print("  wrong in the same direction.")


if __name__ == "__main__":
    main()
