#!/usr/bin/env python3
"""Independent model of where a label-arm perturbation goes, parsed straight
out of carrier_perm_comb.sv so the RTL run has something to be CHECKED
AGAINST rather than merely reported.

carrier_perm_comb is dest-write:  nxt[dest] = state_in[src].
So content at slot `src` lands at slot `dest`:  sigma(src) = dest.

An injection overwrites slot 37 AFTER tick 1. On every later tick that wrong
value rides sigma. So the differing slot at tick t (t >= 1) is sigma^(t-1)(37).

HAILO 040139Z NOV 26
"""
import re
import sys
from pathlib import Path

SRC = Path(__file__).with_name("carrier_perm_comb.sv")
pat = re.compile(r"nxt\[(\d+)\*NB \+: NB\] = state_in\[(\d+)\*NB \+: NB\]")

sigma = {}
for dest, src in pat.findall(SRC.read_text()):
    d, s = int(dest), int(src)
    assert s not in sigma, f"src {s} assigned twice"
    sigma[s] = d

print(f"parsed assignments      : {len(sigma)}")
assert len(sigma) == 120, "not 120 assignments -- parse is incomplete"
assert sorted(sigma.values()) == list(range(120)), "not a permutation"
print("is a bijection on 0..119: True")

# order of sigma
order = 1
p = dict(sigma)
while any(p[k] != k for k in p):
    p = {k: sigma[p[k]] for k in p}
    order += 1
print(f"order of sigma          : {order}")

cyc, seen = [], set()
for s in range(120):
    if s in seen:
        continue
    c = [s]
    seen.add(s)
    x = sigma[s]
    while x != s:
        c.append(x)
        seen.add(x)
        x = sigma[x]
    cyc.append(c)
print(f"cycle structure         : {len(cyc)} cycles, lengths "
      f"{sorted({len(c) for c in cyc})}")

n = 37
print(f"\nORBIT OF SLOT {n} -- first_node(t) must equal sigma^(t-1)({n}):")
print(f"{'t':>4} {'predicted first_node':>22}")
x = n
for t in range(1, 36):
    print(f"{t:>4} {x:>22}")
    x = sigma[x]

half = n
for _ in range(15):
    half = sigma[half]
print(f"\nsigma^15({n}) = {half}   <- C^15 = -I, so this is {n}'s antipode, not {n}")
full = n
for _ in range(30):
    full = sigma[full]
print(f"sigma^30({n}) = {full}   <- C^30 = I, so this must be {n}")
assert full == n, "sigma^30 did not return to the start"
assert half != n, "sigma^15 returned to the start -- order is not 30"
print("\nmodel self-consistent.")
sys.exit(0)
