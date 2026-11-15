#!/usr/bin/env python3
"""
verify_tick_pure.py -- the tick verified in PURE FRAMEWORK ARITHMETIC. No Fraction, no float.

⛔ WHY THIS REPLACES verify_tick_golden.py's arithmetic. I used fractions.Fraction for the
   rational coefficients of a + b*phi, because the 120 vertices have halves in them. The CO
   flagged it -- for the second time this watch. And golden_seam_node.sv had already shown
   the right answer: "words 0..7 = four Z[phi] pairs, word 8 = scale s" and the scale word
   PASSES THROUGH. THE NINTH WORD IS THE DENOMINATOR. The machine never holds a fraction;
   it holds an integer quaternion and a scale.

   So: carry V = 2v. Every coordinate is then an INTEGER pair (a,b) meaning a + b*phi.
   A product of two scale-2 icosians is 4*(v1 v2) = 2*(2 v1 v2), so the renormalised result
   is V1*V2 / 2 -- and that halving is EXACT in integers, because the icosians are a ring.
   That exactness is itself checked below; it is not assumed.

   NOTHING in this file leaves the integers. assert-guarded: any non-integer is a failure.
"""
import itertools, random, re, os, sys
from collections import Counter
fails = []

# ------------------------------------------------- Z[phi] with INTEGER coefficients only
def gadd(u, v): return (u[0]+v[0], u[1]+v[1])
def gsub(u, v): return (u[0]-v[0], u[1]-v[1])
def gneg(u):    return (-u[0], -u[1])
def gmul(u, v):                                   # phi^2 = phi + 1
    a, b = u; c, d = v
    return (a*c + b*d, a*d + b*c + b*d)
