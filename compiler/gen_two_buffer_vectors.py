#!/usr/bin/env python3
"""Test vectors for the two-buffer value+validity controller, from the bridge golden model.

Writes the encoded carrier field (120 nodes x {a, b, valid}) for:
  - a 30-term geometric String with ratio phi   -> must give 29 exact closures under TUNED r=phi
  - a wrong-ratio String (r=2)                   -> the negative control, must NOT close

Run from the repo root:  .venv/bin/python3 compiler/gen_two_buffer_vectors.py
Outputs land in sim/generated/ (repo-relative), one hex value per line, node order 0..119,
three lines per node: a, b, valid.
"""
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "compiler"))
sys.path.insert(0, str(_ROOT / "machine"))

import string_carrier_bridge as B
import prime_exact as PE

W = 32
MASK = (1 << W) - 1
PHI = PE.Golden(0, 1)


def _term_int(g):
    """A String term here is an integer golden pair; assert it and return (a,b) as ints."""
    assert g.a.denominator == 1 and g.b.denominator == 1, f"non-integer term {g}"
    return int(g.a), int(g.b)


def geometric(ratio, n=30):
    row = [PE.Golden(1)]
    for _ in range(n - 1):
        row.append(row[-1] * ratio)
    return row


def dump(field, path):
    lines = []
    for node in range(120):
        a, b = _term_int(field.values[node])
        v = 1 if field.valid[node] else 0
        lines.append(f"{a & MASK:08x}")
        lines.append(f"{b & MASK:08x}")
        lines.append(f"{v:08x}")
    path.write_text("\n".join(lines) + "\n")


def main():
    outdir = _ROOT / "sim" / "generated"
    phi_field = B.encode([geometric(PHI)])
    bad_field = B.encode([geometric(PE.Golden(2))])
    dump(phi_field, outdir / "two_buffer_phi.hex")
    dump(bad_field, outdir / "two_buffer_bad.hex")

    # expected, straight from the golden model, so the TB has a number to assert
    for name, ratio in (("phi", PHI), ("bad(r=2)", PE.Golden(2))):
        lv = B.lineage([geometric(ratio)], B.Relationship.TUNED, tuning=PHI, levels=1)
        row = B.decode(lv[1], lane=0)
        closures = sum(1 for g in row if g.is_zero())
        print(f"{name:10s}: child len={len(row)}  exact closures under TUNED phi = {closures}")
    print("wrote sim/generated/two_buffer_phi.hex, two_buffer_bad.hex  (W=32, a/b/valid per node)")


if __name__ == "__main__":
    main()
