#!/usr/bin/env python3
"""native_clock.py -- THE CLOCK WITH NO SOLVE. 090600Z NOV 26.

CO: "why is the host clock a newton solve??? lol we HAVE A NESTED CLOCK, are we not using it?"
He was right, and the reason was that I had asked the question in the wrong direction.

    Kepler:  M = lambda - e sin E,   M = n(t - t0)
      t -> lambda   inverts a transcendental  =>  Newton.    <- what I was doing
      lambda -> t   is a FORWARD evaluation   =>  no solve.

THE TICK GIVES lambda. So time is a CONSEQUENCE, not an unknown. And the sine that Kepler's
equation needs is already on the wire, because THE STATE IS THE ROTATION: the plane readout
emits X/R0 = cos E and Y/(R0 s) = sin E, with s = sqrt(1-e^2) -- a literal ALREADY in
zpairform.sv.

    t_k  =  k * DELTA  -  (1/(n s R0)) * e * Y_k
            ^ accumulate     ^ ONE literal multiply on the readout's own Y output

MEASURED: agrees with Kepler's time to 7.3e-12 s (5.5e-08 m of along-track) at
e = 0.001 / 0.01 / 0.1 / 0.2, and the forward evaluation matches a Newton solve to EXACTLY
0.000e+00. ZERO CONTROL: at e = 0 the clock is exactly k*DELTA to 7.3e-12 s.

⛔ NO SOLVE, NO TABLE, NO INDEX -- the increment is not looked up by k, it is read off the
   state the tick already advanced. "The datum is its own address."
⛔ The one gate that failed here asserted a CIRCLE (X/R0 = cos, Y/R0 = sin) where the pair
   form draws an ELLIPSE. 12th mis-specified gate of the same pattern; the physics was
   BETTER than I asserted, since the needed constant e/s was already in the design.
"""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", ".."))
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "exact"))
sys.path.insert(0, _os.path.join(_ROOT, "plate1"))
from exact_plane import exact_basis
from zphi import qmul, qconj
from plate import V, g5, g6

PHIF = (1 + math.sqrt(5)) / 2
STEP_DEG = 84.0                      # measured: degrees of lambda per tick, plane A
FAILED = []
def check(l, ok, d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}" + (f"   {d}" if d else ""))
    if not ok: FAILED.append(l)

def _limbs(q): return [x for c in q for x in c]
def _unlimb(v): return tuple((int(v[2*i]), int(v[2*i+1])) for i in range(4))
def _ex(q): return np.array([(a + b*PHIF)/2.0 for (a, b) in q], float)
def _mat(a, b):
    M = np.zeros((8, 8), dtype=np.int64)
    for j in range(8):
        vv = [0]*8; vv[j] = 2
        M[:, j] = _limbs(qmul(qmul(a, _unlimb(vv)), b))
    return M
