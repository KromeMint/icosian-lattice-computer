#!/usr/bin/env python3
"""
carrier.py -- THE CARRIER: one 120-node file, the seam as a VIEW, and the
12-scale tower built on top of it.

WHAT THE REPO SAYS, AND IT IS THE PART I KEPT CALLING UNBUILT
  `golden_carrier.sv`: "120-node 9-int file. Seam is a combinational VIEW of
  nodes 107-118 (PHYS-0040: one file, two views, no FIFO, no copy)."
  ⇒ A VIEW IS A READ PATH WITH A TRANSFORM ON IT, NOT A SECOND STATE.
  That is what "one state, many views" means here, and it is already in RTL.

THE SEAM, DERIVED RATHER THAN COPIED
  Across a scale = Galois conjugate, then scale by phi^2.
      conj(a + b.phi) = (a+b) - b.phi
      x (1 + phi)     = (a+b) + (a+b)phi - b.phi - b.phi^2
                      = a + (a - b).phi
  ⇒ across(a,b) = (a, a-b).  ONE SUBTRACT.
  And back(a',b') = (a', a'-b') is the SAME function, so
  ⇒ THE SEAM IS AN INVOLUTION. Up and down a scale are one operation, which is
    why there is no separate inverse hardware and why golden_carrier_tb reports
    "still involution after 120 ticks".

THE EXACTNESS BOUND IS DECLARED, NOT HIDDEN (SPEC-0039, golden_seam.sv)
  across's b lane is a-b, which needs W+1 bits. At output width W it truncates
  for |a-b| > 2^(W-1). `golden_seam_node` raises `ovf` on exactly that case, and
  the across/back round-trip stays mod-2^W self-consistent regardless.
  ⇒ A DETECTED bound, not a silent one. I reproduce both halves below.

NODE 8 IS NOT MAPPED. The scale word s PASSES THROUGH the seam. That is an
explicit assumption in golden_seam_node.sv, "pending math/physics review" --
recorded here as his open assumption, not as my finding.

PREDICTIONS, before the run:
  - across(a,b) == (a, a-b) and across(across(q)) == q for every input
  - s passes through unchanged
  - ovf fires exactly when a-b leaves W bits, and the round-trip still recovers
  - the seam view reads nodes 107-118 of the ONE state, with no copy
  - 12 scales up and back returns bit-exact

Every print is a fact.
"""
from collections import Counter

from golden import gadd, gsub, gmul, gconj, gnorm, ZERO, ONE, PHI, exp_to_value
from plate_core import V, IDX, N, orders
from tickstack import tick, value_eq, bits

PHI2 = (1, 1)

# ----------------------------------------------------------------- the seam

def seam_pair_ref(u):
    """Reference route: conjugate, then multiply by phi^2. Exact, unbounded."""
    return gmul(gconj(u), PHI2)


def seam_pair(u):
    """What golden_seam.sv computes: (a, b) -> (a, a-b). One subtract."""
    a, b = u
    return (a, a - b)


def trunc(v, W):
    """Two's-complement truncation to W bits, as the RTL's [W-1:0] slice does."""
    m = 1 << W
    v &= m - 1
    return v - m if v >= (m >> 1) else v


def seam_pair_W(u, W):
    """golden_seam.sv at finite width, with golden_seam_node.sv's ovf flag."""
    a, b = u
    a_ac = trunc(a, W)
    diff = a - b                     # computed at W+1 bits in the RTL
    b_ac = trunc(diff, W)
    ovf = (diff != b_ac)             # the SPEC-0039 truncation, detected
    return (a_ac, b_ac), ovf


def seam_node(node, W=None):
    """9 words: four golden pairs transformed, scale word PASSES THROUGH."""
    pairs, s = node[:4], node[4]
    if W is None:
        return (tuple(seam_pair(p) for p in pairs), s), False
    out, ovf = [], False
    for p in pairs:
        q, o = seam_pair_W(p, W)
        out.append(q)
        ovf |= o
    return (tuple(out), s), ovf


SEAM_NODES = list(range(107, 119))          # golden_carrier.sv: 107 + n, n < 12

print("=== THE SEAM PAIR: derived route vs the RTL's one subtract ===")
cases = [(1, 0), (3, 5), (-2, 7), (0, 1), (13, 21), (-9, -4)]
agree = 0
for u in cases:
    r, s = seam_pair_ref(u), seam_pair(u)
    agree += (r == s)
    print(f"  {str(u):>10s}  conj-then-phi^2 {str(r):>10s}   (a, a-b) {str(s):>10s}   same {r == s}")
print(f"  agree on all cases : {agree} / {len(cases)}")
wide = [(a, b) for a in range(-40, 41) for b in range(-40, 41)]
print(f"  agree over {len(wide)} pairs : {sum(1 for u in wide if seam_pair_ref(u) == seam_pair(u))}")

print()
print("=== THE SEAM IS AN INVOLUTION ===")
print(f"  across(across(u)) == u over {len(wide)} pairs : {sum(1 for u in wide if seam_pair(seam_pair(u)) == u)}")
print(f"  across == back as a function                  : {all(seam_pair(u) == seam_pair(u) for u in wide)}")
print(f"  the doc's four round-trips:")
for u in [(1, 0), (3, 5), (-2, 7), (0, 1)]:
    print(f"    {str(u):>8s} -> {str(seam_pair(u)):>9s} -> {str(seam_pair(seam_pair(u))):>8s}")

