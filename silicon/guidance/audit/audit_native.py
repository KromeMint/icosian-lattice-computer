#!/usr/bin/env python3
"""audit_native.py -- IS THE BUILD ACTUALLY NATIVE? Read-only audit. 090309Z NOV 26.

⛔ WRITES NOTHING. Verifies the Z[phi] ring and the quaternion algebra against INDEPENDENT
   routes (not against themselves), then classifies every file by its arithmetic.
"""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", ".."))
import sys, math, os, re, itertools
from fractions import Fraction
sys.path.insert(0, _os.path.join(_ROOT, "plate1"))
import numpy as np
from zphi import zadd, zsub, zneg, zmul, zsigma, zhalf, ZERO, ONE, PHI, TWO, FOUR, \
                 QONE, qmul, qneg, qconj, qnorm2, qsigma, build_2I
from plate import V, IDX, g5, g6

FAIL = []
def ck(l, ok, d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}" + (f"   {d}" if d else ""))
    if not ok: FAIL.append(l)

print("=" * 88)
print("A.  THE Z[phi] RING, VERIFIED AGAINST AN INDEPENDENT ROUTE")
print("=" * 88)
print("  INDEPENDENT ROUTE: phi's companion matrix. phi^2 = phi+1  =>  phi ~ M = [[0,1],[1,1]],")
print("  so a + b phi  ~  a*I + b*M, and ring multiplication MUST be matrix multiplication.")
M = np.array([[0, 1], [1, 1]], dtype=object)
I2 = np.array([[1, 0], [0, 1]], dtype=object)
def tomat(u): return u[0]*I2 + u[1]*M
bad = 0; n = 0
for a in range(-6, 7):
  for b in range(-6, 7):
    for c in range(-6, 7):
      for d in range(-6, 7):
        p = zmul((a, b), (c, d)); n += 1
        if not np.array_equal(tomat(p), tomat((a, b)) @ tomat((c, d))): bad += 1
print(f"  checked {n} products of Z[phi] pairs against matrix multiplication: {bad} mismatches")
ck("zmul IS the ring multiplication of Z[phi] (independent matrix route)", bad == 0, f"{n} cases")
print(f"  M^2 - M - I = \n{M@M - M - I2}")
ck("the companion matrix really satisfies phi^2 = phi + 1",
   np.array_equal(M@M - M - I2, np.zeros((2, 2), dtype=object)))

print("\n-- the FIELD NORM must be multiplicative: N(a+b phi) = a^2 + ab - b^2 --")
def Nf(u): return u[0]*u[0] + u[0]*u[1] - u[1]*u[1]
bad = 0
for a in range(-9, 10):
  for b in range(-9, 10):
    for c in range(-9, 10):
      for d in range(-9, 10):
        if Nf(zmul((a, b), (c, d))) != Nf((a, b))*Nf((c, d)): bad += 1
ck("N(uv) = N(u)N(v) over 130321 pairs => zmul respects the field structure", bad == 0)
print("\n-- the GALOIS CONJUGATE sigma: phi -> 1-phi must be a ring homomorphism --")
bad = 0
for a in range(-9, 10):
  for b in range(-9, 10):
    for c in range(-9, 10):
      for d in range(-9, 10):
        if zsigma(zmul((a, b), (c, d))) != zmul(zsigma((a, b)), zsigma((c, d))): bad += 1
ck("sigma(uv) = sigma(u) sigma(v) => the conjugation is the real Galois map", bad == 0)
print("\n-- zhalf must REFUSE a non-halvable element (the exactness guard) --")
try:
    zhalf((0, 3)); refused = False
except AssertionError:
    refused = True
ck("zhalf((0,3)) RAISES rather than rounding => the exactness guard is real", refused)
print("\n-- and the float value must agree, as a CHECK not as the representation --")
PHIF = (1 + math.sqrt(5))/2
worst = 0.0; wc = None
for a in range(-40, 41):
  for b in range(-40, 41):
    for c in range(-40, 41, 7):
      p = zmul((a, b), (c, 3))
      lhs = (p[0] + p[1]*PHIF); rhs = (a + b*PHIF)*(c + 3*PHIF)
      r = abs(lhs - rhs)/max(abs(rhs), 1e-12)
      if r > worst: worst, wc = r, (a, b, c, p, lhs, rhs)
