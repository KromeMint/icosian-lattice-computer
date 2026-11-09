#!/usr/bin/env python3
"""test_vs_horizons.py -- THE NATIVE FORM vs REAL HISTORICAL DATA. 090707Z NOV 26.

CO: "lets get some testing and benchmarking on historical data to see if we are also
physically accurate, not just accurate to a model."

Jip's protocol, followed exactly: take ONE Horizons state as input, propagate, and compare
against the WITHHELD later Horizons states.
⛔ FRAME PINNED AND CHECKED: Sun body centre (500@10), Ecliptic of J2000.0, ICRF, KM-S, TDB.
   hz.load() REFUSES the file if any of those strings is absent -- a frame difference
   masquerading as an orbital error is the M22 class, and Jip flagged it explicitly.
⛔ GM: DE441's own value, so the comparison is not testing my constant against theirs.
"""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "mars"))
import hz
import native_transfer as nt
from native_transfer import rv_to_native, native_state, clock_M, solve_clock, spins
import tg_pair_inclined as tgi

GM_SUN_DE441 = 1.32712440041279419e11      # km^3/s^2, the value DE441 itself integrates with
FAILED = []
def check(l, ok, d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}" + (f"   {d}" if d else ""))
    if not ok: FAILED.append(l)

def run(path, name, mu=GM_SUN_DE441):
    d = hz.load(path)
    t0, r0, v0 = d[0]
    tgi.MU = mu
    nt.MU_SUN = mu
    a, k, h, ix, iy, lam0, zres = rv_to_native(np.array(r0), np.array(v0), mu)
    e = math.hypot(k, h); n = math.sqrt(mu/a**3); P = 2*math.pi/n
    print(f"\n  {name}: a = {a:.3f} km, e = {e:.9f}, period = {P/86400:.6f} d")
    print(f"    (derived from ONE Horizons state; nothing else is used as input)")
    rows = []
    for (t, r, v) in d[1:]:
        dt = (t - t0)*86400.0
        rp, vp = native_state(a, k, h, ix, iy, lam0, dt, mu)
        dr = np.linalg.norm(rp - np.array(r))
        rows.append((dt/86400.0, dr, dt/P))
    return a, e, P, rows, d

def main():
    print("=" * 94)
    print("THE NATIVE FORM vs JPL HORIZONS (DE441) -- real historical states, 2020-2024")
    print("=" * 94)
    print(f"  GM_sun = {GM_SUN_DE441:.11e} km^3/s^2 (DE441's own)")
    out = {}
    for path, name in (("mercury_4y.txt", "MERCURY"), ("earth_4y.txt", "EARTH"),
                       ("mars_4y.txt", "MARS")):
        a, e, P, rows, d = run(path, name)
        out[name] = (a, e, P, rows)
        print(f"    {'days':>8} {'revs':>7} {'|dr| km':>14} {'|dr|/a':>11}")
        for (dd, dr, rev) in rows[::18]:
            print(f"    {dd:>8.0f} {rev:>7.2f} {dr:>14.1f} {dr/a:>11.3e}")
        last = rows[-1]
        print(f"    after {last[0]:.0f} d ({last[2]:.1f} revs): {last[1]:.1f} km")
    print("\n" + "=" * 94)
    print("WHAT THE RESIDUAL IS -- a pure Kepler arc vs the real solar system")
    print("=" * 94)
    print("  the native form propagates a PURE TWO-BODY arc about the Sun's BODY CENTRE.")
    print("  Horizons integrates the full N-body system. So the residual is NOT method error:")
    print("  it is the PHYSICS THE MODEL OMITS -- planetary perturbations, and the Sun's own")
    print("  motion about the barycentre (the centre is accelerating, so a Kepler orbit about")
    print("  it is not exact even in a 2-body sense).")
    print(f"\n  {'body':>8} {'a (km)':>14} {'e':>11} {'4-yr residual km':>18} {'as a fraction of a':>19}")
    for name in ("MERCURY", "EARTH", "MARS"):
        a, e, P, rows = out[name]
        print(f"  {name:>8} {a:>14.1f} {e:>11.7f} {rows[-1][1]:>18.1f} {rows[-1][1]/a:>19.3e}")
    print("\n-- does the residual GROW like a secular term (t) or oscillate (bounded)? --")
    for name in ("MERCURY", "EARTH", "MARS"):
        a, e, P, rows = out[name]
        q = [r[1] for r in rows]
        n4 = len(q)//4
        print(f"  {name:>8} quartile means (km): {np.mean(q[:n4]):>10.1f} "
              f"{np.mean(q[n4:2*n4]):>10.1f} {np.mean(q[2*n4:3*n4]):>10.1f} "
              f"{np.mean(q[3*n4:]):>10.1f}")
    check("the fit reproduces each body's published period to 0.1%",
          all(abs(out[n][2]/86400.0 - p)/p < 1e-3
              for n, p in (("MERCURY", 87.9691), ("EARTH", 365.256363), ("MARS", 686.980))),
          ", ".join(f"{n} {out[n][2]/86400.0:.4f} d" for n in out))
    print("\n" + ("=== FAIL" if FAILED else "=== PASS") + f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0

if __name__ == "__main__":
    sys.exit(main())
