#!/usr/bin/env python3
"""Exhaustive sweep: a = 37 fixed, b over ALL 120 nodes. Six hand-picked cases
is a sample, not a law.

PREDICTED, from sigma^(2u)(a) = b with each loop a 30-cycle:
  * b in a DIFFERENT loop            -> 0 coincidences          (90 of 120)
  * b in a's loop at ODD offset d    -> 0 coincidences          (15 of 120)
  * b in a's loop at EVEN offset d   -> u in {d/2, d/2+15, ...} (15 of 120)
and the observed u-set must equal {d/2, d/2+15, d/2+30} intersected with the
window actually simulated, 0..34.

HAILO 040208Z NOV 26
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
A = 37

pat = re.compile(r"nxt\[(\d+)\*NB \+: NB\] = state_in\[(\d+)\*NB \+: NB\]")
sigma = {int(s): int(d) for d, s in
         pat.findall((HERE / "carrier_perm_comb.sv").read_text())}
assert len(sigma) == 120 and sorted(sigma.values()) == list(range(120))

loop = [A]
x = sigma[A]
while x != A:
    loop.append(x)
    x = sigma[x]
assert len(loop) == 30, f"loop of {A} has length {len(loop)}"
pos = {n: i for i, n in enumerate(loop)}
print(f"loop of {A}: {len(loop)} nodes      nodes outside it: {120 - len(loop)}")


def run(b):
    r = subprocess.run([str(HERE / "od_rf" / "sim_rf"), f"+a={A}", f"+b={b}"],
                       capture_output=True, text=True, cwd=HERE)
    us = []
    for line in r.stdout.splitlines():
        f = line.split()
        if len(f) == 6 and f[0].isdigit() and f[5] == "1":
            us.append(int(f[0]))
    return us


rows, bad = [], []
for b in range(120):
    us = run(b)
    if b not in pos:
        kind, want = "other-loop", []
    else:
        d = (pos[b] - pos[A]) % 30
        if d % 2:
            kind, want = f"same d={d} odd", []
        else:
            kind = f"same d={d} even"
            want = [u for u in (d // 2, d // 2 + 15, d // 2 + 30) if u <= 34]
    rows.append((b, kind, us, want))
    if us != want:
        bad.append((b, kind, us, want))

nz = [(b, k, u) for b, k, u, _ in rows if u]
print(f"b values giving ANY coincidence : {len(nz)} of 120   (predicted 15)")
print(f"rows disagreeing with the law   : {len(bad)}"
      f"{'  ' + str(bad[:3]) if bad else ''}")

print("\n  b   offset d   observed u")
for b, k, u, _ in rows:
    if u:
        print(f"{b:>3}   {k:>13}   {u}")

# --- the negative control: a law that SHOULD fail, so the pass means something
flipped = sum(1 for b, k, u, w in rows
              if ([] if w else [0]) == u)
print(f"\nnegative control -- inverting the law matches {flipped} of 120 rows"
      f"  ({'the test can fail' if flipped < 120 else 'THE TEST CANNOT FAIL'})")

assert not bad, "the even/odd coincidence law does not hold"
assert len(nz) == 15, f"{len(nz)} b values coincided, predicted 15"
assert flipped < 120, "the comparison cannot distinguish the law from its negation"
print("\nLAW HOLDS over all 120 b, with a negative control.")
sys.exit(0)