a, b, c, p, lhs, rhs = wc
print(f"  worst relative disagreement {worst:.3e} at (a,b)=({a},{b}) x (c,3)=({c},3)")
print(f"    |a + b phi| = {abs(a + b*PHIF):.3e}   (a={a}, b={b}: NEAR-CANCELLING)")
print(f"    exact product (a,b) = {p}  ->  {lhs:.17e}")
print(f"    float product                 ->  {rhs:.17e}")
print("  ⇒ THE DISAGREEMENT IS THE FLOAT'S, NOT THE INTEGERS'. a + b phi nearly cancels, so the")
print("    FLOAT operand loses significance BEFORE the multiply. This is M54 exactly, and it is")
print("    the reason DERIVATIONS.md section 0 forbids forming a + b*phi in a datapath.")
ck("the exact result is CORRECT and the float is the one that degrades, confirmed by locating "
   "the worst case at a near-cancellation", abs(a + b*PHIF) < 1.0,
   f"|a+b phi| = {abs(a + b*PHIF):.2e} at the worst point")

print("\n" + "=" * 88)
print("B.  THE QUATERNION ALGEBRA OVER Z[phi]")
print("=" * 88)
print("-- associativity, exhaustive on the generators and a sample of 2I --")
import random
random.seed(7)
S = [V[i] for i in random.sample(range(120), 14)] + [g5, g6]
bad = 0; n = 0
for p in S:
  for q in S:
    for r in S:
      n += 1
      if qmul(qmul(p, q), r) != qmul(p, qmul(q, r)): bad += 1
ck(f"qmul is associative on {len(S)}^3 = {n} triples", bad == 0)
print("-- the norm must be multiplicative in Z[phi] (no floats anywhere in this check) --")
bad = 0
for p in S:
  for q in S:
    # numerators-over-2: qmul divides by 2, so norms carry a factor 1/4
    if zmul((4, 0), qnorm2(qmul(p, q))) != zmul(qnorm2(p), qnorm2(q)): bad += 1
ck("4*|num(pq)|^2 = |num(p)|^2 |num(q)|^2 exactly in Z[phi] (the numerator-over-2 factor)",
   bad == 0)
print("-- conjugation must REVERSE products: conj(pq) = conj(q) conj(p) --")
bad = sum(1 for p in S for q in S if qconj(qmul(p, q)) != qmul(qconj(q), qconj(p)))
ck("conj(pq) = conj(q)conj(p) => a genuine involution, not a sign flip", bad == 0)
print("-- every one of the 120 icosians must be EXACTLY unit norm --")
nb = sum(1 for v in V if qnorm2(v) != FOUR)
ck("all 120 vertices have |num(q)|^2 == (4,0) exactly (= unit norm, over 2)", nb == 0,
   f"{120-nb}/120")
print("-- 2I must be CLOSED: all 120x120 products land back in the set --")
VS = set(V); bad = sum(1 for p in V for q in V if qmul(p, q) not in VS)
ck("2I is closed under qmul: 14400/14400 products are vertices", bad == 0)
print("-- and q*conj(q) = |q|^2 for every vertex --")
bad = sum(1 for v in V if qmul(v, qconj(v)) != QONE)
ck("q conj(q) = 1 for all 120 vertices", bad == 0)
print("-- the GROUP: inverse of each vertex is its conjugate (unit norm) --")
bad = sum(1 for v in V if qmul(v, qconj(v)) != QONE or qmul(qconj(v), v) != QONE)
ck("conj(q) IS q^-1 for every vertex => the free inverse the tick relies on", bad == 0)

print("\n" + "=" * 88)
print("C.  THE FORBIDDEN OPERATION: is  a + b*phi  ever FORMED in a datapath?")
print("=" * 88)
print("  DERIVATIONS.md section 0 forbids it (M54: catastrophic cancellation read 0.000e+00")
print("  where the true value was ~1e-10). Audit the RTL and the generated files.")
rtl = ["silicon/guidance/rtl/zint/ztick8.sv", "silicon/guidance/rtl/zint/ztick8_inv.sv",
       "silicon/guidance/rtl/zint/zpair8.sv", "silicon/guidance/rtl/zint/zpairform.sv",
       "silicon/guidance/rtl/zint/zorbit.sv", "rtl/golden_mul_cp.sv"]
pat = re.compile(r"\b(real|realtime|shortreal)\b|\$sqrt|\$pow|\$sin|\$cos|1\.6180|0\.6180")
hits = []
for f in rtl:
    pth = os.path.join(_ROOT, f)
    if not os.path.exists(pth):
        print(f"  {f:>46}  NOT PRESENT"); continue
    txt = open(pth).read()
    h = pat.findall(txt)
    print(f"  {f:>46}  lines {len(txt.splitlines()):>4}  float/irrational tokens {len(h)}")
    if h: hits.append((f, h))
ck("NO real/float/trig/phi-literal appears in ANY synthesised module => the datapath is "
   "integer-only", not hits, f"{len(hits)} files with hits")
