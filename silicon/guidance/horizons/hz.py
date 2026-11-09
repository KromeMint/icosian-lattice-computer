#!/usr/bin/env python3
"""hz.py -- parse JPL Horizons VECTORS CSV. Frame is CHECKED, not assumed."""
import re, sys
def load(path):
    txt = open(path).read()
    # ⛔ VERIFY THE FRAME. A silent frame change is the M22 error class.
    need = [("Center body name: Sun (10)", "centre"),
            ("Center-site name: BODY CENTER", "site"),
            ("Ecliptic of J2000.0", "plane"),
            ("Output units    : KM-S", "units"),
            ("TDB", "timescale")]
    for s, what in need:
        if s not in txt:
            raise SystemExit(f"FRAME CHECK FAILED in {path}: missing {what!r} ({s!r})")
    blk = txt.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    out = []
    for ln in blk:
        f = [x.strip() for x in ln.split(",")]
        if len(f) < 9: continue
        out.append((float(f[0]), [float(f[2]), float(f[3]), float(f[4])],
                                 [float(f[5]), float(f[6]), float(f[7])]))
    return out
if __name__ == "__main__":
    for p in sys.argv[1:]:
        d = load(p)
        print(f"{p}: {len(d)} states, JD {d[0][0]:.1f}..{d[-1][0]:.1f} "
              f"({(d[-1][0]-d[0][0])/365.25:.2f} yr), frame CHECKED")
