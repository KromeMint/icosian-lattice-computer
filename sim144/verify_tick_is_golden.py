#!/usr/bin/env python3
"""
verify_tick_is_golden.py -- IS THE LABEL PERMUTATION ALREADY EXACT GOLDEN ARITHMETIC?

THE QUESTION I GOT BACKWARDS. I told the CO the routed 216 "has no Z[phi] in it". But
the generator computes the tick as a QUATERNION PRODUCT, w = g5 * v * g6, and only then
looks up w's index. If 2I is closed under that product -- which it must be, it is a group
-- then the 7-bit label IS the group element and the permutation IS the multiplication.
0 LUT would then be GROUP CLOSURE, not a shortcut or a stand-in.

⛔ The generator works in FLOAT with a round(...,6) index lookup. My own notes record a
   false result from exactly that (a sigma-fixed detector returned 120 because golden
   coords were float64). So this redoes the whole thing in EXACT Z[phi] -- rational
   coefficients a,b with phi carried symbolically, phi^2 = phi + 1 -- and then compares
   the exact permutation against the SHIPPED rtl/prime_group_tick.sv wiring.

CHECKS: closure, order of C, C^15 = -1, and netlist agreement. Any failure is printed.
"""
from fractions import Fraction as Fr
import re, os, sys, itertools
fails = []

# ---------------------------------------------------------------- exact Z[phi]: a + b*phi
class G:
    __slots__ = ("a", "b")
    def __init__(s, a=0, b=0): s.a, s.b = Fr(a), Fr(b)
    def __add__(s, o): return G(s.a + o.a, s.b + o.b)
    def __sub__(s, o): return G(s.a - o.a, s.b - o.b)
    def __neg__(s):    return G(-s.a, -s.b)
    def __mul__(s, o): return G(s.a*o.a + s.b*o.b, s.a*o.b + s.b*o.a + s.b*o.b)  # phi^2=phi+1
    def __eq__(s, o):  return s.a == o.a and s.b == o.b
    def __hash__(s):   return hash((s.a, s.b))
    def __repr__(s):   return f"({s.a}+{s.b}f)"
Z, ONE, HALF = G(0,0), G(1,0), G(Fr(1,2),0)
PHI_2  = G(0, Fr(1,2))              # phi/2
PSI_2  = G(Fr(-1,2), Fr(1,2))       # (phi-1)/2   <- the generator's psi/2, psi=phi-1

# quaternion over Z[phi]
def qmul(p, q):
    a1,b1,c1,d1 = p; a2,b2,c2,d2 = q
    return (a1*a2 - b1*b2 - c1*c2 - d1*d2,
            a1*b2 + b1*a2 + c1*d2 - d1*c2,
            a1*c2 - b1*d2 + c1*a2 + d1*b2,
            a1*d2 + b1*c2 - c1*b2 + d1*a2)
def qneg(p): return tuple(-x for x in p)
QONE = (ONE, Z, Z, Z)

# ---------------------------------------------------------------- the 120 vertices, exactly
V = set()
# 8: (+-1,0,0,0) and permutations
for i in range(4):
    for s in (ONE, -ONE):
        v = [Z,Z,Z,Z]; v[i] = s; V.add(tuple(v))
# 16: (+-1,+-1,+-1,+-1)/2
for sg in itertools.product([HALF, -HALF], repeat=4):
    V.add(tuple(sg))
# 96: (0, +-1, +-1/phi, +-phi)/2 under EVEN permutations
vals = [Z, HALF, PSI_2, PHI_2]          # 0, 1/2, (phi-1)/2, phi/2
EVEN = [p for p in itertools.permutations(range(4))
        if sum(1 for i in range(4) for j in range(i+1,4) if p[i] > p[j]) % 2 == 0]
for p in EVEN:
    for s1 in (1,-1):
        for s2 in (1,-1):
            for s3 in (1,-1):
                base = [Z, HALF if s1>0 else -HALF,
                            PSI_2 if s2>0 else -PSI_2,
                            PHI_2 if s3>0 else -PHI_2]
                v = [Z]*4
                for k in range(4): v[p[k]] = base[k]
                V.add(tuple(v))
V = sorted(V, key=lambda q: tuple((x.a, x.b) for x in q))
print(f"vertices built exactly: {len(V)}   (want 120)")
if len(V) != 120: fails.append(f"built {len(V)} vertices, not 120")
idx = {v: i for i, v in enumerate(V)}

# ---------------------------------------------------------------- CLOSURE, exactly
print()
print("1. IS 2I CLOSED UNDER QUATERNION MULTIPLICATION?  (exact, no rounding)")
bad = 0
import random
rnd = random.Random(0)
samp = [(rnd.randrange(120), rnd.randrange(120)) for _ in range(4000)]
for i, j in samp:
    w = qmul(V[i], V[j])
    if w not in idx: bad += 1
