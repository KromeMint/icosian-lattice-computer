#!/usr/bin/env python3
"""gen_zorbit.py -- GENERATE zorbit.sv + zorbit_vectors.vh. 090131Z NOV 26.

THE CHAIN (derivation in silicon/guidance/DERIVATIONS.md section 6.3):
  vertex seed -> zpair8 (up = C^k, down = C^-k, exact >>>1, limbs stay in [-2,2])
              -> num = (sum << WS) + s*diff          [zpairform.sv, M50's identity]
              -> project onto the tick's 84-deg invariant plane, Z[phi] literals
              -> subtract eps = e * proj(num_0)      [a single constant pair]
  readout: (X, Y) as Z[phi] pairs. |z| = hypot(X,Y) is formed only in the HOST.

WHY A VERTEX SEED AND WHY THE PROJECTION IS AT THE READOUT:
  the exact >>>1 that keeps limbs at 3 bits holds for LATTICE VERTICES only, and no Z[phi]
  point lies in an invariant plane (cos 12 is degree 4 over Q, Z[phi] is degree 2). So the
  tick stays on the carrier and the irrational constants live in the readout literals.
"""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
EXACT = os.path.join(ROOT, "silicon", "guidance", "exact")
sys.path.insert(0, os.path.join(ROOT, "plate1"))
import numpy as np
from zphi import qmul, qconj
from plate import V, g5, g6

PHIF = (1.0 + math.sqrt(5.0)) / 2.0
def limbs(q): return [x for c in q for x in c]
def unlimb(v): return tuple((int(v[2*i]), int(v[2*i+1])) for i in range(4))
def exact(q): return np.array([(a + b*PHIF)/2.0 for (a, b) in q], float)
def gmul(ua, ub, va, vb): return (ua*va + ub*vb, ua*vb + ub*va + ub*vb)

def tickmat(a, b):
    M = np.zeros((8, 8), dtype=np.int64)
    for j in range(8):
        vv = [0]*8; vv[j] = 2
        M[:, j] = limbs(qmul(qmul(a, unlimb(vv)), b))
    return M

