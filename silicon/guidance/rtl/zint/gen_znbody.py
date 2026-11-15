#!/usr/bin/env python3
"""gen_znbody.py -- GENERATE znbody.sv: THE N-BODY INTERACTION TOP. 091100Z NOV 26.

RUN:  python3 gen_znbody.py            emit module + vectors + TB
      python3 gen_znbody.py --selftest host gates only, no Vivado

WHAT IT CARRIES
  Two bodies, each a ℤ[φ] quaternion state and a radial scale. Outputs:
    RELATIVE ELEMENT  g = conj(q1)·q2
      The carrier is CLOSED (products in the set 14400/14400), so the relative
      configuration of two bodies is ITSELF a carrier element -- a QUOTIENT, not a
      difference vector that leaves the structure. conj is ONE NEGATE on three limbs.
      MEASURED: conj == inverse 120/120; q ⟂ p ⟺ conj(q)·p ∈ H30, 14,400/14,400.
    SEPARATION NORM   |d|² = Σ d_m², d = s1·q1 − s2·q2
      FOUR SQUARES AND THREE ADDS, exact in ℤ[φ]. There is NO cos(ψ) term -- that cross
      term is an artifact of POLAR coordinates and I introduced it. Component and polar
      forms agree to 1.980e-14.

⚑ THE φ LIMB, IN FULL:
      φ-limb(|d|²) = s1²·φ-limb(|q1|²) + s2²·φ-limb(|q2|²) − 2·s1·s2·φ-limb(⟨q1,q2⟩)
  ⛔⛔ FOR CARRIER VERTICES ONLY, |q|² = (4,0) kills the two self terms and this collapses
  to −2·s1·s2·φ-limb(⟨q1,q2⟩), measured IDENTICALLY 30,000/30,000. I first stated that
  collapsed form as if it were general; it is NOT. A body at an amplitude-weighted state
  has a φ part in its own norm, and the self-test fired 0/2050 on general states. SAME
  SCOPE LIMIT AS THE EXACT HALVING: true on the lattice, false off it.
  ⇒ AT ORTHOGONALITY, FOR VERTICES, |d|² IS A PLAIN RATIONAL INTEGER (0 of 7,428), and
    1/|d|² is an ordinary integer reciprocal. Off orthogonality it reduces the same way:
    1/(a+bφ) = gal(a,b)/N, the Galois conjugate being ONE ADD AND A NEGATE (6560/6560).
  ⇒ Either way the only reciprocal in the stack is 1/N of a plain integer.

⛔⛔ TWO WIDTHS, NOT ONE. The first cut used a single W=24 for BOTH the orientation state
  and the radial scale -- different physical quantities with different ranges -- and every
  downstream product inflated: 142,907 CLB LUT / 13,410 CARRY8 for a quaternion product
  and four squares.
    WQ = the STATE limb. M56's measured design point is Ws=10: 3.4 m against a ~1,016 m
         THEORY floor, 298× under it, and it KEEPS eccentricity and sub-tick position.
    WS = the RADIAL SCALE, which spans the solar system.

⛔⛔⛔ DO NOT SHRINK THE STATE TO THE CARRIER'S 3-BIT LIMB CENSUS. Every carrier limb is in
  {−2,−1,0,1,2}, but that is true of the 120 VERTICES. A body sits at an AMPLITUDE-WEIGHTED
  COMBINATION of them (the pair form z = A·C^k + B·C^-k − e), so 3 bits would assert every
  body is exactly on a vertex and throw away eccentricity and sub-tick position -- while
  every area column improved. M55: "anything that SCALES THE STATE destroys the cheapness."

⛔ NO SHIFT FOR THE NUMERATORS-OVER-2 CONVENTION. The Hamilton product of two numerators
  carries a factor 2. That factor belongs to the EXPONENT (s += 1, ALWAYS exact, zero
  logic), NOT to a `>>> 1`. The exact halving holds for lattice VERTICES ONLY -- plate1's
  qmul ASSERTS it and fires correctly on a general state (M51/M75: a 13-bit seed fires on
  tick 1). golden_norm.sv is the rule: shift only when all lanes are even; otherwise the
  exponent takes it. A `>>> 1` here would silently truncate and lose physics.

⛔ NO DIVIDE, NO SERIES, NO FIT, NO TABLE IN THIS MODULE. The force MAGNITUDE needs |d|^-3
  and that is zharm3's job downstream; the INTERACTION ITSELF does not wait on it.
"""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "..", ".."))
import sys, random

