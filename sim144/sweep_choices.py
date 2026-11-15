#!/usr/bin/env python3
"""Sweep the architecture's CHOICE POINTS and score them structurally -- no synthesis required.

WHY THIS EXISTS. The CO's framing at the top of this watch: much of the architecture is forced, but a
few points invite choice, and "the chance that we are working on the best choice solution is probably
well below 50% and maybe less than 5%." P(best) is the wrong target -- in a space this size nobody lands
on best. P(DOMINATED) -- is there a visibly better option we are simply not taking -- is testable, and
cheap, because every score below is a permutation computation in exact integers.

The blocker was that the choices are hard-coded literals: SEAM appears verbatim in 5+ files, rom_tick.hex
has 37 consumers, NP is set at module level. This file makes them arguments.

SCORES (all cheap, all structural -- no Vivado):
  order(F)            the machine's period = 30*NP/gcd(6,NP) when the seam is the shipped kind
  cycles(F)           one injection port can fill exactly ONE cycle -> ports needed for full write
  tap_reach           backward-reachable fraction from a tap set (what the readout can ever see)
  port_reach          forward-reachable fraction from a port set (what an injection can ever fill)
  fold_exact          does F^(order/2) act as the node antipode on every slot
  seam_antipodal      is the seam closed under n -> 119-n (the shipped one is: 6 antipodal pairs)
  loops_touched       how many of the 4 tick-loops the taps/ports reach

USAGE
  python3 sweep_choices.py                 # score the shipped configuration
  python3 sweep_choices.py --sweep-seam 200  # sample alternative seam sets, rank them
"""
from __future__ import annotations

import argparse
import math
import os
import random
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
IFC = os.path.join(HERE, "..", "silicon", "coresident", "interferometer")

SHIPPED_SEAM = [0, 13, 32, 55, 57, 58, 61, 62, 64, 87, 106, 119]
SHIPPED_TAPS = [45, 74, 47, 72, 49, 70, 52, 67]          # one antipodal Re=0 pair per loop
SHIPPED_PORTS_BY_LOOP = True                              # phase 0 of each loop


def load_tick(name="rom_tick.hex"):
    v = [int(x, 16) for x in open(os.path.join(IFC, name)) if x.strip()]
    assert sorted(v) == list(range(120)), f"{name} is not a permutation of 120"
    return v


def load_neg():
    return [int(x, 16) for x in open(os.path.join(IFC, "rom_neg.hex")) if x.strip()]


def loops_of(C):
    seen, out = [False] * 120, []
    for s in range(120):
        if seen[s]:
            continue
        c = [s]
        seen[s] = True
        j = C[s]
        while j != s:
            c.append(j)
            seen[j] = True
            j = C[j]
        out.append(c)
    return out


def build_F(C, seam, NP):
    S = set(seam)
    return [((p + (1 if m in S else 0)) % NP) * 120 + C[m]
            for p in range(NP) for m in range(120)]


def cycles_of(P):
    n = len(P)
    seen = [False] * n
    out = []
    for s in range(n):
        if seen[s]:
            continue
        c = [s]
        seen[s] = True
        j = P[s]
        while j != s:
            c.append(j)
            seen[j] = True
            j = P[j]
        out.append(c)
    return out


def reach(P, starts, backward=False):
    n = len(P)
    if backward:
        Q = [0] * n
        for x in range(n):
            Q[P[x]] = x
        P = Q
    seen = set(starts)
    fr = set(starts)
    while fr:
        nx = {P[x] for x in fr} - seen
        if not nx:
            break
        seen |= nx
        fr = nx
    return seen


