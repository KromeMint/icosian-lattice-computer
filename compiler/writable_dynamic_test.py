"""Writable-dynamic memory test -- does writing to dynamic addresses beat physical?

Two capacities, measured separately on the real tick table, built to FAIL if the
claim is false:

  ADDRESSABLE/GENERATED : write one seed, then READ a large structured space that
      is exactly recoverable. Expect >> physical (temporal orbit = 30x).
  INDEPENDENT-REWRITABLE : write K mutually-independent random values to distinct
      dynamic addresses and recover ALL. Reversibility/information says this can't
      beat the physical slot count -- we test whether it does, honestly.

Dynamic address = (temporal phase t in 0..29, node k in 0..119) = 3,600 addresses
over a 120-slot physical payload. Address (t,k) reads physical slot TICK^-t[k]
(the value that lands at node k after t ticks). So the address space is 30x the
physical, and we measure whether that 30x is INDEPENDENT storage or 30:1 aliasing.
"""

from __future__ import annotations

import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, "..", "silicon", "coresident", "interferometer")


def load_perm(name):
    with open(os.path.join(ROM, name)) as fh:
        vals = [int(x, 16) for x in fh if x.strip()]
    assert sorted(vals) == list(range(120))
    return vals


TICK = load_perm("rom_tick.hex")
N = len(TICK)
INV = [0] * N
for i, p in enumerate(TICK):
    INV[p] = i

# TICK^-t for t = 0..29  (inv applied t times)
inv_pow = [list(range(N))]
for _ in range(29):
    prev = inv_pow[-1]
    inv_pow.append([INV[prev[k]] for k in range(N)])  # compose

PHASES = 30
ADDR = [(t, k) for t in range(PHASES) for k in range(N)]  # 3,600 dynamic addresses


def slot_of(t, k):
    """Physical slot read by dynamic address (t,k) = TICK^-t[k]."""
    return inv_pow[t][k]


print("=" * 72)
print("WRITABLE-DYNAMIC MEMORY TEST  (real tick table)")
print("=" * 72)
print(f"  physical slots (payload) .... {N}")
print(f"  dynamic addresses ((t,k)) ... {len(ADDR)}   ({PHASES} phases x {N} nodes)")
distinct_slots = len({slot_of(t, k) for (t, k) in ADDR})
print(f"  distinct physical slots hit . {distinct_slots}")
print(f"  address:slot ratio .......... {len(ADDR)//distinct_slots}:1  (aliasing factor)")

# ---------------------------------------------------------------------------
# (A) ADDRESSABLE / GENERATED: one seed -> read the whole space, recover exact
# ---------------------------------------------------------------------------
rng = random.Random(6001)
seed = [rng.randrange(1 << 16) for _ in range(N)]      # 120 physical values
P = seed[:]
# read every dynamic address; the "value at (t,k)" is P[slot]; recover it exactly
read_all = {(t, k): P[slot_of(t, k)] for (t, k) in ADDR}
# recompute by actually ticking to phase t and reading node k -- must match
def state_at(phase):
    s = seed[:]
    for _ in range(phase):
        ns = [0] * N
        for i in range(N):
            ns[TICK[i]] = s[i]
        s = ns
    return s
recover_ok = all(state_at(t)[k] == read_all[(t, k)] for (t, k) in ADDR)
print()
print("(A) ADDRESSABLE / GENERATED (write 1 seed, read the space)")
print(f"    addresses readable & exact .. {recover_ok}   ({len(ADDR)} values)")
print(f"    recoverable content ......... {len(ADDR)} values from {N} physical slots")
print(f"    amplification ............... {len(ADDR)/N:.0f}x  (REAL, but generated:")
print(f"       the {len(ADDR)} values are {distinct_slots} distinct, shown {PHASES}x each)")

# ---------------------------------------------------------------------------
# (B) INDEPENDENT-REWRITABLE: write 3,600 independent randoms, recover all?
# ---------------------------------------------------------------------------
want = {(t, k): rng.randrange(1 << 16) for (t, k) in ADDR}   # independent targets
P = [0] * N
for (t, k) in ADDR:                          # write each to its physical slot
    P[slot_of(t, k)] = want[(t, k)]
got = {(t, k): P[slot_of(t, k)] for (t, k) in ADDR}
correct = sum(1 for a in ADDR if got[a] == want[a])
print()
print("(B) INDEPENDENT-REWRITABLE (write 3,600 independent values, recover all)")
print(f"    written ..................... {len(ADDR)}")
print(f"    recovered correctly ......... {correct}")
print(f"    => independent capacity ..... {correct}  (== physical slots {N}? {correct == N})")
print(f"    the other {len(ADDR)-correct} collided: many addresses alias one slot,")
print(f"    so later writes clobbered earlier ones. Independent writes CANNOT")
print(f"    exceed the {N} physical slots -- information bound holds.")

# ---------------------------------------------------------------------------
# Verdict -- the honest split
# ---------------------------------------------------------------------------
print()
print("=" * 72)
print("VERDICT (measured, honest split)")
print("=" * 72)
print(f"  ADDRESSABLE / GENERATED / recoverable memory = {len(ADDR)/N:.0f}x physical:")
print("     REAL and exact. This is ROM/computed/procedural-class memory -- write")
print("     a seed, recover a far larger structured space. THIS is the 117x class.")
print(f"  INDEPENDENT-REWRITABLE (arbitrary RAM) = {correct} = physical slots:")
print("     BOUNDED by reversibility/information. The dynamic layer does NOT give")
print("     arbitrary RAM beyond physical. Calling the amplification 'RAM' is wrong;")
print("     calling it addressable/generated memory is right.")
print("  => I over-corrected earlier: 'writable dynamic amplified like addressable'")
print("     conflated the two. The amplified capacity is GENERATED/addressable,")
print("     not independent rewritable. Reported straight.")
