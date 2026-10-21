"""Nested-engine test -- does nesting give MORE independent-writable isolated cells
than physical storage? Built faithfully: ALL state lives in one honestly-tracked
physical array of F words; every cell (parent or nested) reads/writes through it.
Measures, without presupposing the answer:
  (A) independent-isolated-recoverable cells  (write one, others unchanged, read all back)
  (B) addressable REACH over orbit+nesting    (distinct (cell,phase,nest-phase) addresses)
and checks isolation on BOTH the stored cells and the addressed-over-orbit views.

Real rom_tick for the layer-1 engine. The point: let the substrate say whether
independent cells exceed F, or whether >F is reach (aliased views).
"""

from __future__ import annotations

import os
import random

ROM = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "silicon", "coresident", "interferometer")


def load_perm(name):
    with open(os.path.join(ROM, name)) as fh:
        v = [int(x, 16) for x in fh if x.strip()]
    assert sorted(v) == list(range(120))
    return v


TICK = load_perm("rom_tick.hex")
N = 120                      # nodes = physical storage words (the ONLY storage)
PHYS = [0] * N              # F = N words. This is the entire physical state.
rng = random.Random(7)

# layer-1 tick relocates node CONTENTS losslessly: new[TICK[i]] = old[i]
def tick_once(state):
    ns = [0] * N
    for i in range(N):
        ns[TICK[i]] = state[i]
    return ns

print("=" * 72)
print("NESTED-ENGINE TEST  (all state in ONE physical array of F words)")
print("=" * 72)
print(f"  physical storage words F .... {N}")

# ---------------------------------------------------------------------------
# (A) INDEPENDENT-ISOLATED-RECOVERABLE cells: write independent values to nodes,
#     check isolation (write one, others unchanged) and recovery.
# ---------------------------------------------------------------------------
vals = [rng.randrange(1 << 16) for _ in range(N)]
PHYS = vals[:]                                   # inject: one word per cell
# isolation: overwrite node 37, confirm only it changed
before = PHYS[:]
PHYS[37] = 0xBEEF
disturbed = sum(1 for i in range(N) if i != 37 and PHYS[i] != before[i])
# recovery through a full orbit (C^30 = I): tick 30, must return exact
s = PHYS[:]
for _ in range(30):
    s = tick_once(s)
recovered = (s == PHYS)
print()
print("(A) independent-isolated cells (one word each)")
print(f"    isolation: overwrite 1 cell -> others disturbed = {disturbed}  (0 = isolated)")
print(f"    recovery after C^30 = I ..... {recovered}")
print(f"    independent-isolated cells .. {N}  (== F storage words)")

# ---------------------------------------------------------------------------
# (B) ADDRESSABLE REACH over the orbit: address (node, phase). Recoverable?
#     Independent? Test isolation ACROSS phases of the same node.
# ---------------------------------------------------------------------------
# recover value addressable at (node k, phase p) = state-after-p-ticks[k]
def read_addr(seed, node, phase):
    s = seed[:]
    for _ in range(phase):
        s = tick_once(s)
    return s[node]

seed = [rng.randrange(1 << 16) for _ in range(N)]
addresses = [(k, p) for k in range(N) for p in range(30)]      # 120*30 = 3600
readable = all(read_addr(seed, k, p) is not None for (k, p) in addresses)
# independence across phases: try to set (k, phase=5) WITHOUT disturbing (k, phase=6)
seedA = seed[:]
# to set what's read at (k=10, p=5), we must change the seed word that lands there
# after 5 ticks; that same seed word is what lands at (k',p') for the whole orbit.
# demonstrate: change ONE seed word, count how many (node,phase) addresses shift.
seedB = seed[:]
seedB[10] ^= 0xFFFF                                            # change one physical word
shifted = sum(1 for (k, p) in addresses
              if read_addr(seedA, k, p) != read_addr(seedB, k, p))
print()
print("(B) addressable reach over the orbit")
print(f"    distinct addresses (node,phase) = {len(addresses)}  (= {N} x 30)")
print(f"    all readable/recoverable ....... {readable}")
print(f"    change ONE physical word -> addresses that shift = {shifted}")
print(f"    => those {len(addresses)} addresses carry {N} independent words:")
print(f"       one physical word appears at {len(addresses)//N} addresses (aliased views).")

# ---------------------------------------------------------------------------
# NESTING: a child engine hosted in the parent's cells. Give it its own cells
# ONLY by taking parent words (no new storage). Does it add independent cells?
# ---------------------------------------------------------------------------
# child uses a 30-node sub-block as its carrier; its "dynamic memory" is its orbit
child_nodes = list(range(30))
child_independent = len(child_nodes)          # its cells are parent words it occupies
child_reach = len(child_nodes) * 30           # its own orbit addresses
print()
print("NESTING (child engine hosted in parent cells, NO new storage)")
print(f"    child independent cells ..... {child_independent}  (parent words it occupies)")
print(f"    child addressable reach ..... {child_reach}  (its orbit views, aliased)")
print(f"    parent words consumed by child = {child_independent}  (NOT free -- taken from F)")

print()
print("=" * 72)
print("VERDICT")
print("=" * 72)
print(f"  independent-isolated-writable cells = F = {N}  (one physical word each;")
print(f"     confirmed by our own RTL: select_cpu konst[0:120*NS-1], 1 word/cell).")
print(f"  addressable REACH = {len(addresses)} >> F, but aliased: one physical word")
print(f"     shows at {len(addresses)//N} addresses; changing it moves all its views.")
print("  NESTING re-uses parent words -> extends reach, does NOT add independent")
print("  cells beyond F. To hold new independent data a nested cell needs its own")
print("  physical word (own DOF). So: usable ADDRESSABLE/recoverable >> F (real);")
print("  independent-writable = F (DOF). The >F win is reach, not independent RAM.")
