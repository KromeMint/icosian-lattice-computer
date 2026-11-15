#!/usr/bin/env python3
"""How many of golden_norm_full's EIGHT cascaded steps actually fire per tick?

Open item (mine, 032030Z): "NOT MEASURED: how many decrements `s` actually
takes per tick on real data" — it decides whether `s` is a usable payload home.

The hardware and the python disagree in KIND, which is the real question:

  verify_tick_pure.py : qhalf(qhalf(...))  -- halves TWICE, UNCONDITIONALLY,
                        and raises if a coefficient is odd.
  golden_norm.sv      : TESTS `all_even` over all 8 lanes, halves only if true,
                        and golden_norm_full CASCADES EIGHT of those.

So two things nobody has checked:
  (1) is `all_even` ever FALSE where the python would halve?  -> hardware STALLS,
      value overflows W (header: "unnormalized C^30 needs 61 bits")
  (2) is `all_even` ever TRUE after the second halving?       -> hardware
      OVER-normalises and CHANGES the value. This is the dangerous one.

Prints facts. 120 nodes x 30 ticks = 3,600 ticks, exact integers throughout.
"""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
import sys
from collections import Counter

sys.path.insert(0, _os.path.join(_ROOT, "sim144"))

print("--- building the carrier via verify_tick_pure (its own prints follow) ---")
import verify_tick_pure as T          # noqa: E402  (its top level builds V, g5, g6, idx)
print("--- end of its output ---\n")

V, g5, g6 = T.V, T.g5, T.g6
qmul, qhalf = T.qmul, T.qhalf

def lanes(q):
    """The 8 hardware lanes: four Z[phi] pairs flattened to 8 integers."""
    return [c for pair in q for c in pair]

def did_fire(q):
    """golden_norm's own predicate: all 8 lanes even AND not all zero."""
    L = lanes(q)
    return all(c % 2 == 0 for c in L) and any(c != 0 for c in L)

def hw_half(q):
    return tuple((a // 2, b // 2) for (a, b) in q)

print("=== golden_norm_full on the REAL carrier: 120 nodes x 30 ticks ===")
fire_counts = Counter()
stalls = 0
over = 0
mismatch = []

for v0 in V:
    v = v0
    for t in range(30):
        raw = qmul(qmul(g5, v), g6)        # scale 8, before any normalise
        # cascade EIGHT golden_norm steps exactly as the RTL does
        q = raw
        n_fired = 0
        for step in range(8):
            if did_fire(q):
                q = hw_half(q)
                n_fired += 1
            # else: no-op, exactly as the RTL's `did ? ... : lane`
        fire_counts[n_fired] += 1
        if n_fired < 2:
            stalls += 1
        if n_fired > 2:
            over += 1
        # the python's answer, for comparison
        ref = qhalf(qhalf(raw))
        if q != ref:
            mismatch.append((v0, t, n_fired))
        v = ref                              # advance on the REFERENCE, not the hw

print(f"  steps fired per tick : {dict(sorted(fire_counts.items()))}")
print(f"  ticks measured       : {sum(fire_counts.values())}  (want 3600)")
print(f"  STALLS  (<2 fired)   : {stalls}   <- would overflow W")
print(f"  OVER    (>2 fired)   : {over}     <- would CORRUPT the value")
print(f"  hw result != python  : {len(mismatch)}")
if mismatch[:3]:
    print(f"    first mismatches  : {mismatch[:3]}")

print("\n=== NEGATIVE CONTROL: the predicate must be able to say NO ===")
odd = ((1, 0), (0, 0), (0, 0), (0, 0))
zero = ((0, 0), (0, 0), (0, 0), (0, 0))
even = ((2, 4), (6, 8), (0, 0), (2, 0))
for name, q in (("one odd lane", odd), ("all zero", zero), ("all even nonzero", even)):
    print(f"  did_fire({name:17s}) = {did_fire(q)}")

print("\n=== SO WHAT DOES `s` ACTUALLY DO PER TICK? ===")
uniq = set(fire_counts)
if uniq == {2}:
    print("  s decrements by EXACTLY 2 every tick, for every node, deterministically.")
    print("  => s is a TICK COUNTER, not storage. After k ticks s has fallen 2k,")
    print("     independent of the data. A payload there is overwritten by arithmetic")
    print("     that does not read it.")
else:
    print(f"  s decrement VARIES: {dict(sorted(fire_counts.items()))} -> data-dependent.")
