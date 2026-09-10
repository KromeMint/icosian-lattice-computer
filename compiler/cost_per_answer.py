"""
Cost per ANSWER: time, dollars and power for solving a real problem.

Cost per operation says nothing useful on its own — a machine that does cheap
operations slowly is not cheap. This costs a defined workload end to end.

THE WORKLOAD
------------
    "Find every balance of a ledger in an interval, to ~1e-6."

    lattice   one sweep of N candidates, batched into rounds of `width`.
              Returns ALL roots. Latency is rounds x hops / clock, because a
              round advances every plate in one holonomic step.
    CPU       Newton from several starts, with deflation to collect distinct
              roots. Returns roots to machine precision, may miss some.

They do not give identical guarantees and the table says so. What is compared
is: how long, how much energy, and how many dollars, to get the answer.

MEASURED vs ESTIMATED — this matters when reading the table
-----------------------------------------------------------
    CPU time      MEASURED on this machine, wall clock.
    CPU power     nameplate TDP. Not measured; real draw varies.
    lattice time  ESTIMATE. Derived from round count (exact geometry) and clock
                  (an unverified band parameter).
    lattice power ESTIMATE. Band joules-per-op, unverified.
    dollars       ESTIMATE. Energy at a stated tariff, plus capital amortised
                  over a stated lifetime at full utilisation — an optimistic
                  assumption that flatters whichever machine is faster.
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

import chip_model as CM
import emulate as E

# ---- assumptions, all stated so they can be argued with --------------------- #
TARIFF_USD_PER_KWH = 0.15
LIFETIME_YEARS = 3.0
UTILISATION = 1.0
CPU_NAME = "AMD Ryzen 5 5600G"
CPU_TDP_WATTS = 65.0            # nameplate
CPU_PRICE_USD = 150.0
HOPS = 3

# (name, left, right, lo, hi, roots, golden_muls, golden_adds per candidate)
#
# The carrier compares the two sides; it does not EVALUATE them. Something must
# still compute x^2 and 1+x for every candidate, and on this machine that is the
# golden ALU. Omitting it — as the first version of this script did — hands the
# lattice a free lunch worth roughly its entire propagation budget.
#
# Golden ALU costs, from the Lattice Machine cost model:
#     golden multiply = 4 int-mult + 3 int-add
#     golden add/sub  = 2 int-add
PROBLEMS = [
    ("x^2 = 1 + x", lambda x: x * x, lambda x: 1 + x, -3, 3, 2, 1, 1),
    ("x^3 = x", lambda x: x ** 3, lambda x: x, -2, 2, 3, 2, 0),
    ("x^4 = 5x^2 - 4", lambda x: x ** 4, lambda x: 5 * x * x - 4, -3, 3, 4, 4, 2),
]

INT_OPS_PER_GOLDEN_MUL = 4 + 3
INT_OPS_PER_GOLDEN_ADD = 2


def evaluation_seconds(samples: int, width: int, muls: int, adds: int,
                       clock_hz: float) -> float:
    """
    Time to evaluate both ledger sides for every candidate on the golden ALU.

    `width` plates evaluate concurrently, so the serial depth is the per-
    candidate op count times the number of rounds.
    """
    per_candidate = muls * INT_OPS_PER_GOLDEN_MUL + adds * INT_OPS_PER_GOLDEN_ADD
    rounds = -(-samples // width)
    return rounds * per_candidate / clock_hz


def newton_all_roots(left, right, lo, hi, starts=16, tol=1e-12):
    """Newton from several starts, deduplicated. Counts function evaluations."""
    evals = 0

    def f(x):
        nonlocal evals
        evals += 1
        return left(x) - right(x)

    roots = []
    for g in np.linspace(lo, hi, starts):
        x = float(g)
        for _ in range(80):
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


def measure_cpu(left, right, lo, hi, repeats=200):
    """Wall-clock a full Newton solve on this machine."""
    roots, evals = newton_all_roots(left, right, lo, hi)
    t0 = time.perf_counter()
    for _ in range(repeats):
        newton_all_roots(left, right, lo, hi)
    seconds = (time.perf_counter() - t0) / repeats
    return roots, evals, seconds


def dollars(seconds: float, watts: float, capital: float) -> dict:
    energy_kwh = watts * seconds / 3.6e6
    energy_cost = energy_kwh * TARIFF_USD_PER_KWH
    lifetime_seconds = LIFETIME_YEARS * 365.25 * 24 * 3600 * UTILISATION
    answers_in_lifetime = lifetime_seconds / seconds if seconds > 0 else np.inf
    capital_cost = capital / answers_in_lifetime if answers_in_lifetime else 0.0
    return {"energy_j": watts * seconds,
            "energy_cost": energy_cost,
            "capital_cost": capital_cost,
            "total": energy_cost + capital_cost}


def main() -> None:
    samples = 4000
    topology = "radial depth 2"
    emu = E.Emulator(topology=topology)
    band_name = "moderate"
    band = CM.BANDS[band_name]
    die = CM.Die(CM.DIE_BUDGETS["mid (50 B)"], band, CM.Tower(12))
    chips = 1
    econ = CM.economics(die, chips)

    print("=" * 92)
    print("COST PER ANSWER — find every balance in an interval")
    print("=" * 92)
    print(f"  lattice : {topology}, width {emu.width} plates, {band_name} band, "
          f"{chips} chip  (${econ['silicon_cost_usd']:,.0f}, "
          f"{econ['watts']:,.0f} W)")
    print(f"  cpu     : {CPU_NAME}, {CPU_TDP_WATTS:.0f} W nameplate, "
          f"${CPU_PRICE_USD:,.0f}")
    print(f"  tariff  : ${TARIFF_USD_PER_KWH}/kWh, capital over "
          f"{LIFETIME_YEARS:.0f} y at {UTILISATION*100:.0f}% utilisation")
    print()

    header = (f"  {'ledger':<16}{'machine':<10}{'roots':>6}{'time':>12}"
              f"{'energy':>12}{'$/answer':>13}{'answers/$':>13}")
    print(header)
    print("  " + "-" * (len(header) - 2))

    for name, left, right, lo, hi, expect, muls, adds in PROBLEMS:
        roots_l, st = emu.sweep(left, right, lo, hi, samples)
        t_prop = st.simulated_seconds(band.clock_hz)
        t_eval = evaluation_seconds(samples, emu.width, muls, adds,
                                    band.clock_hz)
        t_lat = t_prop + t_eval
        d_lat = dollars(t_lat, econ["watts"], econ["silicon_cost_usd"])

        roots_c, _evals, t_cpu = measure_cpu(left, right, lo, hi)
        d_cpu = dollars(t_cpu, CPU_TDP_WATTS, CPU_PRICE_USD)

        print(f"  {name:<16}{'  (evaluate)':<10}{'':>6}"
              f"{t_eval*1e6:>10.2f}us{'':>12}{'':>13}   golden ALU, "
              f"{muls} mul + {adds} add per candidate")
        for tag, nroots, t, d in (("lattice", len(roots_l), t_lat, d_lat),
                                  ("cpu", len(roots_c), t_cpu, d_cpu)):
            miss = "" if nroots == expect else "  <- missed roots"
            print(f"  {'':<16}{tag:<10}{nroots:>6}"
                  f"{t*1e6:>10.2f}us{d['energy_j']*1e6:>10.2f}uJ"
                  f"{d['total']:>13.2e}{1/d['total']:>13.3g}{miss}")
        print()

    print("=" * 92)
    print("READ THIS BEFORE QUOTING ANY OF IT")
    print("=" * 92)
    print(f"""
  CPU time is MEASURED on this machine. CPU power is nameplate, not measured.
  Lattice time is ESTIMATE: the round count is exact geometry, the clock is an
  unverified band parameter. Lattice power is ESTIMATE from band joules-per-op.

  The two do not return the same thing. The lattice returns every balance in the
  interval at the sweep's resolution and cannot miss one it samples; Newton
  returns machine precision but needs starting guesses and can miss roots — the
  'missed roots' marker above is real, not hypothetical.

  Capital amortisation assumes {LIFETIME_YEARS:.0f} years at
  {UTILISATION*100:.0f}% utilisation on a single workload, which flatters
  whichever machine is faster. Treat the dollar column as a shape, not a price.
