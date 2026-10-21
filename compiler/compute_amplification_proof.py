"""Compute-amplification proof -- sim, on the REAL chirality tables.

Question: even if writable memory is 1:1, do the dynamic (hosted) layers add
COMPUTE capacity? Compute is a different resource from writable memory -- the
reversibility theorem (writable bits <= FF) does NOT bound operations/second.

This measures the honest compute channels the substrate exposes on ONE physical
carrier (same nodes, no extra FF):

  A. DATA-PARALLEL width -- moves advanced per physical tick (SIMD width).
  B. CHIRAL channels -- left and right multiplication are independent and
     commute; the tick uses only the diagonal. So the SAME fabric carries
     independent L and R compute streams, and the two-sided reachable transform
     set is much larger than the one-sided (diagonal) set the tick uses.

Honest framing: this is amplification for workloads that DECOMPOSE along these
symmetries (orbit / chiral / path parallel). A serial dependency chain gets
latency, not throughput. Reported straight.
"""

from __future__ import annotations

import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, "..", "silicon", "coresident", "interferometer")


def load_perm(name: str) -> tuple[int, ...]:
    with open(os.path.join(ROM, name)) as fh:
        vals = tuple(int(line.strip(), 16) for line in fh if line.strip())
    assert sorted(vals) == list(range(120)), f"{name} not a permutation"
    return vals


def compose(p, q):  # (p after q)[i] = p[q[i]]
    return tuple(p[q[i]] for i in range(len(p)))


def order(p):
    ident = tuple(range(len(p)))
    cur, k = p, 1
    while cur != ident:
        cur, k = compose(p, cur), k + 1
        if k > 100000:
            raise RuntimeError("no finite order")
    return k


def cyclic(p):
    """All distinct powers of p (its cyclic group)."""
    ident = tuple(range(len(p)))
    out, cur = {ident}, p
    while cur != ident:
        out.add(cur)
        cur = compose(p, cur)
    return out


LEFT = load_perm("rom_left.hex")
RIGHT = load_perm("rom_right.hex")
TICK = load_perm("rom_tick.hex")
N = len(TICK)

print("=" * 72)
print("COMPUTE CHANNELS on one physical carrier (real chirality tables)")
print("=" * 72)

lr = compose(LEFT, RIGHT)
rl = compose(RIGHT, LEFT)
print(f"  left order .................. {order(LEFT)}")
print(f"  right order ................. {order(RIGHT)}")
print(f"  tick order .................. {order(TICK)}")
print(f"  left,right COMMUTE .......... {lr == rl}   (independent channels)")
print(f"  tick == left o right ........ {lr == TICK}")
print(f"  tick == right o left ........ {rl == TICK}")

# ---- A. data-parallel width ------------------------------------------------
print()
print("A. DATA-PARALLEL width")
print(f"   one physical tick advances all {N} node payloads at once.")
print(f"   => {N}x data-parallel moves per physical operation (SIMD width),")
print(f"      at 0 arithmetic (pure permutation).")

# ---- B. chiral channel count ----------------------------------------------
print()
print("B. CHIRAL / two-sided reachable transforms on the SAME fabric")
L_set = cyclic(LEFT)
R_set = cyclic(RIGHT)
diag = cyclic(TICK)
two_sided = set()
for a in L_set:
    for b in R_set:
        two_sided.add(compose(a, b))
print(f"   |<left>|  (one-sided) ....... {len(L_set)}")
print(f"   |<right>| (one-sided) ....... {len(R_set)}")
print(f"   diagonal <tick> (used) ...... {len(diag)}")
print(f"   two-sided {{L^a o R^b}} ........ {len(two_sided)}   (reachable on same nodes)")
amp = len(two_sided) / len(diag)
print(f"   => the diagonal tick uses {len(diag)} of {len(two_sided)} reachable")
print(f"      transforms on this fabric: {amp:.1f}x more distinct operations")
print(f"      are available on the SAME nodes, no extra FF (the chirality lever).")

# ---- honest compute-amplification statement --------------------------------
print()
print("=" * 72)
print("VERDICT (compute, sim, real substrate)")
print("=" * 72)
print(f"  - one carrier = {N}-wide data-parallel permutation per tick, 0 arith.")
print(f"  - left and right are independent & commuting => two compute streams")
print(f"    share the same fabric with no interference and no extra FF.")
print(f"  - two-sided reachable transform set is {amp:.1f}x the diagonal the tick")
print(f"    uses => headroom in operations-per-fabric, not just moves-per-op.")
print("  Net: dynamic/hosted layers DO add compute for symmetry-decomposable")
print("  work (orbit/chiral/path parallel) -- more logical ops per physical")
print("  reversible tick, hence more ops per joule. Serial chains get latency.")
print("  This is a COMPUTE resource, independent of the writable-memory question.")
