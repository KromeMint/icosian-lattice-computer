#!/usr/bin/env python3
"""gen_frame.py -- THE ONE-FRAME BUILD: num = 2*up + (s-1)*diff, projection on ONE shared
exponent, literals rounded as a VECTOR and scored on the END-TO-END RADIUS (M87).

Structure, and why each piece is what it is:
  * sum + diff == 2*up  EXACTLY (31/31 ticks), so the amplitude stage is 2*up plus a SMALL
    correction (s-1)*diff with s-1 = sqrt(1-e^2)-1 ~ -e^2/2. At e=0 it VANISHES.
  * the projection is LINEAR, so 2*up and (s-1)*diff are projected SEPARATELY and combined
    with one shift -- the wide fused `num` never exists. Multiplier operands 27 -> 22 bits,
    radius identical to 0.000e+00.
  * ONE shared exponent for all 8 frame components. Per-component exponents made the error
    NON-MONOTONE; per-vector direction fitting made the radius WILD. Only the whole frame at
    one scale, scored on the radius, is monotone. (M87: three wrong objectives.)
"""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "..", ".."))
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, _os.path.join(_ROOT, "plate1"))
sys.path.insert(0, _os.path.join(_ROOT, "silicon/guidance/exact"))
from zphi import qmul, qconj
from plate import V, g5, g6
from exact_plane import exact_basis
import gen_zphi_mul_t as Z
from gen_zorbit import ipar

PHIF = (1.0 + math.sqrt(5.0)) / 2.0
STEP_DEG = 84.0

def _limbs(q): return [x for c in q for x in c]
def _unlimb(v): return tuple((int(v[2*i]), int(v[2*i+1])) for i in range(4))
def zmul2(a, b, c, d): return (a*c + b*d, a*d + b*c + b*d)

def _mat(a, b):
    M = np.zeros((8, 8), dtype=np.int64)
    for j in range(8):
        vv = [0]*8; vv[j] = 2
        M[:, j] = _limbs(qmul(qmul(a, _unlimb(vv)), b))
    return M

