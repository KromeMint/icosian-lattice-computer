#!/usr/bin/env python3
"""
tickstack.py -- THE TOP STACK, added to the working plate.

WHAT THE STACK IS FOR, and it is not bookkeeping:

A node's value is  numerator / 2^s  -- four golden pairs of integers, plus one
integer s. Each tick multiplies by TWO constants (g5 on the left, g6 on the
right), each of which is itself a numerator over 2. So every tick ADDS 2 to s
and doubles the coefficients twice, while the VALUE IS UNCHANGED. Left alone,
the numerator grows without bound: `golden_norm.sv` says it directly --
"unnormalized C^30 needs 61 bits".

`golden_norm` is the fix, and it is exact: IF all eight lanes are even AND not
all zero, arithmetic-shift every lane right and DECREMENT s. Value identical,
numerator halved. `golden_norm_full` cascades K=8 of those in one combinational
path -- "Icosian ticks need 1-2".

⇒ THE STACK, bottom to top, as the repo builds it:
     golden_mul / golden_mul_cp     the phi^2 = phi+1 rule; _cp folds a CONSTANT
                                    operand into parameters (a literal in the
                                    source -- which is why it costs 0 DSP)
     golden_add
     golden_qmul_lc / _rc           two-sided tick, g5 LEFT const, g6 RIGHT const
     golden_norm -> _norm_full      GROWTH CONTROL: pays the numerator into s
     golden_tick_const              = lc + rc + norm_full : one complete tick
     golden_machine_const           scans the 120 nodes, one per clock
     golden_seam -> _node -> _plate -> golden_carrier    the 12-scale tower

⇒ AND THE POINT: my `plate.py` multiplies unit quaternions and divides by 2
  exactly, which works ONLY because unit x unit = unit. It can permute group
  elements. IT CANNOT TICK DATA. This stack is what makes the tick survive an
  arbitrary operand in fixed-width integers.

PREDICTIONS, before the run:
  - normalisation leaves the value bit-exact (compared as num1*2^s2 == num2*2^s1)
  - s rises by 2 per tick and the normaliser returns 1-2, so s stays bounded
  - unnormalised, the numerator reaches ~61 bits by tick 30 (his figure)
  - normalised, it stays inside W=32
  - C^30 returns arbitrary data exactly, not just carrier elements

Every print is a fact.
"""
from collections import Counter

from golden import gadd, gsub, gmul, ZERO, ONE, PHI
from plate_core import V, IDX, N, orders

# --------------------------------------------------------- the datapath

def qmul_raw(p, q):
    """Hamilton product, NO division. The halves go into s."""
    w1, x1, y1, z1 = p
    w2, x2, y2, z2 = q
    w = gsub(gsub(gsub(gmul(w1, w2), gmul(x1, x2)), gmul(y1, y2)), gmul(z1, z2))
    x = gadd(gsub(gadd(gmul(w1, x2), gmul(x1, w2)), gmul(z1, y2)), gmul(y1, z2))
    y = gadd(gadd(gsub(gmul(w1, y2), gmul(x1, z2)), gmul(y1, w2)), gmul(z1, x2))
    z = gadd(gsub(gadd(gmul(w1, z2), gmul(x1, y2)), gmul(y1, x2)), gmul(z1, w2))
    return (w, x, y, z)


def lanes(q):
    """The eight integer lanes of a golden quaternion."""
    return [c[i] for c in q for i in (0, 1)]


def golden_norm(q, s):
    """One dyadic step, exactly as rtl/golden_norm.sv:
    if all eight lanes are even and not all zero, shift each lane and s -= 1."""
    L = lanes(q)
    all_even = all(v % 2 == 0 for v in L)
    all_zero = all(v == 0 for v in L)
    did = all_even and not all_zero
    if not did:
        return q, s, False
    return tuple((c[0] >> 1, c[1] >> 1) for c in q), s - 1, True


def golden_norm_full(q, s, K=8):
    """rtl/golden_norm_full.sv -- K cascaded steps. Returns how many fired."""
    n = 0
    for _ in range(K):
        q, s, did = golden_norm(q, s)
        if did:
            n += 1
    return q, s, n


def bits(q):
    """Width needed for the widest lane, signed."""
    return max((abs(v).bit_length() for v in lanes(q)), default=0)


def value_eq(q1, s1, q2, s2):
    """num1/2^s1 == num2/2^s2, compared in exact integers only."""
    if s1 >= s2:
        k = s1 - s2
        return all(q1[i] == (q2[i][0] << k, q2[i][1] << k) for i in range(4))
    k = s2 - s1
    return all((q1[i][0] << k, q1[i][1] << k) == q2[i] for i in range(4))


# --------------------------------------------------------- the two generators, as the RTL holds them

G5 = V[next(n for n in range(N) if orders[n] == 5)]     # golden_qmul_lc constant
G6 = V[next(n for n in range(N) if orders[n] == 6)]     # golden_qmul_rc constant


def tick_raw(q, s):
    """golden_tick WITHOUT the normaliser: lc then rc. s += 2."""
    return qmul_raw(qmul_raw(G5, q), G6), s + 2


