"""Full two-sided reachable-transform count on the 2I carrier (geometry-grounded).

Corrects the compute-channel question rigorously. The shipped rom_left/rom_right
are the tick's two FACTORS (order 5 and 6, product = the order-30 tick) -- they
do NOT expose independent chiral channels. The real question is: how many
distinct reversible operations can the SAME 120-node fabric realize under the
full left x right group action (x -> g * x * h)?

Built directly from the 120 unit quaternions (2I) and quaternion multiplication,
in one self-consistent labeling. Reported straight.
"""

from __future__ import annotations

import itertools
import math

PHI = (1.0 + math.sqrt(5.0)) / 2.0


def build_2I():
    verts = []
    for axis in range(4):
        for sign in (-1.0, 1.0):
            v = [0.0, 0.0, 0.0, 0.0]
            v[axis] = sign
            verts.append(tuple(v))
    verts.extend(itertools.product((-0.5, 0.5), repeat=4))
    base = (0.0, 0.5, PHI / 2.0, 1.0 / (2.0 * PHI))

    def parity(p):
        inv = 0
        for i in range(len(p)):
            for j in range(i + 1, len(p)):
                inv += p[i] > p[j]
        return inv & 1

    seen = set()
    for perm in itertools.permutations(range(4)):
        if parity(perm):
            continue
        permuted = tuple(base[i] for i in perm)
        if permuted in seen:
            continue
        seen.add(permuted)
        nz = [i for i, v in enumerate(permuted) if v != 0.0]
        for signs in itertools.product((-1.0, 1.0), repeat=3):
            v = list(permuted)
            for idx, s in zip(nz, signs):
                v[idx] *= s
            verts.append(tuple(v))
    uniq, seen2 = [], set()
    for v in verts:
        key = tuple(round(x, 9) for x in v)
        if key not in seen2:
            seen2.add(key)
            uniq.append(v)
    assert len(uniq) == 120, len(uniq)
    return uniq


def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (
        aw * bw - ax * bx - ay * by - az * bz,
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
    )


V = build_2I()
key_of = {tuple(round(x, 6) for x in v): i for i, v in enumerate(V)}


def idx(q):
    return key_of[tuple(round(x, 6) for x in q)]


def left_perm(g):
    return tuple(idx(qmul(g, V[i])) for i in range(120))


def right_perm(h):
    return tuple(idx(qmul(V[i], h)) for i in range(120))


def compose(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


print("=" * 72)
print("FULL two-sided reachable transforms on ONE 120-node fabric (2I)")
print("=" * 72)

left_all = [left_perm(g) for g in V]
right_all = [right_perm(h) for h in V]

one_sided = set(left_all)  # x -> g*x
two_sided = set()
for lp in left_all:
    for rp in right_all:
        two_sided.add(compose(lp, rp))  # x -> g*x*h

print(f"  one-sided  {{g*x}} reachable ....... {len(one_sided)}")
print(f"  two-sided  {{g*x*h}} reachable ..... {len(two_sided)}")
print(f"  ratio two-sided / one-sided ...... {len(two_sided)/len(one_sided):.1f}x")
print()
print("  INTERPRETATION (honest):")
print(f"   - {len(two_sided)} distinct REVERSIBLE operations are realizable on the")
print(f"     same 120 nodes, 0 extra FF -- a rich reversible ISA on fixed fabric.")
print("   - This is INSTRUCTION-SET / versatility headroom (ops the fabric CAN")
print("     do), NOT ops-per-tick. One tick still applies ONE (g,h) to all nodes.")
print("   - Compute throughput per tick = the 120-wide data-parallel permutation;")
print("     the two-sided richness means the SAME wiring is reprogrammable to any")
print("     of these transforms without new silicon -- efficiency, not a raw")
print("     per-tick multiplier.")
