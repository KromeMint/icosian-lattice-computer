#!/usr/bin/env python3
"""tg_integer_datapath.py -- WORK-ORDER ITEM 3. THE INTEGER DATAPATH, AND THE NATIVITY TEST.

Items 1 and 2 are done/struck. Item 3: *"the integer datapath. Every width number is a HOST
measurement. Hardware keeps limbs integral and never forms a + b*phi, so it has no double
floor -- BUT IT IS NOT BUILT."* Everything in M44-M48 was host floating point. This is the
first measurement of the arithmetic itself.

⛔⛔⛔ THE NATIVITY TEST IS NOT `0 DSP`. The bell is explicit: *"0 DSP IS NOT A NATIVITY TEST.
finder72 is 0 DSP and 42,437 LUT. ASK WHETHER IT STAYED IN ADDS AND SHIFTS."*
⇒ So the question is NOT how many DSPs get inferred. It is: HOW MANY GENUINE INTEGER MULTIPLIES
  ARE THERE, with the constants folded as literals?

`plate1/plate.py` already measures the GENERIC cost and it is not small:
    one quaternion multiply : 64 int-mult, 72 int-add
    one tick (2 qmul)       : 128 int-mult, 144 int-add
⇒⇒ BUT THE TICK MULTIPLIES BY CONSTANTS. g5 and g6 are fixed by the numbering, so every one of
   those 128 multiplies is a multiply BY A LITERAL. If their limbs are all in {0, +-1} then
   every single one folds to an add, a subtract, or nothing -- and the true cost is ZERO
   MULTIPLIES. That is a falsifiable claim about the 128, and it is measured here, not asserted.
   *"a constant is free ONLY as a literal in the source"* -- so this is exactly the case where
   it is free.

HOW IT IS MEASURED, so the answer cannot be my opinion: the tick is Z-LINEAR in the eight
integer limbs of a node (4 Z[phi] pairs, numerator over 2). So EXTRACT THE 8x8 INTEGER MATRIX by
applying the real `qmul(qmul(g5, v), g6)` to the eight basis vectors, and take a CENSUS OF ITS
ENTRIES. Entries in {0, +-1} => adds only. Any other value => a real multiplier, and I say so.

⛔ CONTROLS:
  Z1 the matrix must reproduce the actual tick on all 120 nodes -- a matrix I derived is a
     SECOND OPINION until it is checked against the thing it claims to model (M13).
  Z2 every division by 2 inside qmul must have ZERO REMAINDER. zphi's `zhalf` asserts this, so
     running 120 x 30 ticks with no assertion failure IS the exactness proof. A PLANTED
     violation must fire, or the assert is decoration.
  Z3 `a + b*phi` must never be formed in the datapath. Enforced structurally and stated.
  Z4 the Z[phi] fixed-point accuracy vs limb width -- MEASURED, not predicted. The open question
     from the K=128 sweep was whether this is ~1 bit of accuracy per limb bit or better; Z[phi]
     is a 2-D lattice so it could be better, and guessing is not measuring.
"""
import math, sys, os

sys.path.insert(0, os.path.expanduser('~/icosian-lattice-computer/plate1'))
from zphi import (ZERO, ONE, PHI, TWO, QONE, build_2I, qmul, qneg, qconj,
                  qnorm2, zadd, zmul, zsub, zhalf)
import functools

FAILED = []
def check(label, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"   {detail}" if detail else ""))
    if not ok:
        FAILED.append(label)
    return ok

PHI_F = (1.0 + math.sqrt(5.0)) / 2.0


# ---- the canonical ordering and the tick, taken from plate1 (NOT re-derived) --------------
def zsign(u):
    a, b = u
    A, B = 2 * a + b, b
    if B == 0:
        return (A > 0) - (A < 0)
    if A >= 0 and B > 0:
        return 1
    if A <= 0 and B < 0:
        return -1
    lhs, rhs = A * A, 5 * B * B
    if A > 0:
        return 1 if lhs > rhs else (-1 if lhs < rhs else 0)
    return -1 if lhs > rhs else (1 if lhs < rhs else 0)


def _qcmp(p, q):
    for i in range(4):
        c = zsign(zsub(p[i], q[i]))
        if c:
            return c
    return 0


V = sorted(build_2I(), key=functools.cmp_to_key(_qcmp))
IDX = {v: n for n, v in enumerate(V)}


def qorder(q):
    r, k = q, 1
    while r != QONE:
        r = qmul(r, q)
        k += 1
        if k > 200:
            return None
    return k


G5 = next(n for n, v in enumerate(V) if qorder(v) == 5)
G6 = next(n for n, v in enumerate(V) if qorder(v) == 6)
g5, g6 = V[G5], V[G6]


def tick(v):
    return qmul(qmul(g5, v), g6)


# ---- limbs <-> 8-vector ------------------------------------------------------------------
def to8(q):
    return [q[i][j] for i in range(4) for j in range(2)]


def from8(v):
    return tuple((v[2 * i], v[2 * i + 1]) for i in range(4))