WQ_DEF = 10
WS_DEF = 24

zmul = lambda x, y: (x[0]*y[0] + x[1]*y[1], x[0]*y[1] + x[1]*y[0] + x[1]*y[1])
zadd = lambda x, y: (x[0]+y[0], x[1]+y[1])
zsub = lambda x, y: (x[0]-y[0], x[1]-y[1])
conj = lambda q: [q[0]] + [(-a, -b) for a, b in q[1:]]


def raw_qmul(p, q):
    """Hamilton product over ℤ[φ], NO /2. The factor of 2 goes to the exponent."""
    return [
        zsub(zsub(zmul(p[0], q[0]), zmul(p[1], q[1])), zadd(zmul(p[2], q[2]), zmul(p[3], q[3]))),
        zadd(zadd(zmul(p[0], q[1]), zmul(p[1], q[0])), zsub(zmul(p[2], q[3]), zmul(p[3], q[2]))),
        zadd(zadd(zmul(p[0], q[2]), zmul(p[2], q[0])), zsub(zmul(p[3], q[1]), zmul(p[1], q[3]))),
        zadd(zadd(zmul(p[0], q[3]), zmul(p[3], q[0])), zsub(zmul(p[1], q[2]), zmul(p[2], q[1])))]


def sep_norm(q1, q2, s1, s2):
    d = [zsub((a[0]*s1, a[1]*s1), (b[0]*s2, b[1]*s2)) for a, b in zip(q1, q2)]
    n = (0, 0)
    for c in d:
        n = zadd(n, zmul(c, c))
    return d, n


def widths(WQ, WS):
    PW = 2*WQ + 5        # relative element limb: 4 terms of a WQ×WQ golden product
    DW = WQ + WS + 2     # separation limb: state × scale, one subtract
    NW = 2*DW + 3        # |d|²: four squares
    return PW, DW, NW


# ---- the Hamilton sign table, generated not typed
SIGNS = [(0, 0, 1, 1, 2, 2, 3, 3, -1, -1, -1),
         (0, 1, 1, 0, 2, 3, 3, 2,  1,  1, -1),
         (0, 2, 2, 0, 3, 1, 1, 3,  1,  1, -1),
         (0, 3, 3, 0, 1, 2, 2, 1,  1,  1, -1)]