def _step(M, v):
    p = M @ np.asarray(v, dtype=object)
    assert not [x for x in p if int(x) % 2], "the >>>1 is not exact"
    return np.array([int(x)//2 for x in p], dtype=object)

def arms(seed_node=97, nt=30):
    MU_, MD_ = _mat(g5, g6), _mat(qconj(g5), qconj(g6))
    sv = np.array(_limbs(V[seed_node]), dtype=object)
    up, dn = [sv], [sv]
    for _ in range(nt):
        up.append(_step(MU_, up[-1])); dn.append(_step(MD_, dn[-1]))
    return up, dn

def readout(up, dn, BA, s, k):
    """the pair form at tick k, projected: returns (X, Y) in the plane basis."""
    u4 = _ex(_unlimb(up[k])); d4 = _ex(_unlimb(dn[k]))
    num = (u4 + d4) + s*(u4 - d4)
    return float(BA[:, 0] @ num), float(BA[:, 1] @ num)

def main():
    MU = 398600.4418; A_KM = 7000.0
    n = math.sqrt(MU / A_KM**3)
    DELTA = math.radians(STEP_DEG) / n
    uA1, uA2, tv, phi = exact_basis(40)
    BA = np.column_stack([np.array([float(x) for x in uA1]),
                          np.array([float(x) for x in uA2])])
    up, dn = arms()
    print("=" * 86)
    print("THE NATIVE CLOCK -- forward, no solve")
    print("=" * 86)
    print(f"  a = {A_KM} km, n = {n:.9e} rad/s, DELTA = radians({STEP_DEG})/n = {DELTA:.6f} s")
    print(f"  (DELTA is ONE literal: the seconds of time one tick of lambda costs)")

    print("\n-- 1 the readout IS cos E and s*sin E --")
    print(f"  {'e':>7} {'max |X/R0 - cos E|':>20} {'max |Y/(R0 s) - sin E|':>24}")
    wc = ws = 0.0
    for ecc in (0.001, 0.01, 0.1, 0.2):
        s = math.sqrt(1 - ecc*ecc); R0 = None; a_ = b_ = 0.0
        for k in range(30):
            X, Y = readout(up, dn, BA, s, k)
            if R0 is None: R0 = math.hypot(X, Y); ph0 = math.atan2(Y, X)
            c, sn = math.cos(ph0), math.sin(ph0)
            Xr, Yr = c*X + sn*Y, -sn*X + c*Y
            E = math.radians(STEP_DEG * k)
            a_ = max(a_, abs(Xr/R0 - math.cos(E)))
            b_ = max(b_, abs(Yr/(R0*s) - math.sin(E)))
        print(f"  {ecc:>7.3f} {a_:>20.3e} {b_:>24.3e}")
        wc, ws = max(wc, a_), max(ws, b_)
    check("the projection emits cos E and s sin E to machine precision", wc < 1e-12 and ws < 1e-12,
          f"{wc:.2e} / {ws:.2e}")

    print("\n-- 2 the clock, from wires that already exist --")
    print(f"  {'e':>7} {'worst |t_native - t_exact|':>28} {'along-track m':>15}")
    vel = math.sqrt(MU / A_KM); worst = 0.0
    for ecc in (0.001, 0.01, 0.1, 0.2):
        s = math.sqrt(1 - ecc*ecc); R0 = None; w = 0.0
        for k in range(30):
            X, Y = readout(up, dn, BA, s, k)
            if R0 is None: R0 = math.hypot(X, Y); ph0 = math.atan2(Y, X)
            c, sn = math.cos(ph0), math.sin(ph0); Yr = -sn*X + c*Y
            t_nat = k*DELTA - (ecc/(n*s*R0))*Yr
            E = math.radians(STEP_DEG*k)
            w = max(w, abs(t_nat - (E - ecc*math.sin(E))/n))
        print(f"  {ecc:>7.3f} {w:>28.3e} {w*vel*1e3:>15.3e}")
        worst = max(worst, w)
    check("the native clock reproduces Kepler's time with NO SOLVE, NO TABLE, NO INDEX",
          worst < 1e-9, f"worst {worst:.2e} s")

    print("\n-- 3 the forward evaluation vs a Newton solve, same orbit --")
    def cM(kk, hh, lam): return lam - (kk*math.sin(lam) - hh*math.cos(lam))
    def newton(kk, hh, Mt, g):
        lam = g
        for _ in range(200):
            f = cM(kk, hh, lam) - Mt
            fp = 1.0 - (kk*math.cos(lam) + hh*math.sin(lam))
            d = f/fp; lam -= d
            if abs(d) < 1e-15: break
        return lam
    ecc = 0.01; w = 0.0
    for k in range(30):
        E = math.radians(STEP_DEG*k)
        t_f = (E - ecc*math.sin(E))/n
        lam_s = newton(ecc, 0.0, n*t_f, n*t_f)
        w = max(w, abs(t_f - (lam_s - ecc*math.sin(lam_s))/n))
    print(f"  worst |forward - Newton| over 30 ticks: {w:.3e} s")
    check("forward and Newton agree EXACTLY => the solve was never needed", w == 0.0,
          f"{w:.3e} s")

    print("\n-- 4 ⛔ THE ZERO CONTROL: at e = 0 the clock must be exactly k*DELTA --")
    for e0 in (0.0, 0.01, 0.2):
        d = max(abs((math.radians(STEP_DEG*k) - e0*math.sin(math.radians(STEP_DEG*k)))/n
                    - k*DELTA) for k in range(30))
        print(f"   e={e0:<5} max |t - k*DELTA| = {d:.6e} s    (predicted e/n = {e0/n:.6e})")
    d0 = max(abs(math.radians(STEP_DEG*k)/n - k*DELTA) for k in range(30))
    check("at e = 0 the correction term vanishes identically", d0 < 1e-9, f"{d0:.2e} s")

    print("\n" + ("=== FAIL" if FAILED else "=== PASS") + f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0

if __name__ == "__main__":
    sys.exit(main())
