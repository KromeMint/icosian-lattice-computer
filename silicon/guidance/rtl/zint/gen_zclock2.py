#!/usr/bin/env python3
"""gen_zclock2.py -- THE CLOCK ON A TWO-COMPONENT EXPONENT FRAME. 090608Z NOV 26.

CO: "why are we handing bits to a multiply in a mathematics structure, where a multiply is
already defined?" and then "can they share an exponent that is comprised of 2 added exponents?"

Both correct. v1 (gen_zclock.py) put the whole 29-bit DELTA/C dynamic range in the MANTISSA by
choosing a single binary scale 2^WT, which is WHY it needed a 30-bit literal, a 55-bit multiply,
a >>>21 realign, and three rounds of width debugging. None of that was design -- it was the bill
for putting range where range does not belong.

THE FRAME. A magnitude is  (Z[phi] pair) * 2^s * phi^m.
  log2(phi) = 0.694241913631 is IRRATIONAL => {s + m log2 phi} is DENSE in R, so {2^s phi^m}
  reaches ANY magnitude. One exponent alone is a lattice of 61.8% steps -- the coarseness the
  nativeness audit measured; the SECOND exponent removes it.
  * 2^s  is a binary shift        -- wiring, free
  * phi^m is a Fibonacci lane shift: (a,b)*phi = (b, a+b), (a,b)/phi = (b-a, a)  -- ONE ADD each
  ⇒ the exponent PAIR carries the range; the limbs stay 2-4 bits; the multiply stays in adds.

MEASURED: C = (-2,2)*2^-19 at 3.61e-04 with TWO adds; DELTA = (1,3)*2^3*phi^7 at 1.64e-04.
The clock needs 1.5e-2 relative (0.135 s of a +-9.28 s correction, against the 1016 m floor).
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PHIF = (1.0 + math.sqrt(5.0)) / 2.0
L2P = math.log2(PHIF)
STEP_DEG = 84.0

def naf_w(n):
    n = abs(int(n)); w = 0
    while n:
        if n & 3 == 3: w += 1; n += 1
        elif n & 1:    w += 1; n -= 1
        n >>= 1
    return w

def phi_up(a, b):   return (b, a + b)        # (a+b phi)*phi      -- ONE add
def phi_dn(a, b):   return (b - a, a)        # (a+b phi)/phi      -- ONE add
def zmul2(a, b, c, d):                        # the ring multiply, exact
    return (a*c + b*d, a*d + b*c + b*d)

def fit(val, cap, mmax, smin=-64, smax=64):
    """best (a,b,s,m) with |a|,|b| <= cap and |m| <= mmax, scored by ERROR then COST."""
    best = None
    for a in range(-cap, cap + 1):
        for b in range(-cap, cap + 1):
            u = a + b*PHIF
            if u == 0: continue
            for m in range(-mmax, mmax + 1):
                s = round(math.log2(abs(val)) - math.log2(abs(u)) - m*L2P)
                if not (smin <= s <= smax): continue
                v = u * (2.0**s) * (PHIF**m)
                if (v < 0) != (val < 0): continue
                r = abs(v - val) / abs(val)
                cost = naf_w(a) + naf_w(b) + abs(m)
                key = (r, cost)
                if best is None or key < best[0]: best = (key, a, b, s, m, v)
    return best

def build(a_km=7000.0, mu=398600.4418, ecc=0.01, seed_node=97, WP=10,
          cap=4, mmax=8, tol=None, floor_m=1016.0, nt=30):
    """⛔ THE TOLERANCES ARE DERIVED FROM THE ACCUMULATED REQUIREMENT, NOT PER-TERM.
       First version set tol=1.5e-2 on each fit; both passed and the END-TO-END error was
       123,758 m -- 122x the floor -- because DELTA's relative error MULTIPLIES BY k. At
       k=29 the elapsed time is 39,440 s, so 1.64e-04 of it is 16.4 s. Third time a
       per-term tolerance has failed to compose (M83, M78). Set it on the quantity that
       is actually claimed accurate."""
    from native_clock_ref import ref_series
    n = math.sqrt(mu / a_km**3)
    s_ = math.sqrt(1.0 - ecc*ecc)
    DELTA = math.radians(STEP_DEG) / n
    ts, Ys, R0, Xs = ref_series(a_km, mu, ecc, seed_node, WP)
    # ph0 is the seed's own phase in the plane basis = omega-bar
    X0, Y0 = Xs[0], Ys[0]
    ph0 = math.atan2(Y0[0] + Y0[1]*PHIF, X0[0] + X0[1]*PHIF)
    base = ecc / (n * s_ * R0)
    CX = -base * math.sin(ph0)
    CY =  base * math.cos(ph0)
    C = CY            # kept for the printouts/compat; the real pair is (CX, CY)
    vel = math.sqrt(mu / a_km)
    budget_s = (floor_m / 1e3) / vel          # seconds of along-track the floor allows
    t_max = (nt - 1) * DELTA
    tol_D = budget_s / t_max                  # DELTA's error is multiplied by k
    tol_C = budget_s / (ecc / n)              # the correction's own amplitude is e/n seconds
    # grow the search until BOTH tolerances are met -- the cap is a RESULT, not a guess
    # ⛔⛔ THE CORRECTION NEEDS **BOTH** X AND Y. The readout's (X,Y) are in the PLANE basis;
    #   sin E is in the APSE frame, rotated by ph0 = omega-bar. So
    #     e sin E = (e/(s R0)) * ( -sin(ph0) X + cos(ph0) Y )
    #   i.e. TWO literals, CX and CY, not one. v1 used raw Y and its TB PASSED 60/60 because
    #   I generated the oracle with the SAME wrong formula -- two things both wrong agreeing,
    #   the exact failure the bell's zero control exists to catch. Comparing to Kepler's
    #   closed-form time is what found it (89,150 m instead of ~0).
    fD = fC = None
    for cp, mm in ((4, 8), (8, 12), (32, 16), (128, 20), (512, 24), (2048, 28)):
        if fD is None or abs(fD[5] - DELTA)/DELTA > tol_D: fD = fit(DELTA, cp, mm)
        if fC is None or abs(fC[5] - CY)/abs(CY) > tol_C:  fC = fit(CY, cp, mm)
        if 'fX' not in dir() or fX is None or abs(fX[5] - CX)/abs(CX) > tol_C:
            fX = fit(CX, cp, mm)
        if (abs(fD[5]-DELTA)/DELTA <= tol_D and abs(fC[5]-CY)/abs(CY) <= tol_C
                and abs(fX[5]-CX)/abs(CX) <= tol_C):
            cap, mmax = cp, mm
            break
    print(f"ZC2 budget {budget_s:.6e} s over {t_max:.1f} s  =>  tol_DELTA {tol_D:.2e}, "
          f"tol_C {tol_C:.2e};  cap reached {cap}, |m| <= {mmax}")
    (_, da, db, ds, dm, vD) = fD
    (_, ca, cb, cs, cm, vC) = fC
    (_, xa, xb, xs, xm, vX) = fX
    assert abs(vD - DELTA)/DELTA <= tol_D, \
        f"DELTA fit {abs(vD-DELTA)/DELTA:.2e} exceeds the ACCUMULATED tol {tol_D:.2e}"
    assert abs(vC - C)/abs(C) <= tol_C, \
        f"C fit {abs(vC-C)/abs(C):.2e} exceeds tol {tol_C:.2e}"
    # ---- THE COMMON FRAME: put the output at the FINER scale so every alignment is a
    #      LEFT shift / phi-UP, both EXACT in integers. A right shift would truncate.
    S = min(ds, cs, xs); M = min(dm, cm, xm)
    dS, dM = ds - S, dm - M                   # DELTA needs this much lift
    cS, cM = cs - S, cm - M                   # the Y-correction needs this much lift
    xS, xM = xs - S, xm - M                   # the X-correction needs this much lift
    assert min(dS, dM, cS, cM, xS, xM) >= 0, "frame is not the finer one"
    def lift(a, b, ks, km):
        a, b = a << ks, b << ks
        for _ in range(km): a, b = phi_up(a, b)
        return a, b
    Dp = lift(da, db, dS, dM)                 # DELTA's pair, in the common frame
    return dict(n=n, s=s_, DELTA=DELTA, C=C, R0=R0, ecc=ecc, a_km=a_km, mu=mu,
                da=da, db=db, ds=ds, dm=dm, vD=vD,
                ca=ca, cb=cb, cs=cs, cm=cm, vC=vC,
                xa=xa, xb=xb, xs=xs, xm=xm, vX=vX, CX=CX, CY=CY, ph0=ph0,
                S=S, M=M, dS=dS, dM=dM, cS=cS, cM=cM, xS=xS, xM=xM, Dp=Dp,
                ts=ts, Ys=Ys, Xs=Xs, lift=lift, WP=WP)

def host_series(b):
    """the EXACT integer t pair per tick, in the common frame, plus the seconds it means."""
    out = []
    accA = accB = 0
    for k, (ya, yb) in enumerate(b["Ys"]):
        xaa, xbb = b["Xs"][k]
        ya_, yb_ = zmul2(b["ca"], b["cb"], ya, yb)      # CY * Y, the ring multiply
        xa_, xb_ = zmul2(b["xa"], b["xb"], xaa, xbb)    # CX * X
        ya_, yb_ = b["lift"](ya_, yb_, b["cS"], b["cM"])
        xa_, xb_ = b["lift"](xa_, xb_, b["xS"], b["xM"])
        pa, pb = ya_ + xa_, yb_ + xb_                   # one add: the two literals combine
        tA, tB = accA - pa, accB - pb
        secs = (tA + tB*PHIF) * (2.0**b["S"]) * (PHIF**b["M"])
        out.append((tA, tB, secs))
        accA, accB = accA + b["Dp"][0], accB + b["Dp"][1]
    return out

if __name__ == "__main__":
    b = build()
    print(f"ZC2 DELTA={b['DELTA']:.6f} -> ({b['da']},{b['db']})*2^{b['ds']}*phi^{b['dm']} "
          f"rel={abs(b['vD']-b['DELTA'])/b['DELTA']:.2e}")
    print(f"ZC2 C={b['C']:.6e} -> ({b['ca']},{b['cb']})*2^{b['cs']}*phi^{b['cm']} "
          f"rel={abs(b['vC']-b['C'])/abs(b['C']):.2e}")
    print(f"ZC2 common frame 2^{b['S']} phi^{b['M']}; DELTA lift (2^{b['dS']},phi^{b['dM']}) "
          f"-> pair {b['Dp']}; corr lift (2^{b['cS']},phi^{b['cM']})")
    print(f"ZC2 multiply limbs ({b['ca']},{b['cb']}) -> NAF adds {naf_w(b['ca'])+naf_w(b['cb'])}"
          f"; alignment phi-adds {b['cM']}")
    ser = host_series(b)
    worst = 0.0
    for k, (tA, tB, secs) in enumerate(ser):
        worst = max(worst, abs(secs - b["ts"][k]))
    vel = math.sqrt(b["mu"]/b["a_km"])
    mx = max(max(abs(x[0]), abs(x[1])) for x in ser)
    print(f"ZC2 worst |t - kepler| over 30 ticks = {worst:.6e} s = {worst*vel*1e3:.3f} m "
          f"along-track   (floor 1016 m)")
    print(f"ZC2 max |t limb| = {mx} -> {mx.bit_length()+1} bits "
          f"(v1 needed 45 bits + a 55-bit multiply)")