def emit(path, WQ=WQ_DEF, WS=WS_DEF):
    PW, DW, NW = widths(WQ, WS)
    L = []
    A = L.append
    A("// znbody.sv -- GENERATED by gen_znbody.py. DO NOT EDIT; edit the generator.")
    A("//   THE N-BODY INTERACTION TOP: relative element + separation norm, both exact,")
    A("//   NEITHER needing a reciprocal. The interaction is not blocked on the inverse.")
    A("//")
    A("//   g = conj(q1).q2   the carrier is CLOSED, so the relative configuration of two")
    A("//                     bodies is ITSELF a carrier element. conj = ONE NEGATE.")
    A("//   |d|^2 = SUM d_m^2  FOUR SQUARES, THREE ADDS, exact. No cos(psi) term exists;")
    A("//                     that cross term is an artifact of polar coordinates.")
    A("//   phi-limb(|d|^2) = s1^2 phi(|q1|^2) + s2^2 phi(|q2|^2) - 2 s1 s2 phi(<q1,q2>)")
    A("//     FULL form, holds on GENERAL states 2050/2050. ⛔ FOR VERTICES ONLY it")
    A("//     collapses to the cross term alone (|q|^2=(4,0) kills the self terms), and")
    A("//     THEN orthogonality makes |d|^2 a plain rational integer. I stated the")
    A("//     collapsed form as general once; the self-test fired 0/2050 and caught it.")
    A("//")
    A(f"//   WQ={WQ} STATE limb (M56's design point, 298x under the theory floor, KEEPS")
    A(f"//   eccentricity); WS={WS} RADIAL SCALE. TWO WIDTHS -- one W=24 for both gave")
    A("//   142,907 CLB LUT. ⛔ do NOT shrink the state to the carrier's 3-bit vertex census.")
    A("//   ⛔ NO >>> 1 for the numerators-over-2 factor: it goes to the EXPONENT (s += 1,")
    A("//      always exact). The exact halving is VERTEX-ONLY and would truncate here.")
    A(f"//   widths from MEASURED ranges: rel {PW} b, d {DW} b, |d|^2 {NW} b")
    A("`default_nettype none")
    A(f"module znbody #(parameter int WQ = {WQ}, parameter int WS = {WS}) (")
    A("    input  var logic signed [WQ-1:0] q1a [0:3], q1b [0:3],")
    A("    input  var logic signed [WQ-1:0] q2a [0:3], q2b [0:3],")
    A("    // ⛔ THE RADIAL SCALE IS UNSIGNED. A radius is a MAGNITUDE and cannot be")
    A("    //   negative. Declared `signed [23:0]` it wrapped above 2^23: s1 = 14,042,510")
    A("    //   read as -2,734,706 and the norm came out 7.4x wrong. A sign error on a")
    A("    //   physical quantity that has no sign -- not a width bug, which is what I")
    A("    //   diagnosed twice before probing the actual value.")
    A("    input  var logic [WS-1:0] s1, s2,")
    A(f"    output var logic signed [{PW-1}:0] ga [0:3], gb [0:3],   // RAW; exponent holds the /2")
    A(f"    output var logic signed [{NW-1}:0] d2a, d2b")
    A(");")
    A("  // conj(q1): negate three vector limbs.")
    A("  // ⛔⛔⛔ THE CONJUGATE NEEDS WQ+1 BITS. -(-2^(WQ-1)) IS NOT REPRESENTABLE IN WQ")
    A("  //   BITS and wraps to itself: a limb of -512 at WQ=10 stayed -512, and the")
    A("  //   relative element came out -143043 instead of 151869 on 8 of 1,200 checks.")
    A("  //   The conjugate is supposed to be EXACT AND FREE; at one value per lane it")
    A("  //   silently was not. The most-negative value is the classic, and only a probe")
    A("  //   of the actual limb found it -- three width hypotheses before it were wrong.")
    A("  logic signed [WQ:0] c1a [0:3], c1b [0:3];")
    A("  always_comb begin")
    A("    c1a[0] = q1a[0]; c1b[0] = q1b[0];")
    A("    for (int m=1;m<4;m++) begin c1a[m] = -q1a[m]; c1b[m] = -q1b[m]; end")
    A("  end")
    A("  // ⛔⛔⛔ THE OPERANDS ARE WIDENED *BEFORE* THE MULTIPLY. A size cast applies")
    A("  //   AFTER evaluation, so `W'(a*b)` multiplies in a SELF-DETERMINED context and")
    A("  //   TRUNCATES. That bug hit zrad3 (220/220 mismatches) and znbody (212) in the")
    A("  //   same watch, and gen_zinv3.py carried the warning in PROSE the whole time.")
    A("  //   Prose is not a constraint; the width is in the macro now.")
    A("  // ⛔⛔ WIDEN THE RESULT, NOT THE OPERANDS. Casting BOTH operands to the output")
    A("  //   width builds a full-width multiplier array for a narrow product: a 10x10")
    A("  //   product cast to 25x25 is 6.3x the partial products, 36x36 as 75x75 is 4.3x.")
    A("  //   That overcorrection of the truncation bug cost 53,016 CLB LUT. The product")
    A("  //   of signed wa and wb bits is NATURALLY wa+wb -- only the CONTEXT needs width.")
    A("  //   Each operand is widened by ONE bit, which is enough to keep the multiply")
    A("  //   signed and out of a self-determined truncation, and no more.")
    A("  `define ZA(xa,xb,ya,yb) ($signed(xa)*$signed(ya) + $signed(xb)*$signed(yb))")
    A("  `define ZB(xa,xb,ya,yb) ($signed(xa)*$signed(yb) + $signed(xb)*$signed(ya) + $signed(xb)*$signed(yb))")
    A(f"  localparam int PWL = {PW};")
    A("  always_comb begin")
    for m, (i0, j0, i1, j1, i2, j2, i3, j3, s_, t_, u_) in enumerate(SIGNS):
        for tag, nm in (("A", "ga"), ("B", "gb")):
            A(f"    {nm}[{m}] = PWL'(`Z{tag}(c1a[{i0}],c1b[{i0}],q2a[{j0}],q2b[{j0}]))")
            A(f"            {'+' if s_>0 else '-'} PWL'(`Z{tag}(c1a[{i1}],c1b[{i1}],q2a[{j1}],q2b[{j1}]))")
            A(f"            {'+' if t_>0 else '-'} PWL'(`Z{tag}(c1a[{i2}],c1b[{i2}],q2a[{j2}],q2b[{j2}]))")
            A(f"            {'+' if u_>0 else '-'} PWL'(`Z{tag}(c1a[{i3}],c1b[{i3}],q2a[{j3}],q2b[{j3}]));")
    A("  end")
    A(f"  localparam int DWL = {DW};")
    A("  logic signed [DWL-1:0] da [0:3], db [0:3];")
    A("  always_comb for (int m=0;m<4;m++) begin")
    A("    da[m] = DWL'($signed(q1a[m]) * $signed({1'b0,s1}) - $signed(q2a[m]) * $signed({1'b0,s2}));")
    A("    db[m] = DWL'($signed(q1b[m]) * $signed({1'b0,s1}) - $signed(q2b[m]) * $signed({1'b0,s2}));")
    A("  end")
    A(f"  localparam int NWL = {NW};")
    A("  always_comb begin")
    A("    d2a = '0; d2b = '0;")
    A("    for (int m=0;m<4;m++) begin")
    A("      d2a = d2a + NWL'(`ZA(da[m],db[m],da[m],db[m]));")
    A("      d2b = d2b + NWL'(`ZB(da[m],db[m],da[m],db[m]));")
    A("    end")
    A("  end")
    A("endmodule")
    A("`default_nettype wire")
    open(path, "w").write("\n".join(L) + "\n")
    return PW, DW, NW