""")


if __name__ == "__main__":
    main()


# ------------------- deterministic comparison (assertable) ------------------- #
#
# Wall clock on this machine varies ~16% run to run, so any test asserting on it
# is either too loose to mean anything or tight enough to flake. Underneath it
# sit quantities that are exact and reproducible: operation COUNTS.
#
# So: count operations deterministically, derive time analytically from stated
# per-operation costs, and measure the calibration constant separately with its
# variance reported rather than hidden inside a timing assertion.
#
# This is closer to how pre-silicon performance work is actually done — the
# model produces counts, and a separate characterisation supplies the constants.

CPU_FLOPS_PER_EVAL = 6      # polynomial eval + subtract, order of magnitude
CPU_IPC = 4.0               # sustained instructions per cycle, superscalar
CPU_CLOCK_HZ = 3.9e9        # 5600G boost


def lattice_ops(samples: int, width: int, muls: int, adds: int,
                hops: int = HOPS) -> dict:
    """Exact operation counts for one sweep. No timing, no measurement."""
    rounds = -(-samples // width)
    eval_ops = rounds * (muls * INT_OPS_PER_GOLDEN_MUL
                         + adds * INT_OPS_PER_GOLDEN_ADD)
    propagate_steps = rounds * hops
    return {
        "rounds": rounds,
        "propagate_steps": propagate_steps,
        "eval_int_ops": eval_ops,
        "serial_steps": propagate_steps + eval_ops,
        "node_updates": rounds * width * 120 * hops,
    }


def cpu_ops(left, right, lo, hi, starts: int = 16) -> dict:
    """Exact evaluation counts for the Newton baseline."""
    roots, evals = newton_all_roots(left, right, lo, hi, starts=starts)
    return {"roots": len(roots), "evals": evals,
            "flops": evals * CPU_FLOPS_PER_EVAL,
            "cycles": evals * CPU_FLOPS_PER_EVAL / CPU_IPC}


def analytic_compare(left, right, lo, hi, samples: int, width: int,
                     muls: int, adds: int, clock_hz: float) -> dict:
    """
    Fully deterministic comparison: same inputs always give the same numbers.

    Timing is derived from counts times stated constants, so it can be asserted
    on. The constants are assumptions and are named as such.
    """
    lat = lattice_ops(samples, width, muls, adds)
    cpu = cpu_ops(left, right, lo, hi)
    lat_seconds = lat["serial_steps"] / clock_hz
    cpu_seconds = cpu["cycles"] / CPU_CLOCK_HZ
    return {
        "lattice": lat, "cpu": cpu,
        "lattice_seconds": lat_seconds,
        "cpu_seconds": cpu_seconds,
        "speedup": cpu_seconds / lat_seconds if lat_seconds else float("inf"),
        "evaluation_bound": lat["eval_int_ops"] > lat["propagate_steps"],
    }


def calibrate_cpu(left, right, lo, hi, trials: int = 9,
                  repeats: int = 40) -> dict:
    """
    Measure seconds-per-evaluation, and REPORT the spread instead of burying it.

    Use min-of-N as the point estimate (standard practice: the minimum is the
    least contaminated by scheduling noise), and carry the spread alongside so a
    reader can see how much to trust it.
    """
    _roots, evals = newton_all_roots(left, right, lo, hi)
    times = []
    for _ in range(trials):
        t0 = time.perf_counter()
        for _ in range(repeats):
            newton_all_roots(left, right, lo, hi)
        times.append((time.perf_counter() - t0) / repeats)
    arr = np.array(times)
    return {
        "evals": evals,
        "seconds_min": float(arr.min()),
        "seconds_mean": float(arr.mean()),
        "seconds_std": float(arr.std()),
        "spread_pct": float(100 * (arr.max() - arr.min()) / arr.mean()),
        "seconds_per_eval": float(arr.min() / evals),
    }