def step(M, v):
    p = M @ np.asarray(v, dtype=object)
    bad = [int(x) for x in p if int(x) % 2]
    assert not bad, f"the >>>1 is not exact: {bad}"
    return np.array([int(x)//2 for x in p], dtype=object)

def zfix(x, W):
    """best Z[phi] fixed point (a,b) with x ~ (a + b phi)/2^W."""
    S = 2**W
    best = None
    for b in range(-3*S - 2, 3*S + 3):
        a = round(x*S - b*PHIF)
        e = abs(x - (a + b*PHIF)/S)
        if best is None or e < best[0]: best = (e, a, b)
    return best[1], best[2]

def planeA_exact():
    """THE PRIMARY PATH, 090320Z: exact ring algebra, no eigensolver, no trig.
       Returns (BA as a float 4x2, Cm as a float 4x4, u1, u2, phi) -- the Fractions are
       carried so the literals are rounded from EXACT values, not from floats."""
    sys.path.insert(0, EXACT)
    from exact_plane import exact_basis, C_over_ring
    import ring30 as RG
    u1, u2, tv, phi = exact_basis(60)
    BA = np.column_stack([np.array([float(x) for x in u1]),
                          np.array([float(x) for x in u2])])
    Cr = C_over_ring()
    Cm = np.array([[RG.tofloat(Cr[i][j]) for j in range(4)] for i in range(4)])
    return BA, Cm, u1, u2, phi


def planeA():
    """THE CROSS-CHECK ONLY. Kept so the exact path can be compared against it; the
       projector must agree or the generator refuses to emit."""
    G5, G6 = exact(g5), exact(g6)
    def qm(p, q):
        a,b,c,d = p; e,f,g,h = q
        return np.array([a*e-b*f-c*g-d*h, a*f+b*e+c*h-d*g,
                         a*g-b*h+c*e+d*f, a*h+b*g-c*f+d*e])
    Cm = np.zeros((4, 4))
    for j in range(4):
        bb = np.zeros(4); bb[j] = 1.0
        Cm[:, j] = qm(qm(G5, bb), G6)
    w, Vv = np.linalg.eig(Cm)
    for i, z in enumerate(w):
        if z.imag > 0 and abs(math.degrees(math.atan2(z.imag, z.real)) - 84.0) < 1e-6:
            u = Vv[:, i]
            p = np.real(u); p = p/np.linalg.norm(p)
            q = np.imag(u); q = q - p*(p @ q); q = q/np.linalg.norm(q)
            return np.column_stack((p, q)), Cm
    raise SystemExit("NOT MEASURED: no 84-degree invariant plane found")

def build(seed_node=97, ecc=0.01, WS=10, WP=10, a_km=7000.0, rot=None, lit_margin=200.0):
    BA, Cm, U1, U2, PHI_EXACT = planeA_exact()
    # ⛔ THE GATE: the exact plane and the eigensolver plane must be the SAME 2-plane.
    #    Compare PROJECTORS, which do not depend on basis choice inside the plane.
    BF, _ = planeA()
    dproj = float(np.abs(BA @ BA.T - BF @ BF.T).max())
    assert dproj < 1e-12, (f"the exact plane and the eigensolver plane DISAGREE "
                           f"(projector diff {dproj:.3e}) -- refusing to emit")
    sv = np.array(limbs(V[seed_node]), dtype=object)
    MUP, MDN = tickmat(g5, g6), tickmat(qconj(g5), qconj(g6))
    up, dn = [sv], [sv]
    for _ in range(30):
        up.append(step(MUP, up[-1])); dn.append(step(MDN, dn[-1]))
    assert all(int(a) == int(b) for a, b in zip(up[30], up[0])), "up arm does not close at 30"
    assert all(int(a) == -int(b) for a, b in zip(up[15], up[0])), "no antipode at 15"
    ph0 = math.atan2(BA[:, 1] @ exact(V[seed_node]), BA[:, 0] @ exact(V[seed_node]))
    s_true = math.sqrt(1.0 - ecc*ecc)
    SA, SB = zfix(s_true, WS)
    sys.path.insert(0, EXACT)
    from exact_plane import zfix_exact, rotated_bases, cheapest_literal, naf_weight
    from fractions import Fraction as _F
    if rot is None:
        PR = [zfix_exact(c, WP, PHI_EXACT) for c in U1]   # rounded from EXACT values
        PI = [zfix_exact(c, WP, PHI_EXACT) for c in U2]
    else:
        # ⛔ COST-OPTIMAL LITERALS ON AN EXACTLY-DERIVABLE ROTATION OF THE PLANE.
        #   Any rotation inside the plane is a valid readout basis -- it only moves the
        #   phase origin, which the seed's own phase absorbs -- so C^k gives 30 choices and
        #   the cheapest literals are free. MEASURED spread: 22..55 NAF weight.
        #   AND the objective is cost SUBJECT TO an accuracy margin, never minimum residual.
        #   ⚠ per-literal residual does NOT compose: at margin 1 the END-TO-END error is
        #     1599 m against a 1016 m floor. 8 literals accumulate through the dot product,
        #     so the per-literal tolerance must be ~200x tighter than the target. MEASURED.
        bases, phi_f = rotated_bases(40)
        k, a1, a2 = bases[rot % 30]
        tol = (1016.0 / 7000e3) / lit_margin
        PR = [cheapest_literal(float(c), WP, tol, phi_f)[:2] for c in a1]
        PI = [cheapest_literal(float(c), WP, tol, phi_f)[:2] for c in a2]
        BA = np.column_stack((a1, a2))
    EA, EB = zfix_exact(_F(ecc).limit_denominator(10**12), WP, PHI_EXACT)

    rows = []
    maxmag = 0
    for k in range(30):
        sm = [int(a) + int(b) for a, b in zip(up[k], dn[k])]
        df = [int(a) - int(b) for a, b in zip(up[k], dn[k])]
        num = []
        for i in range(4):
            pa, pb = gmul(SA, SB, df[2*i], df[2*i+1])
            num += [sm[2*i]*2**WS + pa, sm[2*i+1]*2**WS + pb]
        comp = []
        for rr in (PR, PI):
            ca = cb = 0
            for i in range(4):
                ta, tb = gmul(rr[i][0], rr[i][1], num[2*i], num[2*i+1])
                ca += ta; cb += tb
            comp.append((ca, cb))
        maxmag = max(maxmag, max(abs(x) for x in num), max(abs(x) for c in comp for x in c))
        rows.append((k, num, comp))
    # eps = e * proj(num_0), both known at elaboration -> ONE constant pair per coordinate
    # ⛔ eps = e * proj(num_0). Doing it as a Z[phi] multiply by the e literal adds WP bits
    #   to the WHOLE readout datapath (W went 28 -> 38, and LUT 190x the tick). But eps is a
    #   CONSTANT: round it at comp's own scale instead. The error is then ~1 LSB at 2^-WP,
    #   the same order as every other quantisation here, and the extra WP bits vanish.
    #   M56's question -- "how much precision can the physics USE?" -- applied to my own shift.
    c0 = rows[0][2]
    eps = [(round(ecc * ca), round(ecc * cb)) for (ca, cb) in c0]
    # the final readout subtracts eps; its scale is 2^WP larger than comp, so comp is shifted
    out = []
    for k, num, comp in rows:
        X = (comp[0][0] - eps[0][0], comp[0][1] - eps[0][1])
        Y = (comp[1][0] - eps[1][0], comp[1][1] - eps[1][1])
        maxmag = max(maxmag, abs(X[0]), abs(X[1]), abs(Y[0]), abs(Y[1]))
        out.append((k, num, comp, X, Y))
    W = maxmag.bit_length() + 1      # MINIMUM SAFE: +1 for sign, measured not guessed
    # ---- the physics check, in the HOST, from the integers the RTL will emit ----
    R2 = None; worst = 0.0
    for k, num, comp, X, Y in out:
        xf = (X[0] + X[1]*PHIF); yf = (Y[0] + Y[1]*PHIF)
        if R2 is None:
            R2 = math.hypot((comp[0][0] + comp[0][1]*PHIF), (comp[1][0] + comp[1][1]*PHIF))
        got = math.hypot(xf, yf)/R2
        kep = 1.0 - ecc*math.cos(math.radians(276.0*k))
        worst = max(worst, abs(got - kep)/kep)
    return dict(BA=BA, up=up, dn=dn, out=out, W=W, SA=SA, SB=SB, PR=PR, PI=PI,
                eps=eps, WS=WS, WP=WP, ecc=ecc, seed=[int(x) for x in sv],
                worst=worst, worst_m=worst*a_km*1e3, ph0=ph0, maxmag=maxmag)


def ipar(name, v):
    """emit a localparam, choosing the type from the VALUE. A bare decimal is parsed as
       32-bit BEFORE assignment, so an oversized `int` silently truncates (xvlog warns
       'decimal constant N should be smaller than 2147483648'). This function is the fix,
       and it ASSERTS rather than guessing."""
    if -(2**31) <= v < 2**31:
        return f"  localparam int {name} = {v};"
    lit = f"-64'sd{-v}" if v < 0 else f"64'sd{v}"
    assert -(2**63) <= v < 2**63, f"{name}={v} does not fit in longint"
    return f"  localparam longint {name} = {lit};"

def emit(b, path_sv, path_vh, tree=False, modpfx="ztm"):
    """tree=True replaces each golden_mul_cp with a GENERATED balanced-tree Z[phi] multiply
       (M83: the inferred summation was a LINEAR CHAIN, 8 CARRY8 in series at every width;
       the tree is bit-identical, verified 42094/42094 with a planted fault, and cuts the
       depth 16 -> 12 levels). The tree modules are written beside path_sv."""
    PR, PI, eps = b["PR"], b["PI"], b["eps"]
    W, WS, WP = b["W"], b["WS"], b["WP"]
    L = []
    A = L.append
    A("// zorbit.sv -- GENERATED by gen_zorbit.py. DO NOT EDIT; edit the generator.")
    A("//   the complete native orbit readout: vertex seed -> pair form -> plane projection.")
    A("//   derivation: silicon/guidance/DERIVATIONS.md sections 2.2, 3.2, 6.3")
    A(f"//   e = {b['ecc']}, s literal at 2^{WS}, projection literals at 2^{WP}")
    A(f"//   host-measured worst radius error over the 30 phases: {b['worst_m']:.4f} m on 7000 km")
    A("`default_nettype none")
    A("module zorbit #(")
    A("    parameter int LW = 3,")
    A(f"    parameter int WN = {max(W, 13)},   // pair-form datapath")
    A(f"    parameter int W  = {W}    // readout datapath, sized from the host's max magnitude")
    A(") (")
    A("    input  var logic clk, rst, en,")
    A("    input  var logic signed [LW-1:0] seed [0:7],")
    A("    output var logic signed [W-1:0]  X [0:1],   // Re coord as a Z[phi] pair")
    A("    output var logic signed [W-1:0]  Y [0:1],   // Im coord as a Z[phi] pair")
    A("    output var logic                 exact_fail, ovf_any")
    A(");")
    A(f"  // ⛔ THE ELABORATION ASSERTION THAT REPLACES ovf. Host-measured max |value| over")
    A(f"  //   all 30 phases is {b['maxmag']}, so W must hold it signed. An assumption written")
    A(f"  //   only in prose is NOT a constraint (M58).")
    A(f"  if (W < {b['maxmag'].bit_length() + 1})")
    A(f"    $error(\"zorbit: W too small for the measured max {b['maxmag']}\");")
    A(ipar("SA", b["SA"]))
    A(ipar("SB", b["SB"]))
    A(ipar("WSP", WS))
    A("")
    A("  logic signed [WN-1:0] num [0:7];")
    A("  logic pf;")
    A("  zpairform #(.LW(LW), .W(WN), .SA(SA), .SB(SB), .WS(WSP)) u_pf (")
    A("      .clk(clk), .rst(rst), .en(en), .seed(seed), .num(num), .exact_fail(pf));")
    A("")
    A("  // THE PROJECTION. 8 golden multiplies by elaboration literals, then two sums.")
    A("  // ⛔ ovf IS LEFT UNCONNECTED ON PURPOSE, 090408Z. golden_mul_cp's ovf is a 2W-bit")
    A("  //   compare that CANNOT FIRE at this W -- measured 3.22x headroom, and the control")
    A("  //   fires at W=23, so that is a measurement and not a vacuous pass. The timing")
    A("  //   report put it ON THE CRITICAL PATH: qu_reg -> exact_fail_reg/D, 15 levels,")
    A("  //   8 CARRY8, slack -2.193 ns. M58 ruled exactly this and said fix it AT THE CALL")
    A("  //   SITE; the ruling had never been applied here. The guarantee moves to the")
    A("  //   elaboration assertion above, plus a LIVE accumulator range check below.")
    A("  logic signed [W-1:0] ra [0:3], rb [0:3], ia [0:3], ib [0:3];")
    if tree:
        import os as _os
        from gen_zphi_mul_t import emit as _temit
        _d = _os.path.dirname(_os.path.abspath(path_sv)) or "."
        for i, (ca, cb) in enumerate(list(PR) + list(PI)):
            _temit(_os.path.join(_d, f"{modpfx}_{i}.sv"), ca, cb, f"{modpfx}_{i}")
        for i in range(4):
            A(f"  {modpfx}_{i} #(.W(W)) u_pr{i} (")
            A(f"      .x(W'(num[{2*i}])), .y(W'(num[{2*i+1}])), .ya(ra[{i}]), .yb(rb[{i}]));")
        for i in range(4):
            A(f"  {modpfx}_{i+4} #(.W(W)) u_pi{i} (")
            A(f"      .x(W'(num[{2*i}])), .y(W'(num[{2*i+1}])), .ya(ia[{i}]), .yb(ib[{i}]));")
    else:
        for i in range(4):
            A(f"  golden_mul_cp #(.W(W), .CA({PR[i][0]}), .CB({PR[i][1]})) u_pr{i} (")
            A(f"      .x(W'(num[{2*i}])), .y(W'(num[{2*i+1}])), .ya(ra[{i}]), .yb(rb[{i}]), .ovf());")
        for i in range(4):
            A(f"  golden_mul_cp #(.W(W), .CA({PI[i][0]}), .CB({PI[i][1]})) u_pi{i} (")
            A(f"      .x(W'(num[{2*i}])), .y(W'(num[{2*i+1}])), .ya(ia[{i}]), .yb(ib[{i}]), .ovf());")
    A("")
    A("  // eps = e * proj(num at k=0): both factors known at elaboration, so ONE constant pair.")
    A(ipar("EPSXA", eps[0][0]))
    A(ipar("EPSXB", eps[0][1]))
    A(ipar("EPSYA", eps[1][0]))
    A(ipar("EPSYB", eps[1][1]))
    A("  always_comb begin")
    A("    X[0] = (ra[0] + ra[1] + ra[2] + ra[3]) - W'(EPSXA);")
    A("    X[1] = (rb[0] + rb[1] + rb[2] + rb[3]) - W'(EPSXB);")
    A("    Y[0] = (ia[0] + ia[1] + ia[2] + ia[3]) - W'(EPSYA);")
    A("    Y[1] = (ib[0] + ib[1] + ib[2] + ib[3]) - W'(EPSYB);")
    A("  end")
    A("  // THE LIVE GUARD, replacing 8 wide dead compares with 4 narrow live ones: sum in")
    A("  //   W+3 bits and require the top bits to be a sign extension. This CAN fire, and")
    A("  //   it sits where the 3.22x margin actually is -- on the accumulator, not the")
    A("  //   individual products. A permanently-zero output would be worse than no port.")
    A("  logic signed [W+2:0] wa [0:3];")
    A("  always_comb begin")
    A("    wa[0] = $signed({{3{ra[0][W-1]}}, ra[0]}) + $signed({{3{ra[1][W-1]}}, ra[1]})")
    A("          + $signed({{3{ra[2][W-1]}}, ra[2]}) + $signed({{3{ra[3][W-1]}}, ra[3]});")
    A("    wa[1] = $signed({{3{rb[0][W-1]}}, rb[0]}) + $signed({{3{rb[1][W-1]}}, rb[1]})")
    A("          + $signed({{3{rb[2][W-1]}}, rb[2]}) + $signed({{3{rb[3][W-1]}}, rb[3]});")
    A("    wa[2] = $signed({{3{ia[0][W-1]}}, ia[0]}) + $signed({{3{ia[1][W-1]}}, ia[1]})")
    A("          + $signed({{3{ia[2][W-1]}}, ia[2]}) + $signed({{3{ia[3][W-1]}}, ia[3]});")
    A("    wa[3] = $signed({{3{ib[0][W-1]}}, ib[0]}) + $signed({{3{ib[1][W-1]}}, ib[1]})")
    A("          + $signed({{3{ib[2][W-1]}}, ib[2]}) + $signed({{3{ib[3][W-1]}}, ib[3]});")
    A("    ovf_any = 1'b0;")
    A("    for (int i = 0; i < 4; i++)")
    A("      if (wa[i][W+2:W-1] != {4{wa[i][W-1]}}) ovf_any = 1'b1;")
    A("  end")
    A("  assign exact_fail = pf;")
    A("endmodule")
    A("`default_nettype wire")
    open(path_sv, "w").write("\n".join(L) + "\n")

    G = ["// zorbit_vectors.vh -- GENERATED from plate1's own qmul/zmul. The ORACLE.",
         f"// e = {b['ecc']}, WS = {WS}, WP = {WP}, seed limbs {b['seed']}",
         f"localparam int NVEC = 30;",
         f"localparam int SEED_LIMB [0:7] = '{{{', '.join(str(x) for x in b['seed'])}}};"]
    for nm, idx in (("EXP_X0", 0), ("EXP_X1", 1), ("EXP_Y0", 2), ("EXP_Y1", 3)):
        vals = []
        for k, num, comp, X, Y in b["out"]:
            vals.append((X[0], X[1], Y[0], Y[1])[idx])
        # ⛔ bare decimals are parsed as 32-bit BEFORE assignment to longint -- xvlog warned
        #   "decimal constant 10087596032 should be smaller than 2147483648". Emit explicit
        #   64-bit signed literals or the ORACLE ITSELF is silently truncated.
        def lit(v):
            return f"-64'sd{-v}" if v < 0 else f"64'sd{v}"
        G.append(f"localparam longint {nm} [0:29] = '{{" + ", ".join(lit(v) for v in vals) + "};")
    open(path_vh, "w").write("\n".join(G) + "\n")

if __name__ == "__main__":
    b = build()
    emit(b, "zorbit.sv", "zorbit_vectors.vh")
    print(f"seed vertex 97, limbs {b['seed']}")
    print(f"s literal (SA,SB) = ({b['SA']},{b['SB']}) at 2^{b['WS']}")
    print(f"projection Re literals {b['PR']}")
    print(f"projection Im literals {b['PI']}")
    print(f"eps constants {b['eps']}")
    print(f"max integer magnitude {b['maxmag']} -> W = {b['W']} bits")
    print(f"HOST worst radius error over 30 phases: {b['worst']:.6e} = {b['worst_m']:.4f} m")
    print("wrote zorbit.sv, zorbit_vectors.vh")