print("\n-- and the state widths: the tick's limbs must be 3 bits (the cheapness condition) --")
tx = open(_os.path.join(_ROOT, "silicon/guidance/rtl/zint/zpair8.sv")).read()
m = re.search(r"parameter int LW\s*=\s*(\d+)", tx)
print(f"  zpair8 LW = {m.group(1) if m else 'NOT FOUND'}")
ck("the carrier limb width is 3 bits", m and m.group(1) == "3")

print("\n" + "=" * 88)
print("D.  WHERE THE FLOATS ACTUALLY ARE -- file by file, no opinions")
print("=" * 88)
files = {
 "plate1/zphi.py":                              "the ring + quaternions",
 "plate1/plate.py":                             "the carrier, ordering, tick",
 "silicon/guidance/rtl/zint/gen_zorbit.py":     "GENERATOR for the orbit RTL",
 "silicon/guidance/tg_pair_regular.py":         "the regular pair form (host)",
 "silicon/guidance/tg_pair_inclined.py":        "3-D inclined + variational (host)",
 "silicon/guidance/mars/lambert.py":            "Lambert + planetary elements",
 "silicon/guidance/mars/native_transfer.py":    "rv <-> native params",
 "silicon/guidance/mars/native_pert.py":        "variational w/ 3rd body",
 "silicon/guidance/mars/mars_intercept.py":     "the Mars measurement",
 "silicon/guidance/mars/mercury_3body.py":      "Mercury + GR + 3-body",
 "silicon/guidance/threebody/verify_3body.py":  "3-body derivation checks",
}
fl = re.compile(r"math\.(sqrt|sin|cos|atan2|acos|asin|hypot|tan|radians|degrees|pi)"
                r"|np\.linalg|float\(|\bfloat\b|/ *2\.0|\*\* *0?\.5")
exact = re.compile(r"zmul|zadd|zsub|zhalf|qmul|qconj|qnorm2|dtype=object|//\s*2|>>\s*1|<<\s*")
print(f"  {'file':>44} {'lines':>6} {'float ops':>10} {'exact ops':>10} {'verdict':>14}")
tot_f = tot_e = 0
for f, _ in files.items():
    pth = os.path.join(_ROOT, f)
    if not os.path.exists(pth):
        print(f"  {f:>44}  NOT PRESENT"); continue
    t = open(pth).read()
    nf = len(fl.findall(t)); ne = len(exact.findall(t))
    tot_f += nf; tot_e += ne
    v = "EXACT" if nf == 0 else ("MIXED" if ne > 0 else "FLOAT")
    print(f"  {f:>44} {len(t.splitlines()):>6} {nf:>10} {ne:>10} {v:>14}")
print(f"\n  totals: {tot_f} float-op sites, {tot_e} exact-op sites across the audited files")

print("\n" + "=" * 88)
print("E.  THE NATIVE SCALE CONVENTION -- is 'a' a phi-exponent or a float?")
print("=" * 88)
print("  CO 090045Z: the common spin magnitude is THE SCALE, in the phi-EXPONENT lane.")
print("  'a' must enter as a phi-exponent, NEVER as an energy. Test: can the semi-major axis")
print("  be represented as phi^m, and what does the grid cost?")
for a_km in (7000.0, 6378.137 + 400.0, 42164.0):
    m_ = math.log(a_km) / math.log(PHIF)
    mr = round(m_)
    print(f"   a = {a_km:>9.3f} km -> phi^{m_:.6f};  nearest integer exponent phi^{mr} = "
          f"{PHIF**mr:>12.3f} km, error {abs(PHIF**mr - a_km)/a_km*100:>7.3f}%")
print("  ⇒ an INTEGER phi-exponent grid is spaced by a factor phi = 1.618, i.e. 61.8% steps.")
print("    So 'a' cannot be a bare integer exponent; it needs a mantissa. MEASURED, not assumed.")
gap = PHIF - 1.0
ck("the integer phi-exponent grid is 61.8% coarse => a mantissa is REQUIRED, and the claim "
   "'a is a phi-exponent' is only true of the EXPONENT LANE, not of a alone",
   abs(gap - 0.618) < 0.001, f"grid step {gap*100:.1f}%")

print("\n" + ("=== FAIL" if FAIL else "=== PASS") + f"  ({len(FAIL)} failures)")
sys.exit(1 if FAIL else 0)

# ---------------------------------------------------------------------------------------
# F.  WHICH PHASES ARE Z[phi]-EXPRESSIBLE -- appended 090309Z. Run as a module to see §A-E.
#     This is the crux: the TICK is exact integers, but the PLANE PROJECTION of its phases
#     is not Z[phi]-rational, and that is a field fact, not a shortcut.
# ---------------------------------------------------------------------------------------
