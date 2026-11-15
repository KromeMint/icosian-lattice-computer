#!/usr/bin/env python3
"""native_transfer.py -- the NATIVE pair form on a heliocentric Mars transfer arc.

WHAT IS BEING MEASURED: the error of the native 6-parameter pair form (a,k,h,ix,iy,lam)
+ the regular clock, against an RK4 truth integration FROM THE SAME INITIAL STATE.
⛔ THIS IS THE METHOD'S ERROR. It is NOT the intercept error -- the planetary ephemeris is a
   separate external input and is reported separately. Conflating them is M22's error.
"""
import os as _os
_ROOT = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", ".."))
import math, sys
import numpy as np
sys.path.insert(0, _os.path.join(_ROOT, "silicon/guidance"))
import tg_pair_inclined as tgi

MU_SUN = 1.32712440018e11

def set_sun():
    tgi.MU = MU_SUN          # the native geometry is body-agnostic; MU is F17 calibration

def rv_to_native(r, v, mu):
    """r,v -> (a,k,h,ix,iy,lam). NO Omega, NO argp, NO inclination angle carried."""
    r = np.asarray(r, float); v = np.asarray(v, float)
    rn = np.linalg.norm(r); vn = np.linalg.norm(v)
    a = 1.0 / (2.0 / rn - vn * vn / mu)
    evec = ((vn * vn - mu / rn) * r - np.dot(r, v) * v) / mu
    hv = np.cross(r, v); hh = hv / np.linalg.norm(hv)
    cz = np.cross(np.array([0.0, 0.0, 1.0]), hh)
    s = np.linalg.norm(cz)
    if s < 1e-14:
        ix = iy = 0.0
    else:
        inc = math.atan2(s, hh[2])
        n̂ = cz / s
        t = math.tan(inc / 2.0)
        ix, iy = t * n̂[0], t * n̂[1]
    M = tgi.rot_M(ix, iy)
    ep = M.T @ evec
    k, h = float(ep[0]), float(ep[1])
    rp = M.T @ r
    w = math.atan2(h, k)
    cw, sw = math.cos(w), math.sin(w)
    X = cw * rp[0] + sw * rp[1]
    Y = -sw * rp[0] + cw * rp[1]
    e = math.hypot(k, h); sq = math.sqrt(max(0.0, 1.0 - e * e))
    E = math.atan2(Y / (a * sq), X / a + e)
    return a, k, h, ix, iy, w + E, float(ep[2])

def clock_M(k, h, lam):
    """the regular Kepler equation's left side: lam - e sin E, written with NO omega.
       e sin E = k sin(lam) - h cos(lam)."""
    return lam - (k * math.sin(lam) - h * math.cos(lam))

def solve_clock(k, h, Mtarget, lam0):
    lam = lam0
    for _ in range(200):
        f = clock_M(k, h, lam) - Mtarget
        fp = 1.0 - (k * math.cos(lam) + h * math.sin(lam))
        d = f / fp
        lam -= d
        if abs(d) < 1e-15:
            break
    return lam

def native_state(a, k, h, ix, iy, lam0, dt, mu):
    """propagate dt seconds in the native form. ONE clock solve -- no integration."""
    n = math.sqrt(mu / a ** 3)
    Mt = clock_M(k, h, lam0) + n * dt
    lam = solve_clock(k, h, Mt, lam0 + n * dt)
    return tgi.ref_state(a, k, h, ix, iy, lam)

def rk4(r0, v0, T, N, mu, extra=None):
    def acc(x):
        a = -mu * x / np.linalg.norm(x) ** 3
        if extra is not None:
            a = a + extra(x)
        return a
    x = np.array(r0, float); v = np.array(v0, float); hs = T / N
    for _ in range(N):
        k1v, k1a = v, acc(x)
        k2v, k2a = v + .5 * hs * k1a, acc(x + .5 * hs * k1v)
        k3v, k3a = v + .5 * hs * k2a, acc(x + .5 * hs * k2v)
        k4v, k4a = v + hs * k3a, acc(x + hs * k3v)
        x = x + (hs / 6) * (k1v + 2 * k2v + 2 * k3v + k4v)
        v = v + (hs / 6) * (k1a + 2 * k2a + 2 * k3a + k4a)
    return x, v

def spins(r, v, mu):
    """M73's native dictionary: J+- = (L +- D)/2, D = A sqrt(mu a)."""
    r = np.asarray(r, float); v = np.asarray(v, float)
    rn = np.linalg.norm(r); vn = np.linalg.norm(v)
    L = np.cross(r, v)
    A = ((vn * vn - mu / rn) * r - np.dot(r, v) * v) / mu
    a = 1.0 / (2.0 / rn - vn * vn / mu)
    D = A * math.sqrt(mu * a)
    return (L + D) / 2.0, (L - D) / 2.0