def ghalf(u):                                     # exact halving, or raise
    a, b = u
    if a % 2 or b % 2: raise ValueError(f"not halvable: {u}")
    return (a // 2, b // 2)
GZ, G1 = (0, 0), (1, 0)
PHI, PSI = (0, 1), (1, -1)                        # phi ; psi = 1 - phi
def gnorm(u): a, b = u; return a*a + a*b - b*b    # N(a+b phi), integer

# quaternion over Z[phi], all integer
def qmul(p, q):
    a1,b1,c1,d1 = p; a2,b2,c2,d2 = q
    return (gsub(gsub(gsub(gmul(a1,a2), gmul(b1,b2)), gmul(c1,c2)), gmul(d1,d2)),
            gadd(gadd(gadd(gmul(a1,b2), gmul(b1,a2)), gmul(c1,d2)), gneg(gmul(d1,c2))),
            gadd(gadd(gadd(gmul(a1,c2), gneg(gmul(b1,d2))), gmul(c1,a2)), gmul(d1,b2)),
            gadd(gadd(gadd(gmul(a1,d2), gmul(b1,c2)), gneg(gmul(c1,b2))), gmul(d1,a2)))
def qneg(p):  return tuple(gneg(x) for x in p)
def qhalf(p): return tuple(ghalf(x) for x in p)
def qnorm(p): 
    n = GZ
    for x in p: n = gadd(n, gmul(x, (x[0], x[1])) if False else gmul(x, x))
    return n

# ------------------------------- the 120 vertices at SCALE 2 (V = 2v), integers throughout
# 2v coordinates come from: 2*0=0, 2*(+-1)=+-2, 2*(+-1/2)=+-1, 2*(+-phi/2)=+-phi,
#                           2*(+-(phi-1)/2)=+-(phi-1)
TWO   = (2, 0)
HALF2 = (1, 0)          # 2 * 1/2
PHI2_ = (0, 1)          # 2 * phi/2       = phi
PSI2_ = (-1, 1)         # 2 * (phi-1)/2   = phi-1
V = set()
for i in range(4):                                   # 8 units: (+-1,0,0,0) -> (+-2,0,0,0)
    for s in (TWO, gneg(TWO)):
        v = [GZ]*4; v[i] = s; V.add(tuple(v))
for sg in itertools.product([HALF2, gneg(HALF2)], repeat=4):   # 16: (+-1,+-1,+-1,+-1)/2
    V.add(tuple(sg))
EVEN = [p for p in itertools.permutations(range(4))
        if sum(1 for i in range(4) for j in range(i+1,4) if p[i] > p[j]) % 2 == 0]
for p in EVEN:                                        # 96: (0,+-1,+-1/phi,+-phi)/2
    for s1 in (1,-1):
        for s2 in (1,-1):
            for s3 in (1,-1):
                base = [GZ,
                        HALF2 if s1>0 else gneg(HALF2),
                        PSI2_ if s2>0 else gneg(PSI2_),
                        PHI2_ if s3>0 else gneg(PHI2_)]
                v = [GZ]*4
                for k in range(4): v[p[k]] = base[k]
                V.add(tuple(v))
V = sorted(V)
print(f"vertices at scale 2, INTEGER coefficients only: {len(V)}  (want 120)")
if len(V) != 120: fails.append(f"{len(V)} vertices, not 120")
# every coefficient must be an int
assert all(isinstance(c, int) for v in V for x in v for c in x), "a non-integer leaked in"
print("  all 480 coefficient pairs are Python ints -- no Fraction, no float   [asserted]")

# norm of a scale-2 unit quaternion must be 4 = (4,0)
nz = Counter(qnorm(v) for v in V)
print(f"  norm spectrum at scale 2: {dict(nz)}   (want {{(4,0): 120}})")
if dict(nz) != {(4,0): 120}: fails.append(f"norms wrong: {dict(nz)}")

idx = {v: i for i, v in enumerate(V)}

# ------------------------------------------------- closure, with the EXACT halving checked
print()
print("1. CLOSURE IN PURE INTEGER ARITHMETIC (product then exact halve)")
rnd = random.Random(0); bad = unhalvable = 0
for _ in range(4000):
    i, j = rnd.randrange(120), rnd.randrange(120)
    prod = qmul(V[i], V[j])                   # scale 4
    try: w = qhalf(prod)                      # back to scale 2 -- must be EXACT
    except ValueError: unhalvable += 1; continue
    if w not in idx: bad += 1
print(f"   4,000 products: {unhalvable} not exactly halvable, {bad} outside the 120")
if unhalvable: fails.append("a product was not exactly halvable -> not a ring element")
if bad:        fails.append("closure failed")
if not (unhalvable or bad):
    print("   ⇒ CLOSED, and the halving is ALWAYS exact. The scale word is sufficient;")
    print("     a fraction is never needed. This is what word 8 of the seam node is for.")

# ------------------------------------------------- the tick, pure integers
def qorder(v, cap=64):
    w = v; one = (TWO, GZ, GZ, GZ)            # 2*1 at scale 2
    for k in range(1, cap+1):
        if w == one: return k
        w = qhalf(qmul(w, v))
    return None
g5 = next(v for v in V if qorder(v) == 5)
g6 = next(v for v in V if qorder(v) == 6)
def C(v): return qhalf(qhalf(qmul(qmul(g5, v), g6)))   # two halvings: g5*v*g6 is scale 8
perm = [idx[C(v)] for v in V]
print()
print("2. THE TICK C = g5.q.g6, PURE INTEGER Z[phi]")
print(f"   is a permutation: {sorted(perm) == list(range(120))}")
cur = list(range(120)); k = 0
while True:
    nxt = [0]*120
    for i in range(120): nxt[perm[i]] = cur[i]
    cur = nxt; k += 1
    if cur == list(range(120)): break
print(f"   order: {k}  (want 30)")
if k != 30: fails.append(f"order {k}")
anti = 0
for i, v in enumerate(V):
    w = v
    for _ in range(15): w = C(w)
    if w == qneg(v): anti += 1
print(f"   C^15(v) == -v for {anti} of 120")
if anti != 120: fails.append(f"C^15 = -1 only {anti}/120")
else: print("   ⇒ C^15 = -1 EXACTLY, in integers. No Fraction anywhere in this file.")

# ------------------------------------------------- golden norm, pure
print()
print("3. THE GOLDEN NORM, PURE -- N(uv) = N(u)N(v) and N(phi^n) = (-1)^n")
m = sum(1 for _ in range(2000)
        if (lambda u, v: gnorm(gmul(u, v)) != gnorm(u)*gnorm(v))(
            (rnd.randint(-9,9), rnd.randint(-9,9)), (rnd.randint(-9,9), rnd.randint(-9,9))))
print(f"   N(uv) != N(u)N(v) failures over 2,000 random pairs: {m}")
if m: fails.append("norm not multiplicative")
p = G1; ok = True
for n in range(1, 31):
    p = gmul(p, PHI)
    if gnorm(p) != (-1)**n: ok = False
print(f"   N(phi^n) == (-1)^n for n=1..30: {ok}")
if not ok: fails.append("norm ladder failed")
print(f"   N(phi)={gnorm(PHI)}  N(psi)={gnorm(PSI)}   (both -1 => both units)")

print()
print("=" * 78)
if fails:
    print(f"FAILURES ({len(fails)}):"); [print("  " + f) for f in fails]; sys.exit(1)
print("ALL CHECKS PASS -- pure integer Z[phi]. No fractions, no floats, scale carried as")
print("an explicit factor exactly as golden_seam_node.sv's word 8 does.")