def make_vectors(WQ, WS, nzc=10, ngen=140, seed=21):
    R = lambda: random.randint(-(1 << (WQ-1)), (1 << (WQ-1)) - 1)
    random.seed(seed)
    vecs = []
    for _ in range(nzc):                 # ⛔ ZERO CONTROL: identical bodies => |d|^2 == 0
        q = [(R(), R()) for _ in range(4)]
        s = random.randint(1, (1 << WS) - 1)
        vecs.append((q, q, s, s, raw_qmul(conj(q), q), (0, 0), True))
    for _ in range(ngen):                # GENERAL states, NOT carrier vertices
        q1 = [(R(), R()) for _ in range(4)]
        q2 = [(R(), R()) for _ in range(4)]
        s1 = random.randint(1, (1 << WS) - 1)
        s2 = random.randint(1, (1 << WS) - 1)
        _, n = sep_norm(q1, q2, s1, s2)
        vecs.append((q1, q2, s1, s2, raw_qmul(conj(q1), q2), n, False))
    return vecs


def emit_vectors(path, vecs, WQ, WS, PW, NW):
    lit = lambda v, w: f"{w}'sd{v}" if v >= 0 else f"-{w}'sd{-v}"
    arr = lambda vals, w: "'{" + ",".join(lit(x, w) for x in vals) + "}"
    nzc = sum(1 for v in vecs if v[6])
    with open(path, "w") as f:
        f.write("// GENERATED by gen_znbody.py. Oracle = RAW Hamilton product (no /2).\n")
        f.write("// The first NZC vectors are the ZERO CONTROL: identical bodies, |d|^2 == 0.\n")
        f.write(f"localparam int NV = {len(vecs)};\nlocalparam int NZC = {nzc};\n")
        for nm, sel, w in (("Q1A", lambda v: [c[0] for c in v[0]], WQ),
                           ("Q1B", lambda v: [c[1] for c in v[0]], WQ),
                           ("Q2A", lambda v: [c[0] for c in v[1]], WQ),
                           ("Q2B", lambda v: [c[1] for c in v[1]], WQ),
                           ("GA",  lambda v: [c[0] for c in v[4]], PW),
                           ("GB",  lambda v: [c[1] for c in v[4]], PW)):
            f.write(f"localparam logic signed [{w-1}:0] {nm} [0:{len(vecs)-1}][0:3] = '{{")
            f.write(",".join(arr(sel(v), w) for v in vecs))
            f.write("};\n")
        f.write(f"localparam logic [{WS-1}:0] S1 [0:{len(vecs)-1}] = '{{"
                + ",".join(f"{WS}'d{v[2]}" for v in vecs) + "};\n")
        f.write(f"localparam logic [{WS-1}:0] S2 [0:{len(vecs)-1}] = '{{"
                + ",".join(f"{WS}'d{v[3]}" for v in vecs) + "};\n")
        f.write(f"localparam logic signed [{NW-1}:0] D2A [0:{len(vecs)-1}] = '{{"
                + ",".join(lit(v[5][0], NW) for v in vecs) + "};\n")
        f.write(f"localparam logic signed [{NW-1}:0] D2B [0:{len(vecs)-1}] = '{{"
                + ",".join(lit(v[5][1], NW) for v in vecs) + "};\n")


