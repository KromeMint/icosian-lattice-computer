#!/usr/bin/env python3
"""tg_amplitudes_cost.py -- WORK-ORDER ITEM 4. A/B: ELABORATION LITERAL OR RUNTIME?

The item as written: *"A/B amplitudes: elaboration literal or runtime? cost unmeasured either
way."* ⛔ BEFORE COSTING A CHOICE, CHECK WHETHER THE CHOICE EXISTS. I have now been caught five
times writing a gate that asserts the shape I expected, so the first question here is whether
A and B need to exist separately AT ALL.

    A = (1+s)/2,  B = (1-s)/2,  s = sqrt(1-e^2)
    A C^k + B C^-k = (1/2)[ (C^k + C^-k) + s (C^k - C^-k) ]

⇒⇒ THE SUM OF THE ARMS CARRIES NO COEFFICIENT, AND ALL OF THE ECCENTRICITY SITS ON s TIMES THE
   DIFFERENCE OF THE ARMS. So there is ONE constant, not two, and it multiplies ONE arm.
   The up/down pair is already in the machine (the down arm is the same module with conjugated
   literals, 0 extra cost), so the SUM and the DIFFERENCE are an add and a subtract -- FREE.

⚑ AND THE AMPLITUDES SATISFY AN EXACT QUADRATIC:  A + B = 1,  A - B = s,  A*B = e^2/4.
  So A and B are the roots of  x^2 - x + e^2/4 = 0 -- they are not independent data at all, they
  are two readings of one number.

⛔ WHY THIS IS A QUANTISATION ARGUMENT AND NOT JUST TIDINESS: for small e, B ~ e^2/4 is TINY
  (at e = 0.001, B ~ 2.5e-07). Stored as a fixed-point at the same scale as A ~ 1, B LOSES
  ALMOST ALL ITS SIGNIFICANT BITS. The s-form never forms B, so it never pays that. THAT IS
  MEASURED BELOW, TWO-SIDED -- the s-form is allowed to lose.

⛔ GATES, each asked the way I failed to ask five times: WHAT READING WOULD MAKE THIS FIRE, AND
  IS THAT THE DEFECT I CARE ABOUT?
  A1 the decomposition identity -- fires if the algebra is wrong. (the defect: a false rewrite)
  A2 A+B=1, A-B=s, A*B=e^2/4 -- fires if I have misremembered the amplitudes.
  A3 ZERO control e=0 -> s=1 -> reduces to C^k exactly -- fires if the limit is wrong.
  A4 accuracy at EQUAL TOTAL BIT BUDGET -- fires EITHER WAY. If the (A,B) form wins I say so.
  A5 shift-add cost of the constant multiply, by canonical signed-digit weight -- fires either
     way. This is the real cost of "a constant is free as a literal": not zero, but NAF weight.
"""
import math, sys

FAILED = []
def check(label, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"   {detail}" if detail else ""))
    if not ok:
        FAILED.append(label)
    return ok

PHI = (1.0 + math.sqrt(5.0)) / 2.0
A_KM = 7000.0


def amps(e):
    s = math.sqrt(1.0 - e * e)
    return 0.5 * (1.0 + s), 0.5 * (1.0 - s), s


def best_zphi(target, W):
    """best (p,q) with |p|,|q| <= 2^W for target ~ (p + q phi)/2^W. Exhaustive in q."""
    lim = 1 << W
    best, bp, bq = None, 0, 0
    for q in range(-lim, lim + 1):
        p = round(target * lim - q * PHI)
        if abs(p) > lim:
            continue
        err = abs((p + q * PHI) / lim - target)
        if best is None or err < best:
            best, bp, bq = err, p, q
    return bp, bq, best


def naf_weight(n):
    """canonical signed-digit (non-adjacent form) weight = number of shift-adds + 1."""
    n = abs(int(n))
    w = 0
    while n:
        if n & 1:
            z = 2 - (n & 3)          # +1 or -1
            n -= z
            w += 1
        n >>= 1
    return w