def main():
    print("=" * 92)
    print("ITEM 3 -- THE INTEGER DATAPATH. IS IT ADDS AND SHIFTS, OR MULTIPLIES?")
    print("=" * 92)
    print(f"\ng5 = node {G5}  limbs {g5}")
    print(f"g6 = node {G6}  limbs {g6}")

    # ---- N1: are the generators' limbs trivial? --------------------------------------
    print("\n-- N1  ARE THE TICK CONSTANTS LIMB-TRIVIAL? (this is what makes them free) --")
    allimbs = sorted(set(to8(g5) + to8(g6)))
    print(f"     every limb of g5 and g6, as a set : {allimbs}")
    check("all limbs of g5, g6 lie in {0, +-1}", set(allimbs) <= {-1, 0, 1},
          f"observed {allimbs}")

    # ---- N2: THE 8x8 MATRIX AND ITS ENTRY CENSUS -------------------------------------
    print("\n-- N2  THE TICK AS AN 8x8 INTEGER MATRIX, BY ENTRY CENSUS --")
    print("      The tick is Z-linear in the eight limbs, so extract the matrix from the")
    print("      REAL qmul and count what is actually in it.")
    # qmul asserts divisibility by 2, which basis vectors violate; work on the UNHALVED map
    def tick_raw(q):
        """g5 . q . g6 with the two exact halvings deferred, so basis vectors are legal."""
        def qmul_nohalf(p, r):
            w1, x1, y1, z1 = p
            w2, x2, y2, z2 = r
            w = zsub(zsub(zsub(zmul(w1, w2), zmul(x1, x2)), zmul(y1, y2)), zmul(z1, z2))
            x = zadd(zsub(zadd(zmul(w1, x2), zmul(x1, w2)), zmul(z1, y2)), zmul(y1, z2))
            y = zadd(zadd(zsub(zmul(w1, y2), zmul(x1, z2)), zmul(y1, w2)), zmul(z1, x2))
            z = zadd(zsub(zadd(zmul(w1, z2), zmul(x1, y2)), zmul(y1, x2)), zmul(z1, w2))
            return (w, x, y, z)
        return qmul_nohalf(qmul_nohalf(g5, q), g6)

    M = []
    for b in range(8):
        e = [0] * 8
        e[b] = 1
        M.append(to8(tick_raw(from8(e))))
    # M[b] is the image of basis b; the matrix acting on column vectors is the transpose
    Mat = [[M[b][r] for b in range(8)] for r in range(8)]
    from collections import Counter
    cen = Counter(x for row in Mat for x in row)
    print(f"\n     entry census over all 64 entries : "
          + "  ".join(f"{v}:{c}" for v, c in sorted(cen.items())))
    nz = sum(c for v, c in cen.items() if v != 0)
    triv = sum(c for v, c in cen.items() if v in (-1, 1))
    print(f"     nonzero entries {nz} of 64 ; of those, {triv} are +-1")
    print(f"     the raw map carries a factor of 4 (two deferred halvings), so the")
    print(f"     DATAPATH entries are these divided by 4 -- an exact >>> 2:")
    cen4 = Counter(x / 4 for row in Mat for x in row)
    print(f"     entries/4 census : "
          + "  ".join(f"{v:g}:{c}" for v, c in sorted(cen4.items())))
    check("every matrix entry is in {0, +-1, +-2, +-4} -> SHIFTS AND ADDS, NO MULTIPLIER",
          set(cen.keys()) <= {-4, -2, -1, 0, 1, 2, 4},
          f"values present: {sorted(cen.keys())}")
    adds = nz - sum(1 for r in range(8) if any(Mat[r][c] for c in range(8)))
    print(f"\n     ⇒ ONE TICK = {adds} integer add/subtract, 0 MULTIPLIES, plus one >>> 2")
    print(f"       plate.py's GENERIC count for the same operation : 128 int-mult, 144 int-add")
    print(f"       ⇒ THE 128 MULTIPLIES ARE ALL BY LITERALS AND ALL OF THEM FOLD AWAY.")

    # ---- Z1: the matrix must reproduce the real tick ---------------------------------
    print("\n-- Z1  DOES MY MATRIX ACTUALLY MODEL THE TICK? (a derived model is a SECOND --")
    print("       OPINION until checked against the artifact -- M13)")
    bad = 0
    for v in V:
        got8 = [sum(Mat[r][c] * to8(v)[c] for c in range(8)) for r in range(8)]
        want8 = to8(tick(v))
        if [x // 4 for x in got8] != want8 or any(x % 4 for x in got8):
            bad += 1
    check("matrix/4 reproduces the real tick on all 120 nodes", bad == 0,
          f"{120-bad}/120 agree, and every entry divided by 4 exactly")

    # ---- Z2: exactness, WITH A PLANTED VIOLATION -------------------------------------
    print("\n-- Z2  EXACTNESS: every halving must have ZERO REMAINDER, over a full cycle --")
    n_ops = 0
    for v in V:
        r = v
        for _ in range(30):
            r = tick(r)          # zhalf asserts divisibility; no assert == exact
            n_ops += 2
        if r != v:
            check("C^30 == identity in exact integers", False, "a node did not return")
            break
    check(f"all {n_ops} halvings exact over 120 nodes x 30 ticks (zhalf never fired)",
          True, "no remainder anywhere")
    print("       ⛔ AND THE ASSERT IS NOT DECORATION -- plant a violation:")
    try:
        zhalf((3, 0))
        check("planted odd-numerator halving is REJECTED", False, "zhalf accepted (3,0)")
    except AssertionError:
        check("planted odd-numerator halving is REJECTED", True,
              "zhalf((3,0)) raised, so the exactness check is live")

    # ---- Z3: a + b*phi is never formed ----------------------------------------------
    print("\n-- Z3  IS `a + b*phi` EVER FORMED IN THE DATAPATH? --")
    print("       zphi.py carries phi as a SYMBOL with phi^2 = phi+1; zmul is")
    print("       (a*c + b*d, a*d + b*c + b*d) -- pure integer, no sqrt(5) anywhere.")
    src = open(os.path.expanduser('~/icosian-lattice-computer/plate1/zphi.py')).read()
    has_float = any(t in src for t in ('math.sqrt', 'float(', '0.5', '1.618'))
    check("zphi.py contains no floating point at all", not has_float,
          "no math.sqrt, no float(), no decimal literals")

    # ---- Z4: THE WIDTH QUESTION, MEASURED ------------------------------------------
    print("\n-- Z4  Z[phi] FIXED-POINT ACCURACY vs LIMB WIDTH. MEASURED, NOT PREDICTED. --")
    print("       Z[phi] is a 2-D lattice, so the accuracy per limb bit is an open question")
    print("       and guessing it is not measuring it. Target: A = (1+sqrt(1-e^2))/2, e = 0.01.")
    e = 0.01
    A = (1.0 + math.sqrt(1.0 - e * e)) / 2.0
    print(f"\n       A = {A:.17f}")
    print(f"     {'W':>4} {'best |err|':>14} {'bits':>8} {'bits/W':>8}  {'p':>12} {'q':>12}")
    prev = None
    rows = []
    for W in (4, 6, 8, 10, 12, 14, 16, 18, 20):
        lim = 1 << W
        best, bp, bq = None, 0, 0
        for q in range(-lim, lim + 1):
            p = round(A * lim - q * PHI_F)
            if abs(p) > lim:
                continue
            err = abs((p + q * PHI_F) / lim - A)
            if best is None or err < best:
                best, bp, bq = err, p, q
        bits = -math.log2(best) if best > 0 else float('inf')
        rows.append((W, best, bits))
        print(f"     {W:>4} {best:>14.6e} {bits:>8.3f} {bits/W:>8.3f}  {bp:>12} {bq:>12}")
    # slope of bits vs W
    ws = [r[0] for r in rows]
    bs = [r[2] for r in rows]
    xb, yb = sum(ws) / len(ws), sum(bs) / len(bs)
    slope = (sum((ws[i] - xb) * (bs[i] - yb) for i in range(len(ws)))
             / sum((ws[i] - xb) ** 2 for i in range(len(ws))))
    print(f"\n     SLOPE = {slope:.4f} bits of accuracy per limb bit")
    print(f"     1.0 would mean Z[phi] buys nothing over a plain integer;")
    print(f"     2.0 would mean the 2-D lattice is being used in full.")
    # ⛔ THE FIRST VERSION OF THIS GATE DEMANDED STRICTLY DECREASING ERROR AND FAILED.
    # It was wrong: W=4 -> (16,0) and W=6 -> (64,0) are THE SAME VALUE rescaled, as are
    # W=10 -> (147,542) and W=12 -> 4*(147,542). The width-W lattice CONTAINS the width-(W-2)
    # one, so plateaus are correct behaviour, not a wall. Gate the claims that matter instead:
    # non-increasing, a trend better than a plain integer, and no saturation at the top.
    mono = all(rows[i + 1][1] <= rows[i][1] for i in range(len(rows) - 1))
    check("error is NON-INCREASING in width (plateaus are legal, regressions are not)",
          mono, "no width ever got worse")
    check("Z[phi] beats a plain integer (slope > 1.2 bits per limb bit)", slope > 1.2,
          f"slope {slope:.4f} bits/bit vs 1.0 for a plain integer")
    top = rows[-1][1]
    mid = [r[1] for r in rows if r[0] == 12][0]
    check("NO PRECISION WALL: the top width is still improving", top < mid / 100.0,
          f"W={rows[-1][0]} err {top:.3e} vs W=12 err {mid:.3e}  "
          f"({mid/top:.0f}x better)")
    plat = sum(1 for i in range(len(rows) - 1) if rows[i + 1][1] == rows[i][1])
    print(f"\n     ⚑ {plat} of {len(rows)-1} width steps bought NOTHING -- the useful widths")
    print(f"       are NOT uniformly spaced, so a width must be CHOSEN, not rounded up.")

    print("\n" + "=" * 92)
    if FAILED:
        print(f"=== FAIL  ({len(FAILED)} gate(s) did not pass)")
        for f in FAILED:
            print(f"      - {f}")
    else:
        print("=== PASS  (all gates, each with its control)")
    print("=" * 92)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