def arms(seed_node=97, nt=30):
    MU_, MD_ = _mat(g5, g6), _mat(qconj(g5), qconj(g6))
    sv = np.array(_limbs(V[seed_node]), dtype=object)
    up, dn = [sv], [sv]
    for _ in range(nt):
        for src, M in ((up, MU_), (dn, MD_)):
            p = M @ np.asarray(src[-1], dtype=object)
            assert not [x for x in p if int(x) % 2], "the >>>1 is not exact"
            src.append(np.array([int(x)//2 for x in p], dtype=object))
    return up, dn

def fit_pair_vec(t, cap):
    """best (a,b) for scalar target t with |a|,|b| <= cap. Vectorised over b."""
    b = np.arange(-cap, cap + 1, dtype=np.int64)
    a = np.rint(t - b*PHIF)
    ok = np.abs(a) <= cap
    if not ok.any():
        return 0, 0, abs(t)
    b = b[ok]; a = a[ok]
    r = np.abs(t - (a + b*PHIF))
    i = int(np.argmin(r))
    return int(a[i]), int(b[i]), float(r[i])

def fit_sm1(sm1, cap):
    if sm1 == 0.0: return 0, 0, 0
    best = None
    for a in range(-cap, cap + 1):
        for bb in range(-cap, cap + 1):
            u = a + bb*PHIF
            if u == 0: continue
            sc = round(math.log2(abs(sm1)) - math.log2(abs(u)))
            v = u * 2.0**sc
            if (v < 0) != (sm1 < 0): continue
            r = abs(v - sm1)/abs(sm1)
            if best is None or r < best[0]: best = (r, a, bb, sc)
    return best[1], best[2], best[3]

def radius_err(up, dn, P, sa, sb, sx, ecc, a_km=7000.0):
    worst = 0.0; R2 = None; mxm = 0; mxo = 0
    sh = -sx
    for k in range(30):
        u = [int(x) for x in up[k]]; d = [int(x) for x in dn[k]]
        df = [x - y for x, y in zip(u, d)]
        comp = []
        for j in (0, 1):
            aa = bb = c2 = d2 = 0
            for i in range(4):
                ta, tb = zmul2(P[4*j+i][0], P[4*j+i][1], 2*u[2*i], 2*u[2*i+1])
                aa += ta; bb += tb
                ua, ub = zmul2(sa, sb, df[2*i], df[2*i+1])
                mxm = max(mxm, abs(ua), abs(ub))
                t2a, t2b = zmul2(P[4*j+i][0], P[4*j+i][1], ua, ub)
                c2 += t2a; d2 += t2b
            mxm = max(mxm, abs(aa), abs(bb), abs(c2), abs(d2))
            ca, cb = (aa << sh) + c2, (bb << sh) + d2
            mxo = max(mxo, abs(ca), abs(cb))
            comp.append((ca, cb))
        X = comp[0][0] + comp[0][1]*PHIF; Y = comp[1][0] + comp[1][1]*PHIF
        if R2 is None:
            R2 = math.hypot(X, Y)
            if R2 == 0: return 1e30, 0, 0
            ph0 = math.atan2(Y, X)
        zx = X - ecc*R2*math.cos(ph0); zy = Y - ecc*R2*math.sin(ph0)
        got = math.hypot(zx, zy)/R2
        kep = 1.0 - ecc*math.cos(math.radians(STEP_DEG*k))
        worst = max(worst, abs(got - kep)/kep)
    return worst*a_km*1e3, mxm, mxo

def build(L, ecc=0.01, seed_node=97, a_km=7000.0):
    up, dn = arms(seed_node)
    u1, u2, tv, phi = exact_basis(40)
    FR = [float(x) for x in u1] + [float(x) for x in u2]
    cap = 2**L - 1
    s = math.sqrt(1.0 - ecc*ecc)
    # ⛔ THIS CAP WAS HARDCODED AT 255 AND IT WAS THE SATURATION. The (s-1) literal was
    #   frozen at 8-bit limbs for every L >= 8, so the ~7e-4 m "floor" at L=16/18 was MY
    #   quantisation, not the structure. Scale it with L.
    sa, sb, sx = fit_sm1(s - 1.0, min(cap, 2**min(L, 12) - 1))
    best = None
    # the observed best frame tracks -(L+1) closely (L=8 -> -8, 10 -> -11, 12 -> -13, 14 -> -14),
    # so search a window around it instead of the whole range -- at L=18 the full sweep is
    # 500k numpy rows x 8 components x 30 exponents.
    # ⛔ AND THIS WINDOW EXCLUDED 2^-15 AT L=20, which is why L=20 read WORSE than L=18.
    #   The best frame SATURATES near -15, it does not track -L. Widen on the high side.
    lo = -(L + 8); hi = 4
    for s_ in range(lo, hi):
        sc = 2.0**(-s_)
        P = [fit_pair_vec(c*sc, cap)[:2] for c in FR]
        em, mxm, mxo = radius_err(up, dn, P, sa, sb, sx, ecc, a_km)
        if best is None or em < best[0]: best = (em, s_, P, mxm, mxo)
    em, s_, P, mxm, mxo = best
    return dict(L=L, ecc=ecc, err_m=em, frame=s_, P=P, sa=sa, sb=sb, sx=sx,
                mxm=mxm, mxo=mxo, WM=mxm.bit_length()+2, WO=mxo.bit_length()+2,
                up=up, dn=dn, a_km=a_km)

if __name__ == "__main__":
    print(f"{'L':>4} {'frame':>7} {'(s-1) pair':>16} {'err m':>11} {'vs floor':>9} "
          f"{'mult bits':>10} {'out bits':>9}")
    for L in (8, 10, 12, 14, 16):
        b = build(L)
        print(f"{L:>4} {('2^%d'%b['frame']):>7} {f'({b['sa']},{b['sb']})*2^{b['sx']}':>16} "
              f"{b['err_m']:>11.4f} {1016.0/b['err_m']:>8.0f}x {b['WM']:>10} {b['WO']:>9}")

def emit(b, path_sv, modpfx, fold=True):
    """fold=True PRECOMPUTES (s-1)*P[i] as a SINGLE literal at elaboration, collapsing the
       two-multiplies-in-series cascade. Measured without it: 27 logic levels, 141.4 MHz,
       against the committed build's 12 levels / 257.3 MHz. Both factors are constants, so
       the cascade was never necessary -- 'a constant is free only as a literal', and a
       PRODUCT of two literals is still one literal."""
    """emit the one-frame readout. 16 literal multiplies (8 frame literals x 2 inputs),
       each on NARROW operands, then one shift-and-add. The wide fused num never exists."""
    d = os.path.dirname(os.path.abspath(path_sv)) or "."
    WM, WO, L = b["WM"], b["WO"], b["L"]
    # the (s-1) literal, and the 8 frame literals, as generated balanced-tree multiplies
    for i, (pa, pb) in enumerate(b["P"]):
        Z.emit(os.path.join(d, f"{modpfx}_p{i}.sv"), pa, pb, f"{modpfx}_p{i}")
    if fold:
        # (s-1) * P[i], folded at elaboration: ONE literal, no cascade
        for i, (pa, pb) in enumerate(b["P"]):
            qa, qb = zmul2(b["sa"], b["sb"], pa, pb)
            Z.emit(os.path.join(d, f"{modpfx}_q{i}.sv"), qa, qb, f"{modpfx}_q{i}")
    else:
        Z.emit(os.path.join(d, f"{modpfx}_s.sv"), b["sa"], b["sb"], f"{modpfx}_s")
    A = []
    A.append(f"// {modpfx}.sv -- GENERATED by gen_frame.py. DO NOT EDIT; edit the generator.")
    A.append(f"//   num = 2*up + (s-1)*diff, projection on ONE shared exponent 2^{b['frame']},")
    A.append(f"//   literals rounded as a VECTOR and scored on the END-TO-END radius (M87).")
    A.append(f"//   L = {L} limb bits, radius error {b['err_m']:.4f} m "
             f"({1016.0/b['err_m']:.0f}x under the 1016 m floor)")
    A.append(f"//   the projection is LINEAR so 2*up and (s-1)*diff are projected SEPARATELY:")
    A.append(f"//   multiplier operands stay {WM} bits; the wide fused num never exists.")
    A.append(f"//   ⛔ at e = 0, (s-1) = 0 and the whole correction path is dead logic -- the")
    A.append(f"//      eccentricity stage VANISHES for a circular orbit.")
    A.append("`default_nettype none")
    A.append(f"module {modpfx} #(parameter int LW = 3, parameter int WM = {WM}, "
             f"parameter int WO = {WO}) (")
    A.append("    input  var logic clk, rst, en,")
    A.append("    input  var logic signed [LW-1:0] seed [0:7],")
    A.append("    output var logic signed [WO-1:0] X [0:1],")
    A.append("    output var logic signed [WO-1:0] Y [0:1],")
    A.append("    output var logic                 exact_fail")
    A.append(");")
    A.append(f"  if (WM < {WM}) $error(\"{modpfx}: WM below the host-measured max {b['mxm']}\");")
    A.append(f"  if (WO < {WO}) $error(\"{modpfx}: WO below the host-measured max {b['mxo']}\");")
    A.append(f"  localparam int SH = {-b['sx']};   // align 2*up to (s-1)'s exponent, at the ADD")
    A.append("")
    A.append("  logic signed [LW-1:0] qu [0:7], qd [0:7];")
    A.append("  logic signed [LW:0]   sm [0:7], df [0:7];")
    A.append("  logic coincide;")
    A.append("  zpair8 #(.LW(LW)) u_pair (.clk(clk), .rst(rst), .en(en), .seed(seed),")
    A.append("      .qu(qu), .qd(qd), .sum(sm), .diff(df),")
    A.append("      .coincide(coincide), .exact_fail(exact_fail));")
    A.append("")
    A.append("")
    A.append("  // the projection, applied SEPARATELY to 2*up and to (s-1)*diff")
    A.append("  logic signed [WM-1:0] ua [0:7], ub [0:7], va [0:7], vb [0:7];")
    for j in range(2):
        for i in range(4):
            n = 4*j + i
            A.append(f"  {modpfx}_p{n} #(.W(WM)) u_u{n} (")
            A.append(f"      .x(WM'(qu[{2*i}]) <<< 1), .y(WM'(qu[{2*i+1}]) <<< 1),")
            A.append(f"      .ya(ua[{n}]), .yb(ub[{n}]));")
            A.append(f"  // (s-1)*P[{n}] folded: ONE literal, applied to diff DIRECTLY")
            A.append(f"  {modpfx}_q{n} #(.W(WM)) u_v{n} (")
            A.append(f"      .x(WM'(df[{2*i}])), .y(WM'(df[{2*i+1}])),")
            A.append(f"      .ya(va[{n}]), .yb(vb[{n}]));")
    A.append("")
    A.append("  // one shift and one add per output limb")
    A.append("  always_comb begin")
    for j, nm in ((0, "X"), (1, "Y")):
        for lane, arr in ((0, ("ua", "va")), (1, ("ub", "vb"))):
            terms_u = " + ".join(f"WO'({arr[0]}[{4*j+i}])" for i in range(4))
            terms_v = " + ".join(f"WO'({arr[1]}[{4*j+i}])" for i in range(4))
            A.append(f"    {nm}[{lane}] = (({terms_u}) <<< SH) + ({terms_v});")
    A.append("  end")
    A.append("endmodule")
    A.append("`default_nettype wire")
    open(path_sv, "w").write("\n".join(A) + "\n")
    mods = [f"{modpfx}_p{i}" for i in range(8)]
    mods += [f"{modpfx}_q{i}" for i in range(8)] if fold else [f"{modpfx}_s"]
    return mods