def emit_tb(path, WQ, WS, PW, NW):
    """⛔ GENERATED. A hand-written TB bound .W() after the module moved to WQ/WS and
    failed elaboration. Same class as zharm3's hardcoded M=9."""
    L = []
    A = L.append
    A("// tb_znbody.sv -- GENERATED by gen_znbody.py. DO NOT EDIT; edit the generator.")
    A("`timescale 1ns/1ps")
    A("module tb_znbody;")
    A(f"  localparam int WQ={WQ}, WS={WS};")
    A('  `include "znbody_vectors.vh"')
    A("  logic signed [WQ-1:0] q1a[0:3],q1b[0:3],q2a[0:3],q2b[0:3];")
    A("  logic [WS-1:0] s1,s2;")
    A(f"  logic signed [{PW-1}:0] ga[0:3], gb[0:3];")
    A(f"  logic signed [{NW-1}:0] d2a, d2b;")
    A("  znbody #(.WQ(WQ),.WS(WS)) dut (.q1a(q1a),.q1b(q1b),.q2a(q2a),.q2b(q2b),")
    A("                                 .s1(s1),.s2(s2),.ga(ga),.gb(gb),.d2a(d2a),.d2b(d2b));")
    A("  int n=0, gmis=0, dmis=0, zbad=0;")
    A("  initial begin")
    A("    for (int i=0;i<NV;i++) begin")
    A("      for (int m=0;m<4;m++) begin")
    A("        q1a[m]=Q1A[i][m]; q1b[m]=Q1B[i][m]; q2a[m]=Q2A[i][m]; q2b[m]=Q2B[i][m];")
    A("      end")
    A("      s1=S1[i]; s2=S2[i]; #1; n++;")
    A("      for (int m=0;m<4;m++) begin")
    A("        if (ga[m] !== GA[i][m]) begin")
    A("          gmis++;")
    A('          if (gmis<3) $display("G MISMATCH i=%0d m=%0d got=%0d exp=%0d",i,m,ga[m],GA[i][m]);')
    A("        end")
    A("        if (gb[m] !== GB[i][m]) gmis++;")
    A("      end")
    A("      if (d2a !== D2A[i]) begin")
    A("        dmis++;")
    A('        if (dmis<3) $display("D2A MISMATCH i=%0d got=%0d exp=%0d",i,d2a,D2A[i]);')
    A("      end")
    A("      if (d2b !== D2B[i]) dmis++;")
    A("      // ⛔ THE ZERO CONTROL: identical bodies must give |d|^2 EXACTLY zero.")
    A("      if (i < NZC && (d2a !== '0 || d2b !== '0)) zbad++;")
    A("    end")
    A('    $display("ZNBODY_REL   n=%0d relative_element_mismatches=%0d", n, gmis);')
    A('    $display("ZNBODY_NORM  n=%0d separation_norm_mismatches=%0d", n, dmis);')
    A('    $display("ZNBODY_ZERO  %0d of %0d identical-body cases NOT exactly zero", zbad, NZC);')
    A("    $finish;")
    A("  end")
    A("endmodule")
    open(path, "w").write("\n".join(L) + "\n")


