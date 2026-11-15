#!/usr/bin/env python3
"""Compare the label-arm RTL run against the independent model mechanically,
instead of reading two columns and agreeing with myself.

Also tests the one claim the orbit alone cannot settle: the model asserted
sigma^15(37) != 37, which only proves the order is not 15. The STRONGER claim
is C^15 = -I, i.e. sigma^15 sends every vertex to its ANTIPODE. That needs the
vertex table, so it is checked against machine_init.hex.

HAILO 040139Z NOV 26
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent

# ---- sigma, from the RTL source ----------------------------------------
pat = re.compile(r"nxt\[(\d+)\*NB \+: NB\] = state_in\[(\d+)\*NB \+: NB\]")
sigma = {int(s): int(d) for d, s in
         pat.findall((HERE / "carrier_perm_comb.sv").read_text())}
assert len(sigma) == 120 and sorted(sigma.values()) == list(range(120))

# ---- the simulation's own output ---------------------------------------
r = subprocess.run([str(HERE / "od_lbl" / "sim_lbl")],
                   capture_output=True, text=True, cwd=HERE)
rows = []
for line in r.stdout.splitlines():
    f = line.split()
    if len(f) == 3 and f[0].isdigit():
        rows.append(tuple(int(x) for x in f))
print(f"rows parsed from the RTL run : {len(rows)}")
assert len(rows) == 35, f"expected 35 ticks, got {len(rows)}"

# ---- (a) the footprint never grows -------------------------------------
grew = [(t, n) for t, n, _ in rows if n != 1]
print(f"(a) ticks where diff_nodes != 1 : {len(grew)}  {grew if grew else ''}")

# ---- (b) first_node follows sigma^(t-1)(37), and MOVES -----------------
bad, x = [], 37
for t, _, fn in rows:
    if fn != x:
        bad.append((t, fn, x))
    x = sigma[x]
print(f"(b) ticks disagreeing with sigma^(t-1)(37) : {len(bad)}  {bad[:4] if bad else ''}")
moved = len({fn for _, _, fn in rows})
print(f"    distinct first_node values over 35 ticks : {moved}")

# ---- (c) the wrap at order 30 ------------------------------------------
w = {t: fn for t, _, fn in rows}
print(f"(c) first_node(1) = {w[1]}   first_node(31) = {w[31]}   "
      f"equal: {w[1] == w[31]}")

# ---- the antipode test: is sigma^15 the fold? --------------------------
vals = (HERE / "machine_init.hex").read_text().split()
assert len(vals) == 1080, f"init image has {len(vals)} words, expected 1080"


def vert(i):
    # 8 limbs of a 16-bit two's-complement pair-encoded Z[phi] quaternion;
    # word 8 is the scale and is not part of the vertex identity.
    out = []
    for k in range(8):
        v = int(vals[i * 9 + k], 16)
        out.append(v - 0x10000 if v >= 0x8000 else v)
    return tuple(out)


s15 = {}
for n in range(120):
    x = n
    for _ in range(15):
        x = sigma[x]
    s15[n] = x

anti = sum(1 for n in range(120)
           if vert(s15[n]) == tuple(-a for a in vert(n)))
fixed = sum(1 for n in range(120) if s15[n] == n)
print(f"\nsigma^15: nodes sent to their own antipode : {anti} of 120")
print(f"sigma^15: fixed points                     : {fixed} of 120")
print(f"sigma^15(37) = {s15[37]}   V[37] = {vert(37)}")
print(f"                      {' ' * len(str(s15[37]))}   V[{s15[37]}] = {vert(s15[37])}")

ok = (not grew) and (not bad) and w[1] == w[31] and moved == 30 and anti == 120
print(f"\nmechanical agreement, all four checks: {ok}")
assert not grew, "the footprint grew -- the permutation is not a permutation"
assert not bad, "first_node did not follow sigma -- transport claim is wrong"
assert w[1] == w[31], "no wrap at 30"
assert anti == 120, "sigma^15 is NOT the antipode map on every node"
sys.exit(0)