def score(C, seam, NP, taps, neg, verbose=False):
    F = build_F(C, seam, NP)
    N = NP * 120
    cyc = cycles_of(F)
    sizes = Counter(len(c) for c in cyc)
    order = 1
    for k in sizes:
        order = order * k // math.gcd(order, k)
    L = {n: i for i, c in enumerate(loops_of(C)) for n in c}

    tap_slots = [p * 120 + t for p in range(NP) for t in taps]
    tr = reach(F, tap_slots, backward=True)
    ports = [c[0] for c in loops_of(C)]
    port_slots = [0 * 120 + q for q in ports]
    pr = reach(F, port_slots, backward=False)

    # the FOLD is the TICK's half-period (C has order 30), not F's. F^270 is a different object.
    # ⛔ I first wrote order//2 here and the score came back 0.0, contradicting a verified
    #    12,960/12,960 -- the instrument was wrong, not the machine.
    Fh = list(range(N))
    for _ in range(15):
        Fh = [F[x] for x in Fh]
    fold_exact = sum(1 for p in range(NP) for m in range(120)
                     if divmod(Fh[p * 120 + m], 120)[1] == neg[m])

    seam_anti = all(neg[m] in set(seam) for m in seam)
    res = {
        "NP": NP, "order": order, "cycles": len(cyc), "cycle_sizes": dict(sorted(sizes.items())),
        "ports_for_full_write": len(cyc),
        "tap_reach": len(tr) / N, "port_reach": len(pr) / N,
        "fold_exact": fold_exact / N, "seam_antipodal": seam_anti,
        "tap_loops": len({L[t] for t in taps}),
    }
    if verbose:
        for k, v in res.items():
            print(f"    {k:<22} {v}")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--np", type=int, default=108)
    ap.add_argument("--sweep-seam", type=int, default=0,
                    help="sample N alternative 12-node seam sets and rank them")
    args = ap.parse_args()

    C = load_tick()
    neg = load_neg()

    print("=" * 74)
    print("CHOICE-POINT SWEEP -- scoring structurally, in exact integers, no synthesis")
    print("=" * 74)
    print(f"\n  SHIPPED configuration (NP={args.np}, shipped seam, Re=0 antipodal taps):")
    base = score(C, SHIPPED_SEAM, args.np, SHIPPED_TAPS, neg, verbose=True)

    if args.sweep_seam:
        print(f"\n  SWEEPING {args.sweep_seam} alternative seam sets of 12 nodes...")
        rng = random.Random(17)
        rows = []
        # the shipped seam is 6 antipodal pairs; sample both antipodal and arbitrary sets
        for i in range(args.sweep_seam):
            if i % 2 == 0:   # antipodal-closed candidate
                pairs = rng.sample(range(60), 6)
                cand = sorted({p for q in pairs for p in (q, neg[q])})
                if len(cand) != 12:
                    continue
            else:            # arbitrary candidate
                cand = sorted(rng.sample(range(120), 12))
            try:
                s = score(C, cand, args.np, SHIPPED_TAPS, neg)
            except AssertionError:
                continue
            rows.append((s, cand))
        print(f"  scored {len(rows)} candidates\n")
        print(f"  {'order':>6} {'cycles':>7} {'tapreach':>9} {'foldexact':>10} {'anti':>5}  how many beat shipped?")
        better = [r for r in rows
                  if r[0]["cycles"] < base["cycles"] and r[0]["fold_exact"] >= base["fold_exact"]]
        print(f"  shipped: order {base['order']}, cycles {base['cycles']}, "
              f"tap_reach {base['tap_reach']:.3f}, fold_exact {base['fold_exact']:.3f}, "
              f"antipodal {base['seam_antipodal']}")
        uniq = Counter((r[0]["order"], r[0]["cycles"], round(r[0]["fold_exact"], 3),
                        r[0]["seam_antipodal"]) for r in rows)
        for (o, cy, fe, an), n in sorted(uniq.items())[:12]:
            mark = "  <- SHIPPED" if (o, cy, fe, an) == (base["order"], base["cycles"],
                                                         round(base["fold_exact"], 3),
                                                         base["seam_antipodal"]) else ""
            print(f"  {o:>6} {cy:>7} {'':>9} {fe:>10.3f} {str(an):>5}   x{n}{mark}")
        print(f"\n  candidates DOMINATING shipped (fewer cycles AND fold at least as exact): {len(better)}")
        if not better:
            print("  ⇒ NOT DOMINATED on these scores. The shipped seam is not visibly improvable here.")
        else:
            print(f"  ⇒ DOMINATED. Example: {better[0][1]}")


if __name__ == "__main__":
    main()