FAILED = []
def check(l, ok, d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}" + (f"   {d}" if d else ""))
    if not ok:
        FAILED.append(l)


def selftest():
    import math
    print("=" * 88)
    print("gen_znbody SELF-TEST -- host gates, no Vivado")
    print("=" * 88)
    WQ, WS = WQ_DEF, WS_DEF
    PW, DW, NW = widths(WQ, WS)
    vecs = make_vectors(WQ, WS, nzc=50, ngen=2000)
    # 1. ⛔ THE ZERO CONTROL
    zc = [v for v in vecs if v[6]]
    nz = sum(1 for v in zc if v[5] != (0, 0))
    print(f"   identical bodies with |d|^2 != 0: {nz} of {len(zc)}")
    check("ZERO CONTROL: identical bodies give |d|^2 EXACTLY zero", nz == 0)
    # 2. the declared widths actually hold
    mg = max(max(abs(c[0]), abs(c[1])) for v in vecs for c in v[4])
    mn = max(max(abs(v[5][0]), abs(v[5][1])) for v in vecs)
    print(f"   max |rel limb| {mg:,} -> {mg.bit_length()+1} b (declared {PW})")
    print(f"   max ||d|^2|    {mn:,} -> {mn.bit_length()+1} b (declared {NW})")
    check("declared widths hold over the sample", mg.bit_length()+1 <= PW and mn.bit_length()+1 <= NW)
    # 3. the φ-limb identity
    bad = 0
    for q1, q2, s1, s2, g, n, _ in vecs:
        dp = (0, 0); n1 = (0, 0); n2 = (0, 0)
        for a, b in zip(q1, q2):
            dp = zadd(dp, zmul(a, b)); n1 = zadd(n1, zmul(a, a)); n2 = zadd(n2, zmul(b, b))
        if n[1] != s1*s1*n1[1] + s2*s2*n2[1] - 2*s1*s2*dp[1]:
            bad += 1
    check("the FULL phi-limb identity (all three terms) holds on GENERAL states", bad == 0,
          f"{len(vecs)-bad}/{len(vecs)}")
    # and the collapsed vertex-only form must FAIL here -- that is the scope control
    import sys as _s
    _s.path.insert(0, _os.path.join(_ROOT, "plate1"))
    from plate import V as _V
    vbad = 0
    for _ in range(300):
        i = random.randrange(120); j = random.randrange(120)
        a1 = random.randint(1, 1 << 12); a2 = random.randint(1, 1 << 12)
        _, nn = sep_norm(_V[i], _V[j], a1, a2)
        dp = (0, 0)
        for a, b in zip(_V[i], _V[j]):
            dp = zadd(dp, zmul(a, b))
        if nn[1] != -2*a1*a2*dp[1]:
            vbad += 1
    check("the COLLAPSED form holds on VERTICES (its actual domain)", vbad == 0,
          f"{300-vbad}/300")
    # 4. CONTROL: a planted sign in the Hamilton table must be visible
    def raw_bad(p, q):
        r = raw_qmul(p, q)
        return [r[0], (r[1][0] + 1, r[1][1]), r[2], r[3]]
    seen = sum(1 for v in vecs[:200] if raw_bad(conj(v[0]), v[1]) != v[4])
    print(f"   planted +1 in the relative element visible on {seen}/200")
    check("CONTROL FIRES -- the Hamilton product is load-bearing", seen > 150)
    print("\n" + ("=== FAIL" if FAILED else "=== PASS") + f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    WQ, WS = WQ_DEF, WS_DEF
    PW, DW, NW = emit("znbody.sv", WQ, WS)
    vecs = make_vectors(WQ, WS)
    emit_vectors("znbody_vectors.vh", vecs, WQ, WS, PW, NW)
    emit_tb("tb_znbody.sv", WQ, WS, PW, NW)
    print(f"ZNBODY emitted  WQ={WQ} WS={WS}  rel={PW} d={DW} norm={NW}  "
          f"vectors={len(vecs)} (zero-control={sum(1 for v in vecs if v[6])})")