def main():
    print("=" * 92)
    print("ITEM 4 -- A/B AMPLITUDES. FIRST: DOES THE CHOICE EVEN EXIST?")
    print("=" * 92)

    # ---- A2: the exact relations ------------------------------------------------------
    print("\n-- A2  THE AMPLITUDES ARE TWO READINGS OF ONE NUMBER --")
    w1 = w2 = w3 = 0.0
    for e in (0.0, 1e-6, 0.001, 0.01, 0.1, 0.3, 0.6, 0.9):
        A, B, s = amps(e)
        w1 = max(w1, abs(A + B - 1.0))
        w2 = max(w2, abs((A - B) - s))
        w3 = max(w3, abs(A * B - e * e / 4.0))
    print(f"     max |A+B-1|      = {w1:.3e}")
    print(f"     max |(A-B)-s|    = {w2:.3e}")
    print(f"     max |A*B-e^2/4|  = {w3:.3e}")
    check("A+B=1, A-B=s, A*B=e^2/4  -> A,B are roots of x^2-x+e^2/4",
          max(w1, w2, w3) < 1e-15, f"worst {max(w1,w2,w3):.3e}")

    # ---- A1: the decomposition identity ----------------------------------------------
    print("\n-- A1  THE DECOMPOSITION: A C^k + B C^-k == (1/2)[(sum) + s (difference)] --")
    worst = 0.0
    n = 0
    for e in (0.0, 1e-6, 0.001, 0.01, 0.1, 0.3, 0.6, 0.9):
        A, B, s = amps(e)
        for j in range(181):
            lam = 2 * math.pi * j / 180
            up, dn = complex(math.cos(lam), math.sin(lam)), complex(math.cos(lam), -math.sin(lam))
            lhs = A * up + B * dn
            rhs = 0.5 * ((up + dn) + s * (up - dn))
            worst = max(worst, abs(lhs - rhs))
            n += 1
    check(f"identity holds at all e and all phases ({n} points)", worst < 1e-15,
          f"max |diff| = {worst:.3e}")
    print("     ⇒ ONE CONSTANT (s), MULTIPLYING ONE ARM (the difference). The sum of the")
    print("       arms carries NO coefficient, and the down arm already exists for free.")

    # ---- A3: ZERO control -------------------------------------------------------------
    print("\n-- A3  ZERO CONTROL: e = 0 -> s = 1 -> the form must collapse to C^k exactly --")
    A, B, s = amps(0.0)
    worst = 0.0
    for j in range(181):
        lam = 2 * math.pi * j / 180
        up, dn = complex(math.cos(lam), math.sin(lam)), complex(math.cos(lam), -math.sin(lam))
        worst = max(worst, abs(0.5 * ((up + dn) + s * (up - dn)) - up))
    check("e=0: (1/2)[(sum)+1*(diff)] == C^k exactly", worst == 0.0 or worst < 1e-16,
          f"max |diff| = {worst:.3e},  s = {s}, B = {B}")

    # ---- A4: accuracy at EQUAL TOTAL BIT BUDGET, two-sided ---------------------------
    print("\n-- A4  ACCURACY AT EQUAL TOTAL BIT BUDGET. TWO-SIDED: the s-form may lose. --")
    print("       (A,B) form stores TWO Z[phi] constants = 4W bits at width W.")
    print("       (s) form stores ONE = 2W bits, so at the same budget it gets width 2W.")
    print("       Position error in metres on a 7000 km orbit; eps kept exact in both so")
    print("       only the amplitude representation is being compared.")
    print(f"\n     {'e':>7} {'W':>4} {'(A,B) err m':>14} {'s @2W err m':>14} {'winner':>10}"
          f" {'ratio':>10}")
    wins_s = wins_ab = 0
    for e in (0.001, 0.01, 0.1, 0.3):
        for W in (8, 12):
            A, B, s = amps(e)
            pA, qA, _ = best_zphi(A, W)
            pB, qB, _ = best_zphi(B, W)
            Aq = (pA + qA * PHI) / (1 << W)
            Bq = (pB + qB * PHI) / (1 << W)
            ps, qs, _ = best_zphi(s, 2 * W)
            sq = (ps + qs * PHI) / (1 << (2 * W))
            eab = esf = 0.0
            for j in range(361):
                lam = 2 * math.pi * j / 360
                up = complex(math.cos(lam), math.sin(lam))
                dn = complex(math.cos(lam), -math.sin(lam))
                exact = A * up + B * dn
                eab = max(eab, abs((Aq * up + Bq * dn) - exact))
                esf = max(esf, abs(0.5 * ((up + dn) + sq * (up - dn)) - exact))
            eab *= A_KM * 1000.0
            esf *= A_KM * 1000.0
            win = "s-form" if esf < eab else "(A,B)"
            if esf < eab:
                wins_s += 1
            else:
                wins_ab += 1
            rat = eab / esf if esf > 0 else float('inf')
            print(f"     {e:>7.3f} {W:>4} {eab:>14.6e} {esf:>14.6e} {win:>10} {rat:>10.1f}x")
    print(f"\n     s-form won {wins_s} of {wins_s+wins_ab} cases")
    check("the s-form is at least as accurate at equal budget", wins_s >= wins_ab,
          f"s-form {wins_s}, (A,B) {wins_ab}")

    # and the same-width comparison, which is the honest "half the bits" statement
    print("\n     AND AT THE SAME WIDTH (so the s-form uses HALF the bits):")
    print(f"     {'e':>7} {'W':>4} {'(A,B) err m':>14} {'s @W err m':>14} {'bits A,B':>9}"
          f" {'bits s':>7}")
    for e in (0.001, 0.01, 0.1):
        W = 12
        A, B, s = amps(e)
        pA, qA, _ = best_zphi(A, W)
        pB, qB, _ = best_zphi(B, W)
        Aq = (pA + qA * PHI) / (1 << W)
        Bq = (pB + qB * PHI) / (1 << W)
        ps, qs, _ = best_zphi(s, W)
        sq = (ps + qs * PHI) / (1 << W)
        eab = esf = 0.0
        for j in range(361):
            lam = 2 * math.pi * j / 360
            up = complex(math.cos(lam), math.sin(lam))
            dn = complex(math.cos(lam), -math.sin(lam))
            exact = A * up + B * dn
            eab = max(eab, abs((Aq * up + Bq * dn) - exact))
            esf = max(esf, abs(0.5 * ((up + dn) + sq * (up - dn)) - exact))
        print(f"     {e:>7.3f} {W:>4} {eab*A_KM*1000:>14.6e} {esf*A_KM*1000:>14.6e}"
              f" {4*W:>9} {2*W:>7}")

    # ---- A5: the real cost of a literal -- SHIFT-ADD WEIGHT --------------------------
    print("\n-- A5  WHAT A LITERAL ACTUALLY COSTS: canonical signed-digit (NAF) weight. --")
    print("       *A constant is free ONLY as a literal* -- but a literal multiply is a")
    print("       shift-add network, and its size is the NAF weight. NOT zero. MEASURED.")
    print(f"\n     {'e':>7} {'W':>4} {'NAF(A)':>7} {'NAF(B)':>7} {'(A,B) tot':>10}"
          f" {'NAF(s)':>7} {'s tot':>7} {'saving':>8}")
    tot_ab = tot_s = 0
    for e in (0.001, 0.01, 0.1, 0.3):
        W = 12
        A, B, s = amps(e)
        pA, qA, _ = best_zphi(A, W)
        pB, qB, _ = best_zphi(B, W)
        ps, qs, _ = best_zphi(s, W)
        nab = naf_weight(pA) + naf_weight(qA) + naf_weight(pB) + naf_weight(qB)
        ns = naf_weight(ps) + naf_weight(qs)
        tot_ab += nab
        tot_s += ns
        print(f"     {e:>7.3f} {W:>4} {naf_weight(pA)+naf_weight(qA):>7}"
              f" {naf_weight(pB)+naf_weight(qB):>7} {nab:>10} {ns:>7} {ns:>7}"
              f" {nab/ns:>7.2f}x")
    print(f"\n     totals over the four eccentricities : (A,B) {tot_ab} shift-adds,"
          f" s-form {tot_s}  -> {tot_ab/tot_s:.2f}x")
    check("the s-form needs fewer shift-adds than the (A,B) form", tot_s < tot_ab,
          f"{tot_s} vs {tot_ab}")

    # ---- the answer to the item as posed ---------------------------------------------
    print("\n-- THE ANSWER TO ITEM 4 AS POSED --")
    print("     ELABORATION LITERAL : s becomes a shift-add network of NAF weight ~"
          f"{tot_s//4} at W=12,")
    print("       0 DSP, 0 FF, and the eccentricity is BAKED IN -- one netlist per orbit.")
    print("     RUNTIME            : s = sqrt(1-e^2) is ONE value in ONE register. The pair")
    print("       form then needs ONE general multiply. The sqrt is computed ONCE PER ORBIT,")
    print("       not per tick, so it is NOT a runtime transcendental in the sense the")
    print("       work order forbids (that prohibition is about a per-state solve).")
    print("     ⇒ RECOMMENDATION: RUNTIME s IN A REGISTER. One register, one multiply, and")
    print("       the engine stays general across eccentricity. The elaboration literal buys")
    print("       only the NAF network and costs generality, which is the whole point of a")
    print("       propagator.")
    print("     ⛔ NOT MEASURED: the LUT/FF of either option. There is no RTL for the pair")
    print("       form, so both costs remain HOST arithmetic counts, not hardware numbers.")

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