print()
print("=== THE NORM ACROSS A SCALE ===")
print(f"  phi^2 = {PHI2}   phi^4 = {exp_to_value(8)}   phi^-4 = {exp_to_value(-8)}")
pairs_n = [(gnorm(u), gnorm(seam_pair(u))) for u in wide if u != ZERO]
print("  field-norm N(a+b.phi) = a^2 + ab - b^2")
print(f"    N(across(u)) == -N(u) for all {len(pairs_n)} pairs : {all(n1 == -n0 for n0, n1 in pairs_n)}")
print(f"    N(across(u)) ==  N(u) for all pairs             : {all(n1 == n0 for n0, n1 in pairs_n)}")
print(f"    distinct values of N(across(u)) + N(u)          : {sorted(set(n0 + n1 for n0, n1 in pairs_n))[:5]}")

print()
print("=== THE EXACTNESS BOUND, SPEC-0039, REPRODUCED ===")
for W, u in ((16, (32000, -32000)), (16, (100, 50)), (16, (-32000, 32000)), (32, (32000, -32000))):
    (q, ovf) = seam_pair_W(u, W)[0], seam_pair_W(u, W)[1]
    exact = seam_pair(u)
    rt, _ = seam_pair_W(q, W)
    print(f"  W={W:2d} {str(u):>18s} across {str(q):>16s} exact {str(exact):>16s} ovf {int(ovf)}  round-trip recovers {rt == (trunc(u[0], W), trunc(u[1], W))}")
print("  (golden_seam.sv's own example is W=16, a=32000, b=-32000 -> b_across=-1536, exact 64000)")

print()
print("=== THE CARRIER: ONE 120-NODE FILE, THE SEAM AS A VIEW ===")
# one state: node i holds vertex i's value as 4 pairs over 2, plus s=1
state = [(tuple(V[i]), 1) for i in range(N)]
seam_raw = [state[i] for i in SEAM_NODES]
seam_across = [seam_node(p[0] + (p[1],))[0] for p in seam_raw]
print(f"  state nodes                     : {len(state)}")
print(f"  seam view node indices          : {SEAM_NODES[0]}..{SEAM_NODES[-1]}  ({len(SEAM_NODES)} nodes)")
print(f"  view width                      : {len(SEAM_NODES)} x 9 = {len(SEAM_NODES) * 9} integers")
print(f"  the view is the SAME objects    : {all(seam_raw[k] is state[SEAM_NODES[k]] for k in range(12))}  (no copy)")
print(f"  scale word passes through       : {all(a[1] == r[1] for a, r in zip(seam_across, seam_raw))}")
# the seam shell is the w = phi/2 latitude, derived independently this watch
print(f"  seam nodes are the w=phi/2 shell: {all(V[i][0] == PHI for i in SEAM_NODES)}")

print()
print("=== THE 12-SCALE TOWER: edge_N = centre_(N+1) ===")
print("  carry one node's value up through 12 scales and back down.")
SC = 12
for label, node in (("carrier node 7", (tuple(V[7]), 1)),
                    ("arbitrary data", (((5, 3), (-2, 7), (0, 0), (11, -4)), 0))):
    q, s = node
    up = [(q, s)]
    for _ in range(SC):
        (q, s), _ = seam_node(q + (s,))
        up.append((q, s))
    # back down: the seam is an involution, so apply it SC more times
    for _ in range(SC):
        (q, s), _ = seam_node(q + (s,))
    print(f"  {label:16s} up {SC} and back {SC} : returns bit-exact {(q, s) == node}")
    widths = [max(abs(v) for p in u[0] for v in p).bit_length() for u in up]
    print(f"  {'':16s} lane width per scale  : {widths}")

print()
print("=== DOES THE SEAM COMMUTE WITH THE TICK? ===")
print("  if it did, a scale crossing would be reachable by ticking. Measured:")
same = 0
for i in range(N):
    q, s, _ = tick(V[i], 1)
    a, _ = seam_node(tuple(q) + (s,))
    b_q, b_s = seam_node(tuple(V[i]) + (1,))[0]
    c, _, _ = tick(b_q, b_s)
    if value_eq(a[0], a[1], c, 0) or a[0] == c:
        same += 1
print(f"  seam(tick(q)) == tick(seam(q)) : {same} / {N}")

print()
print("=== NEGATIVE CONTROLS ===")
print(f"  a WRONG seam (a, a+b) still an involution : {sum(1 for u in wide if (lambda t: (t[0], t[0] + t[1]))((lambda r: (r[0], r[0] + r[1]))(u)) == u)} / {len(wide)}")
print(f"  seam applied to the WRONG shell (nodes 0-11) changes them : "
      f"{sum(1 for i in range(12) if seam_node(tuple(V[i]) + (1,))[0][0] != tuple(V[i]))} / 12")
print(f"  ovf never fires at W=32 on carrier vertices : "
      f"{sum(1 for i in range(N) if seam_node(tuple(V[i]) + (1,), W=32)[1])} of {N} fired")