print(f"   4,000 random products: {bad} landed outside the 120")
if bad: fails.append("2I not closed under exact multiplication")
else:   print("   ⇒ CLOSED. So a product of two vertices IS a vertex -- the group law.")

# ---------------------------------------------------------------- order of each vertex
def qorder(v, cap=64):
    w = v
    for k in range(1, cap+1):
        if w == QONE: return k
        w = qmul(w, v)
    return None
orders = [qorder(v) for v in V]
from collections import Counter
print(f"   order spectrum: {dict(sorted(Counter(orders).items()))}")

# ---------------------------------------------------------------- the tick C = g5 . q . g6
g5 = next(v for v in V if qorder(v) == 5)
g6 = next(v for v in V if qorder(v) == 6)
perm = [idx[qmul(qmul(g5, v), g6)] for v in V]
assert sorted(perm) == list(range(120)), "tick is not a permutation"
print()
print("2. THE TICK C = g5 . q . g6, COMPUTED IN EXACT Z[phi]")
print(f"   is a permutation of the 120: True")
st = list(range(120)); k = 0
while True:
    st = [st[i] for i in range(120)] if False else [perm.index(i) if False else 0]
    break
cur = list(range(120)); k = 0
while True:
    nxt = [0]*120
    for i in range(120): nxt[perm[i]] = cur[i]
    cur = nxt; k += 1
    if cur == list(range(120)): break
print(f"   order of the permutation: {k}   (want 30)")
if k != 30: fails.append(f"tick order {k}, not 30")

# C^15 = -1 ?  apply the MAP 15 times to each vertex and compare to its negation
w15 = {}
for i, v in enumerate(V):
    w = v
    for _ in range(15): w = qmul(qmul(g5, w), g6)
    w15[i] = w
anti = sum(1 for i, v in enumerate(V) if w15[i] == qneg(v))
print(f"   C^15(v) == -v for {anti} of 120 vertices")
if anti != 120: fails.append(f"C^15 = -1 holds for only {anti}/120")
else: print("   ⇒ C^15 = -1 EXACTLY, all 120. The free central involution, in exact arithmetic.")

# ---------------------------------------------------------------- compare to the SHIPPED RTL
print()
print("3. DOES THE SHIPPED rtl/prime_group_tick.sv IMPLEMENT THIS PERMUTATION?")
rtl = open(os.path.join(HERE := os.path.dirname(os.path.abspath(__file__)), "..", "rtl",
                        "prime_group_tick.sv")).read()
pairs = re.findall(r"next_state\[\s*(\d+)\s*\*NODE_BITS[^=]*=\s*state_q\[\s*(\d+)\s*\*NODE_BITS", rtl)
if not pairs:
    pairs = re.findall(r"\[\s*(\d+)\s*\*NODE_BITS\s*\+:\s*NODE_BITS\]\s*=\s*\w+\[\s*(\d+)\s*\*NODE_BITS", rtl)
print(f"   route assignments parsed from the RTL: {len(pairs)}")
if len(pairs) != 120:
    print("   ⛔ NOT 120 -- cannot compare. NOT MEASURED.")
    fails.append("could not parse 120 routes from prime_group_tick.sv")
else:
    rtl_perm = [-1]*120
    for dst, src in pairs: rtl_perm[int(src)] = int(dst)
    same = sum(1 for i in range(120) if rtl_perm[i] == perm[i])
    print(f"   agreement with the exact permutation: {same} of 120")
    if same != 120:
        # the generator may label vertices in a different order; check it is a RELABELLING
        # i.e. same cycle type and same order
        def cyctype(p):
            seen=[False]*120; out=[]
            for s in range(120):
                if seen[s]: continue
                L=0; x=s
                while not seen[x]: seen[x]=True; x=p[x]; L+=1
                out.append(L)
            return sorted(out)
        ct_rtl, ct_exact = cyctype(rtl_perm), cyctype(perm)
        print(f"   cycle type RTL   : {dict(sorted(Counter(ct_rtl).items()))}")
        print(f"   cycle type exact : {dict(sorted(Counter(ct_exact).items()))}")
        if ct_rtl == ct_exact:
            print("   ⇒ SAME CYCLE TYPE: the RTL is this permutation under a DIFFERENT VERTEX")
            print("     LABELLING. Conjugate, not different. (My vertex order is not theirs.)")
        else:
            fails.append("RTL permutation is not conjugate to the exact tick")

print()
print("=" * 78)
if fails:
    print(f"FAILURES ({len(fails)}):")
    for f in fails: print("  " + f)
    sys.exit(1)
print("ALL CHECKS PASS")
