#!/usr/bin/env python3
"""phase_ring.py -- WHICH PHASES OF THE 30-GRID LIE IN Z[phi]? Read-only. 090309Z NOV 26.

RESULT: exactly the multiples of 36 deg (the 5-fold grid, from g5) UNION the multiples of
60 deg (the 3-fold grid, from g6). The tick's own 12-deg grid -- the lcm structure of the
two-sided map -- is NOT Z[phi]-rational: cos 12 has degree 4 over Q, Z[phi] has degree 2.
⇒ EACH GENERATOR ALONE IS NATIVE; THEIR COMPOSITION'S PLANES ARE NOT.
"""
import sys, math
from itertools import product
PHIF = (1 + math.sqrt(5)) / 2
FAILED = []
def check(l, ok, d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}" + (f"   {d}" if d else ""))
    if not ok: FAILED.append(l)

def in_half_zphi(x, rng=6, tol=1e-13):
    """is x == (a + b phi)/2 for small integers a,b?"""
    best = None
    for b in range(-rng, rng + 1):
        a = round(2 * x - b * PHIF)
        r = abs(x - (a + b * PHIF) / 2.0)
        if best is None or r < best[0]: best = (r, a, b)
    return best[0] < tol, best

def min_degree(x, maxdeg=6, crange=8):
    for d in range(1, maxdeg + 1):
        for lead in (1, 2, 4, 8, 16):
            for c in product(range(-crange, crange + 1), repeat=d):
                v = lead * x ** d + sum(c[i] * x ** (d - 1 - i) for i in range(d))
                if abs(v) < 1e-11: return d
    return None

def main():
    print("=" * 88)
    print("WHICH PHASES OF THE TICK'S 30-GRID LIE IN THE CARRIER'S OWN RING?")
    print("=" * 88)
    print(f"  {'k':>3} {'deg':>6} {'cos':>16} {'(a+b phi)/2':>18} {'residual':>11} {'in ring':>8}")
    inring = []
    for k in range(16):
        th = k * 12.0; c = math.cos(math.radians(th))
        ok, (r, a, b) = in_half_zphi(c)
        if ok: inring.append(k)
        print(f"  {k:>3} {th:>6.0f} {c:>16.12f} {f'({a}+{b}phi)/2':>18} {r:>11.2e} "
              f"{('YES' if ok else 'no'):>8}")
    angs = [k * 12 for k in inring]
    print(f"\n  Z[phi]-rational phases: {angs} deg")
    five = [a for a in angs if a % 36 == 0]
    three = [a for a in angs if a % 60 == 0]
    print(f"    multiples of 36 (g5's 5-fold grid): {five}")
    print(f"    multiples of 60 (g6's 3-fold grid): {three}")
    print(f"    their union = {sorted(set(five) | set(three))}")
    check("the Z[phi]-rational phases are EXACTLY the 36-deg grid UNION the 60-deg grid",
          sorted(set(five) | set(three)) == angs, f"{angs}")
    check("12 deg itself is NOT in the ring", 1 not in inring)
    print("\n-- the field-theory reason --")
    for nm, x in (("cos 36", math.cos(math.radians(36))),
                  ("cos 72", math.cos(math.radians(72))),
                  ("cos 60", 0.5),
                  ("cos 12", math.cos(math.radians(12)))):
        d = min_degree(x)
        print(f"  {nm:>8} = {x:.12f}  minimal degree over Q: {d if d else '> 6'}")
    check("cos 36 and cos 72 are degree 2 (they generate Q(phi))",
          min_degree(math.cos(math.radians(36))) == 2
          and min_degree(math.cos(math.radians(72))) == 2)
    check("cos 12 is NOT degree <= 2, so Q(cos 12) strictly contains Q(phi)",
          (min_degree(math.cos(math.radians(12))) or 9) > 2)
    print("\n-- and WHAT is missing: 30 = 2 x 3 x 5, so the 3-fold part drags in sqrt(3) --")
    c72 = math.cos(math.radians(72)); s72 = math.sin(math.radians(72))
    lhs = c72 * 0.5 + s72 * math.sqrt(3) / 2
    print(f"  cos 12 = cos(72-60) = cos72*(1/2) + sin72*(sqrt3/2)")
    print(f"         = {lhs:.15f}  vs {math.cos(math.radians(12)):.15f}"
          f"   diff {abs(lhs - math.cos(math.radians(12))):.2e}")
    ok3, _ = in_half_zphi(math.sqrt(3))
    ok5, _ = in_half_zphi(s72)
    print(f"  sqrt(3) in (1/2)Z[phi]? {ok3}      sin 72 in (1/2)Z[phi]? {ok5}")
    check("the 12-deg grid needs sqrt(3), which is NOT in Z[phi]", not ok3)
    print("\n  ⇒⇒⇒ EACH GENERATOR ALONE IS NATIVE (g5's 36/72 and g6's 60/120 are in the ring).")
    print("       The TWO-SIDED composition's invariant planes sit at 84 and 204 deg, on the")
    print("       12-deg lcm grid, which is NOT. So the readout literals MUST be rounded --")
    print("       a necessity forced by the field, not an engineering shortcut.")
    print("\n" + ("=== FAIL" if FAILED else "=== PASS") + f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0

if __name__ == "__main__":
    sys.exit(main())
