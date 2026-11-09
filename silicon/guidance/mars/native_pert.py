#!/usr/bin/env python3
"""native_pert.py -- the NATIVE first-order variational form on a heliocentric cruise arc,
with a TIME-DEPENDENT third-body force in place of J2.

Reuses tg_pair_inclined's basis6 / plane_rho / ref_state / dgrav3 unchanged -- the same
machinery work order 081200Z item 1 closed. Only the force and the clock origin differ.
"""
import math
import numpy as np
import tg_pair_inclined as tgi
from native_transfer import clock_M

def integrate6_pert(a, k, h, ix, iy, lam0, lam_end, t0, apert, N=8000):
    """integrate the 3-D variational equation in the CLOCK lam, with a(r,t).
       returns [(lam, t, dr, dr/dt)]. dt = rho/n dlam is the native clock."""
    n = math.sqrt(tgi.MU / a ** 3)
    M0 = clock_M(k, h, lam0)

    def t_of(lam):
        return t0 + (clock_M(k, h, lam) - M0) / n

    def rhs(lam, y):
        dr, dv = y                                  # dv = d(dr)/dlam
        rho = tgi.plane_rho(k, h, lam)
        rr, _ = tgi.ref_state(a, k, h, ix, iy, lam)
        acc = tgi.dgrav3(rr, dr) + apert(rr, t_of(lam))
        drho = k * math.sin(lam) - h * math.cos(lam)
        return (dv, (drho / rho) * dv + (rho * rho / (n * n)) * acc)

    hh = (lam_end - lam0) / N
    yy = (np.zeros(3), np.zeros(3))
    out = [(lam0, t0, np.zeros(3), np.zeros(3))]
    for j in range(N):
        lam = lam0 + j * hh
        k1 = rhs(lam, yy)
        y2 = (yy[0] + .5 * hh * k1[0], yy[1] + .5 * hh * k1[1])
        k2 = rhs(lam + .5 * hh, y2)
        y3 = (yy[0] + .5 * hh * k2[0], yy[1] + .5 * hh * k2[1])
        k3 = rhs(lam + .5 * hh, y3)
        y4 = (yy[0] + hh * k3[0], yy[1] + hh * k3[1])
        k4 = rhs(lam + hh, y4)
        yy = (yy[0] + (hh / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
              yy[1] + (hh / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))
        lam = lam0 + (j + 1) * hh
        rho = tgi.plane_rho(k, h, lam)
        out.append((lam, t_of(lam), yy[0].copy(), (n / rho) * yy[1]))
    return out

def params6(a, k, h, ix, iy, lam, dr, dvdt):
    """project a deviation onto the SIX native parameter directions.
       returns (delta_a, delta_k, delta_h, delta_lam, delta_ix, delta_iy), residual, cond."""
    B, Vb = tgi.basis6(a, k, h, ix, iy, lam)
    Mx = np.empty((6, 6))
    for c in range(6):
        Mx[0:3, c] = B[c]; Mx[3:6, c] = Vb[c]
    rhs = np.concatenate([dr, dvdt])
    sc = np.maximum(np.abs(Mx).max(axis=0), 1e-300)
    xs = np.linalg.solve(Mx / sc, rhs); x = xs / sc
    res = np.abs(Mx @ x - rhs).max() / max(np.abs(rhs).max(), 1e-300)
    sv = np.linalg.svd(Mx / sc, compute_uv=False)
    return x, res, sv[0] / sv[-1]