def tick(q, s, K=8):
    """golden_tick_const: qmul_lc -> qmul_rc -> golden_norm_full."""
    q, s = tick_raw(q, s)
    q, s, nsteps = golden_norm_full(q, s, K)
    return q, s, nsteps


# --------------------------------------------------------- measurements

print("=== THE GENERATORS THE RTL HARDCODES ===")
print(f"  g5 (golden_qmul_lc) numerator : {tuple(G5)}")
print(f"  g6 (golden_qmul_rc) numerator : {tuple(G6)}")

print()
print("=== 1. DOES NORMALISATION CHANGE THE VALUE? ===")
samples = [V[0], V[7], V[61], V[119],
           ((5, 3), (-2, 7), (0, 0), (11, -4)),      # arbitrary DATA, not a carrier element
           ((1024, 512), (256, -128), (64, 32), (0, 0))]
for q in samples:
    qn, sn, k = golden_norm_full(q, 0)
    print(f"  {str(tuple(q)):>52s}  s 0 -> {sn:3d}  steps {k}  value identical {value_eq(q, 0, qn, sn)}")

print()
print("=== 2. s AND BIT GROWTH OVER 30 TICKS, NORMALISED vs NOT ===")
print("        ----- normalised -----    ----- unnormalised -----")
print("  tick    s   bits  norm-steps        s   bits")
qn, sn = V[7], 0
qr, sr = V[7], 0
steps = []
for t in range(1, 31):
    qn, sn, k = tick(qn, sn)
    qr, sr = tick_raw(qr, sr)
    steps.append(k)
    if t in (1, 2, 3, 5, 10, 15, 20, 25, 29, 30):
        print(f"  {t:4d}  {sn:3d}  {bits(qn):5d}  {k:10d}      {sr:4d}  {bits(qr):5d}")
print(f"  norm-steps per tick, distribution : {dict(sorted(Counter(steps).items()))}   (his note: 1-2)")
print(f"  unnormalised width at tick 30     : {bits(qr)} bits   (golden_norm.sv says 61)")
print(f"  normalised width, max over 30     : held inside W=32 : {bits(qn) <= 32}")
print(f"  normalised and unnormalised agree in VALUE at tick 30 : {value_eq(qn, sn, qr, sr)}")

print()
print("=== 3. DOES THE LOOP CLOSE ON ARBITRARY DATA, NOT JUST CARRIER ELEMENTS? ===")
cases = {
    "carrier node 7": V[7],
    "arbitrary data": ((5, 3), (-2, 7), (0, 0), (11, -4)),
    "integer data": ((3, 0), (1, 0), (4, 0), (1, 0)),
    "phi-only": ((0, 1), (0, 0), (0, 0), (0, 0)),
}
for name, q0 in cases.items():
    q, s = q0, 0
    fold = ret = None
    maxb = bits(q0)
    for t in range(1, 31):
        q, s, _ = tick(q, s)
        maxb = max(maxb, bits(q))
        if t == 15:
            neg = tuple((-c[0], -c[1]) for c in q0)
            fold = value_eq(q, s, neg, 0)
        if t == 30:
            ret = value_eq(q, s, q0, 0)
    print(f"  {name:16s} C^15 == -q0 : {str(fold):5s}   C^30 == q0 : {str(ret):5s}   max lane width {maxb:2d} bits   final s {s}")

print()
print("=== 4. WHERE THE COST GOES: one tick, counted ===")
print("  golden_qmul_lc : 16 golden_mul_cp + 12 golden_add   (g5 a SOURCE LITERAL)")
print("  golden_qmul_rc : 16 golden_mul_cp + 12 golden_add   (g6 a SOURCE LITERAL)")
print("  golden_norm_full: 8 x golden_norm = 8 x (8 even-tests + 8 shifts + 1 decrement)")
print("  => per tick 128 int-mult + 144 int-add + up to 64 shifts")
print("  the shifts are the price of staying in W bits, and they are paid in s.")

print()
print("=== NEGATIVE CONTROLS ===")
# a normaliser that does not check all_zero would spin forever on zero
qz = (ZERO, ZERO, ZERO, ZERO)
qn2, sn2, k2 = golden_norm_full(qz, 0)
print(f"  all-zero input: steps fired {k2}, s {sn2}  (all_zero guard must stop it)")
# an ODD lane must block the shift even if the other seven are even
qodd = ((2, 2), (2, 2), (2, 2), (2, 3))
_, s3, k3 = golden_norm_full(qodd, 0)
print(f"  one odd lane of eight: steps fired {k3}  (must be 0 -- the AND is the point)")
qeven = ((2, 2), (2, 2), (2, 2), (2, 2))
_, s4, k4 = golden_norm_full(qeven, 0)
print(f"  same but all even    : steps fired {k4}")
# K too small must leave growth behind
q5, s5 = V[7], 0
for _ in range(30):
    q5, s5 = tick_raw(q5, s5)
    q5, s5, _ = golden_norm_full(q5, s5, K=0)
print(f"  K=0 (normaliser disabled) at tick 30 : {bits(q5)} bits   s {s5}")
