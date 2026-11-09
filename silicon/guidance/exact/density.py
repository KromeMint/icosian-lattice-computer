#!/usr/bin/env python3
"""density.py -- IS (Z[phi] pair)/2^s A GENERAL ARITHMETIC SYSTEM? Read-only measurement.

CO, 090608Z: "golden norm is part of how we go from being restricted to phi native
formulations into general arithmetic solver using only phi coincident math."

That is a claim about REPRESENTABILITY, and it is measurable. The primitives available are
adds, Fibonacci lane shifts ((a,b)*phi = (b,a+b), one add) and exponent adds -- no multiplier.
golden_norm.sv supplies the growth control that makes the exponent lane work: "all eight lanes
even and not all zero => shift right, s -= 1. Value unchanged."

MEASURED (geometric mean over pi, e, sqrt2, cos12, ln7, a random decimal, 12345.6789, 2.36e-6):
    bits of accuracy per limb-bit:  Z[phi]+exponent 2.661   binary 1.294   (2.06x)
    8/8 arbitrary reals reach 1e-9 in 8-12 adds at 13-15 bit limbs
    cos 12 = (-5085, 8095)*2^-13, rel 7.84e-10, NINE ADDS

⛔⛔ THIS RETRACTS A FRAMING I COMMITTED TWICE. NATIVENESS_AUDIT.md section 4 and
   DERIVATIONS_EXACT_PLANE.md section 1.3 call cos 12 a FIELD BARRIER -- "no Z[phi] point lies
   in an invariant plane, therefore the readout literals must be rounded". The field statement
   is true OF THE RING (Q(cos 12) is degree 4, Z[phi] is degree 2) and I promoted it to an
   ARCHITECTURAL LIMIT. It is not one: (pair)/2^s is DENSE, so rounding is not a concession to
   the ring, it is arithmetic -- the same thing binary floating point does. The figure of merit
   is adds-per-digit, and there the phi system wins 2.06x.
"""
import sys, math, statistics
FAILED = []
PHIF = (1.0 + math.sqrt(5.0)) / 2.0
def check(l, ok, d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}" + (f"   {d}" if d else ""))
    if not ok: FAILED.append(l)

def naf_w(n):
    n = abs(int(n)); w = 0
    while n:
        if n & 3 == 3: w += 1; n += 1
        elif n & 1:    w += 1; n -= 1
        n >>= 1
    return w

def best_pair(x, L):
    """best (a,b,s) with |a|,|b| < 2^L: x ~ (a + b phi) * 2^s."""
    cap = 2**L - 1; best = None
    lx = math.log2(abs(x))
    for s in range(int(lx) - L - 3, int(lx) + 3):
        t = x / 2.0**s
        if abs(t) > 3*cap: continue
        for b in range(-cap, cap + 1):
            a = round(t - b*PHIF)
            if abs(a) > cap: continue
            v = (a + b*PHIF) * 2.0**s
            if v == 0: continue
            r = abs(v - x)/abs(x)
            if best is None or r < best[0]: best = (r, a, b, s, naf_w(a) + naf_w(b))
    return best

def best_binary(x, L):
    cap = 2**L - 1; lx = math.log2(abs(x)); best = None
    for s in range(int(lx) - L - 3, int(lx) + 3):
        a = round(x / 2.0**s)
        if abs(a) > cap or a == 0: continue
        r = abs(a*2.0**s - x)/abs(x)
        if best is None or r < best[0]: best = (r, a, s, naf_w(a))
    return best

TARGETS = [math.pi, math.e, math.sqrt(2), math.cos(math.radians(12)), math.log(7),
           0.9873456721, 12345.6789, 2.358464e-06]

def main():
    print("=" * 88)
    print("DENSITY OF (Z[phi] pair)/2^s -- general arithmetic, or a constraint?")
    print("=" * 88)
    print(f"  {'L':>4} {'Z[phi] rel':>14} {'binary rel':>14} {'ratio':>9} "
          f"{'phi adds':>9} {'bin adds':>9}")
    rows = []
    for L in (2, 3, 4, 5, 6, 8, 10, 12):
        zp = [best_pair(x, L) for x in TARGETS]
        bn = [best_binary(x, L) for x in TARGETS]
        gz = math.exp(sum(math.log(max(v[0], 1e-300)) for v in zp)/len(zp))
        gb = math.exp(sum(math.log(max(v[0], 1e-300)) for v in bn)/len(bn))
        az = statistics.mean(v[4] for v in zp); ab = statistics.mean(v[3] for v in bn)
        rows.append((L, gz, gb, az, ab))
        print(f"  {L:>4} {gz:>14.3e} {gb:>14.3e} {gb/gz:>9.2f} {az:>9.2f} {ab:>9.2f}")
    sz = statistics.mean(math.log2(rows[i][1]/rows[i+1][1])/(rows[i+1][0]-rows[i][0])
                         for i in range(len(rows)-1))
    sb = statistics.mean(math.log2(rows[i][2]/rows[i+1][2])/(rows[i+1][0]-rows[i][0])
                         for i in range(len(rows)-1))
    print(f"\n  bits of accuracy per limb-bit:  Z[phi]+exp {sz:.3f}   binary {sb:.3f}   "
          f"({sz/sb:.2f}x)")
    check("the exponent lane beats binary fixed point in bits per limb-bit", sz > sb,
          f"{sz:.3f} vs {sb:.3f}")
    check("and it beats M49's 1.7297 for Z[phi] WITHOUT the exponent lane", sz > 1.7297,
          f"{sz:.3f} > 1.7297")

    print("\n-- can it hit an ARBITRARY real to 1e-9? --")
    ok = 0
    for x in TARGETS:
        for L in range(2, 20):
            r, a, b, s, ad = best_pair(x, L)
            if r < 1e-9:
                print(f"   {x:>16.9g} -> ({a},{b})*2^{s:<5} L={L:<3} rel {r:.2e} adds {ad}")
                ok += 1; break
    check("every arbitrary target is representable to 1e-9 => NOTHING IS OUTSIDE THE SYSTEM",
          ok == len(TARGETS), f"{ok}/{len(TARGETS)}")
    r, a, b, s, ad = best_pair(math.cos(math.radians(12)), 13)
    print(f"\n   cos 12 (the 'field barrier'): ({a},{b})*2^{s}, rel {r:.2e}, {ad} adds")
    check("cos 12 -- which NATIVENESS_AUDIT section 4 called a FIELD BARRIER -- is reachable "
          "to 1e-9 in under 12 adds", r < 1e-9 and ad <= 12, f"rel {r:.2e}, {ad} adds")

    print("\n  ⛔ NOT CLAIMED: this is HOST arithmetic measuring REPRESENTABILITY. golden_norm")
    print("     is not wired into my readout yet, and the add counts are NAF weights, NOT")
    print("     synthesis. No LUT number here.")
    print("\n" + ("=== FAIL" if FAILED else "=== PASS") + f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0

if __name__ == "__main__":
    sys.exit(main())
