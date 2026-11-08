#!/usr/bin/env python3
"""tg_pair_inclined.py -- THE INCLINED CASE. The plane's orientation is a RODRIGUES VECTOR.

M47 closed item 1 for i = 0: the short-period coefficients are derived (not fitted) on the pair
form's own regular directions, validated against a true propagation, apse rate to 0.08%, da/dt
consistent with zero, no 1/e pole. THE SCOPE LIMIT WAS i = 0, radial-only J2, exactly planar.
This lifts it.

⇒⇒ THE STRUCTURE, AND IT IS THE SAME TRICK TWICE:
M45 removed the omega pole by carrying the eccentricity as a VECTOR eps = e e^(i w) = k + i h
instead of the pair (e, w), because w is undefined at e = 0. THE INCLINATION HAS THE IDENTICAL
DEFECT: Omega is undefined at i = 0. So carry the plane's orientation as a VECTOR too --
specifically the RODRIGUES (Gibbs) VECTOR of the rotation that tilts the orbit plane:

    g = tan(i/2) * nhat = (ix, iy, 0),   nhat = (cos Omega, sin Omega, 0)  = the node line
    M(g) = I + 2 (G + G^2) / (1 + |g|^2),   G = skew(g)

⚑ M(0) = I exactly, M is a polynomial in (ix, iy) over (1 + |g|^2), and NO ANGLE APPEARS. Omega
  never appears alone, exactly as omega never appears alone in M45's form. ⇒ THE PLANE'S
  ORIENTATION AND THE ORBIT'S SHAPE ARE THE SAME KIND OF OBJECT: a vector that degenerates to
  zero rather than an angle that becomes undefined.

⇒ AND IT MAKES THE WHOLE PLANAR RESULT REUSABLE WITHOUT RE-DERIVATION:
      r = M(ix,iy) . r_plane(a, k, h, lam)       V = M(ix,iy) . V_plane(a, k, h, lam)
  so  dr/d{a,k,h,lam} = M . [the planar partials M46 already fixed]
  and dr/d{ix,iy}     = (dM/d{ix,iy}) . r_plane
  THE FOUR PLANAR DIRECTIONS ARE REUSED UNCHANGED -- including M46's velocity terms (dn/da and
  drho/d*), which is the bug that took three milestones to find. Only TWO directions are new.

⛔ THE FORCE IS DONE IN CARTESIAN, SO NO ANGLE CONVENTION CAN BE WRONG:
    a_J2 = -(3 J2 MU RE^2 / 2 r^5) * [ x(1 - 5z^2/r^2), y(1 - 5z^2/r^2), z(3 - 5z^2/r^2) ]
  At z = 0 this must reduce to the planar f_r = -(3/2) J2 MU RE^2 / r^4 that M44-M47 validated.
  THAT IS A CONTROL, NOT A COMMENT, and it is gated below.

⛔⛔ THE CONTROL THAT MATTERS MOST -- THE REDUCTION:
  at ix = iy = 0 the 6-D extraction MUST reproduce the verified 4-D planar extraction's
  coefficients. New code that cannot reproduce the old verified result in the limit is not an
  extension of it. This is the gate I would have wanted in M43 and did not have.

⛔ EXTERNAL WITNESSES (things the code is never told): J2 is CONSERVATIVE and AXISYMMETRIC, so
  energy and the z-component of angular momentum are conserved ⇒ a HAS NO SECULAR DRIFT and
  NEITHER DOES THE INCLINATION. The node and apse DO precess. Compared against a true 3-D
  propagation AT MATCHED RESOLUTION (M47: both estimators go as 1/N, so an unmatched comparison
  is meaningless).
"""
import math
import numpy as np

FAILED = []
def check(label, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"   {detail}" if detail else ""))
    if not ok:
        FAILED.append(label)
    return ok

MU = 398600.4418
RE = 6378.137
J2 = 1.08262668e-3


# ---------------------------------------------------------------------------------------------
# THE PLANE AS A RODRIGUES VECTOR. No Omega, no i, no angle anywhere.
# ---------------------------------------------------------------------------------------------
def skew(g):
    return np.array([[0.0, -g[2], g[1]], [g[2], 0.0, -g[0]], [-g[1], g[0], 0.0]])


def rot_M(ix, iy):
    g = np.array([ix, iy, 0.0])
    G = skew(g)
    D = 1.0 + ix * ix + iy * iy
    return np.eye(3) + 2.0 * (G + G @ G) / D


def rot_dM(ix, iy):
    """dM/dix and dM/diy, analytic."""
    g = np.array([ix, iy, 0.0])
    G = skew(g)
    D = 1.0 + ix * ix + iy * iy
    out = []
    for c, dg in ((0, np.array([1.0, 0.0, 0.0])), (1, np.array([0.0, 1.0, 0.0]))):
        dG = skew(dg)
        dD = 2.0 * (ix if c == 0 else iy)
        num = G + G @ G
        dnum = dG + dG @ G + G @ dG
        out.append(2.0 * dnum / D - 2.0 * num * dD / (D * D))
    return out[0], out[1]


# ---------------------------------------------------------------------------------------------
# THE PLANAR REGULAR FORM -- M45's, unchanged. k = e cos(pi-bar), h = e sin(pi-bar).
# ---------------------------------------------------------------------------------------------
def plane_rho(k, h, lam):
    return 1.0 - (k * math.cos(lam) + h * math.sin(lam))


def plane_r(a, k, h, lam):
    u = k * k + h * h
    s = math.sqrt(1.0 - u)
    A = (1.0 + s) / 2.0
    # eps^2 / (2(1+s)) with eps = k + i h, written in reals
    er, ei = k, h
    e2r, e2i = er * er - ei * ei, 2.0 * er * ei
    Br, Bi = e2r / (2.0 * (1.0 + s)), e2i / (2.0 * (1.0 + s))
    cl, sl = math.cos(lam), math.sin(lam)
    # A e^(i lam) + B e^(-i lam) - eps
    x = a * (A * cl + (Br * cl + Bi * sl) - er)
    y = a * (A * sl + (Bi * cl - Br * sl) - ei)
    return np.array([x, y, 0.0])


def plane_partials(a, k, h, lam):
    """the four planar position partials and the four planar VELOCITY partials.
    ⚑ THE VELOCITY ONES CARRY M46's FIX (dn/da and drho/d*) -- reused, not re-derived."""
    n = math.sqrt(MU / a ** 3)
    u = k * k + h * h
    s = math.sqrt(1.0 - u)
    A = (1.0 + s) / 2.0
    cl, sl = math.cos(lam), math.sin(lam)
    rho = plane_rho(k, h, lam)

    def cx(zr, zi, wr, wi):          # complex multiply as reals
        return zr * wr - zi * wi, zr * wi + zi * wr

    er, ei = k, h
    e2r, e2i = cx(er, ei, er, ei)
    den = 2.0 * (1.0 + s)
    Br, Bi = e2r / den, e2i / den

    # d/dk, d/dh of A and of B
    dA_dk, dA_dh = -k / (2.0 * s), -h / (2.0 * s)
    # dB/dk = eps/(1+s) + eps^2 k /(2 s (1+s)^2)
    t1r, t1i = er / (1.0 + s), ei / (1.0 + s)
    f2 = k / (2.0 * s * (1.0 + s) ** 2)
    dB_dk = (t1r + e2r * f2, t1i + e2i * f2)
    # dB/dh = i eps/(1+s) + eps^2 h /(2 s (1+s)^2)
    t2r, t2i = -ei / (1.0 + s), er / (1.0 + s)
    f3 = h / (2.0 * s * (1.0 + s) ** 2)
    dB_dh = (t2r + e2r * f3, t2i + e2i * f3)

    def build(Acoef, Bcoef, off):
        """a[Acoef e^(i lam) + Bcoef e^(-i lam) - off] as a 3-vector."""
        br, bi = Bcoef
        x = a * (Acoef * cl + (br * cl + bi * sl) - off[0])
        y = a * (Acoef * sl + (bi * cl - br * sl) - off[1])
        return np.array([x, y, 0.0])

    r_a = plane_r(a, k, h, lam) / a
    r_k = build(dA_dk, dB_dk, (1.0, 0.0))
    r_h = build(dA_dh, dB_dh, (0.0, 1.0))
    # dr/dlam = a[i A e^(i lam) - i B e^(-i lam)]
    r_l = np.array([a * (-A * sl - (Bi * cl - Br * sl)),
                    a * (A * cl - (-(Br * cl + Bi * sl))), 0.0])
    # correct dr/dlam cleanly: d/dlam of (A cl + Br cl + Bi sl) and (A sl + Bi cl - Br sl)
    r_l = np.array([a * (-A * sl - Br * sl + Bi * cl),
                    a * (A * cl - Bi * sl - Br * cl), 0.0])

    # ---- velocity partials. V = (n/rho) dr/dlam, and BOTH n and rho vary (M46). -----------
    Zl = r_l
    # d(dr/dlam)/d{a,k,h,lam}
    dZl_da = Zl / a
    dZl_dk = np.array([a * (-dA_dk * sl - dB_dk[0] * sl + dB_dk[1] * cl),
                       a * (dA_dk * cl - dB_dk[1] * sl - dB_dk[0] * cl), 0.0])
    dZl_dh = np.array([a * (-dA_dh * sl - dB_dh[0] * sl + dB_dh[1] * cl),
                       a * (dA_dh * cl - dB_dh[1] * sl - dB_dh[0] * cl), 0.0])
    dZl_dl = np.array([a * (-A * cl - Br * cl - Bi * sl),
                       a * (-A * sl - Bi * cl + Br * sl), 0.0])
    drho_dk, drho_dh = -cl, -sl
    drho_dl = k * sl - h * cl
    V_a = (-1.5 * n / a) / rho * Zl + (n / rho) * dZl_da
    V_k = -(n / rho ** 2) * drho_dk * Zl + (n / rho) * dZl_dk
    V_h = -(n / rho ** 2) * drho_dh * Zl + (n / rho) * dZl_dh
    V_l = -(n / rho ** 2) * drho_dl * Zl + (n / rho) * dZl_dl
    Vp = (n / rho) * Zl
    return [r_a, r_k, r_h, r_l], [V_a, V_k, V_h, V_l], Vp


def ref_state(a, k, h, ix, iy, lam):
    M = rot_M(ix, iy)
    rp = plane_r(a, k, h, lam)
    _, _, Vp = plane_partials(a, k, h, lam)
    return M @ rp, M @ Vp


def basis6(a, k, h, ix, iy, lam):
    """six position directions and six velocity directions, in 3-D."""
    M = rot_M(ix, iy)
    dMx, dMy = rot_dM(ix, iy)
    rpart, Vpart, Vp = plane_partials(a, k, h, lam)
    rp = plane_r(a, k, h, lam)
    B = [M @ rpart[0], M @ rpart[1], M @ rpart[2], M @ rpart[3], dMx @ rp, dMy @ rp]
    Vb = [M @ Vpart[0], M @ Vpart[1], M @ Vpart[2], M @ Vpart[3], dMx @ Vp, dMy @ Vp]
    return B, Vb


# ---------------------------------------------------------------------------------------------
# THE FORCE, IN CARTESIAN. No angle convention to get wrong.
# ---------------------------------------------------------------------------------------------
def a_j2(r, j2):
    if j2 == 0.0:
        return np.zeros(3)
    x, y, z = r
    rn = math.sqrt(x * x + y * y + z * z)
    c = -1.5 * j2 * MU * RE * RE / rn ** 5
    t = 5.0 * z * z / (rn * rn)
    return np.array([c * x * (1.0 - t), c * y * (1.0 - t), c * z * (3.0 - t)])


def a_kep(r):
    rn = math.sqrt(r @ r)
    return -MU * r / rn ** 3


def dgrav3(r0, dr):
    rn = math.sqrt(r0 @ r0)
    return -MU * dr / rn ** 3 + 3.0 * MU * r0 * float(r0 @ dr) / rn ** 5


def integrate6(a, k, h, ix, iy, j2, nrev=1.0, N=8000):
    """the 3-D variational equation, integrated in the CLOCK lam."""
    n = math.sqrt(MU / a ** 3)

    def rhs(lam, y):
        dr, dv = y                                   # dv = d(dr)/dlam
        rho = plane_rho(k, h, lam)
        rr, _ = ref_state(a, k, h, ix, iy, lam)
        acc = dgrav3(rr, dr) + a_j2(rr, j2)
        drho = k * math.sin(lam) - h * math.cos(lam)
        return (dv, (drho / rho) * dv + (rho * rho / (n * n)) * acc)

    hh = 2.0 * math.pi * nrev / N
    yy = (np.zeros(3), np.zeros(3))
    out = [(0.0, np.zeros(3), np.zeros(3))]
    for j in range(N):
        lam = j * hh
        k1 = rhs(lam, yy)
        y2 = (yy[0] + .5 * hh * k1[0], yy[1] + .5 * hh * k1[1])
        k2 = rhs(lam + .5 * hh, y2)
        y3 = (yy[0] + .5 * hh * k2[0], yy[1] + .5 * hh * k2[1])
        k3 = rhs(lam + .5 * hh, y3)
        y4 = (yy[0] + hh * k3[0], yy[1] + hh * k3[1])
        k4 = rhs(lam + hh, y4)
        yy = (yy[0] + (hh / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
              yy[1] + (hh / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))
        lam = (j + 1) * hh
        rho = plane_rho(k, h, lam)
        out.append((lam, yy[0].copy(), (n / rho) * yy[1]))
    return out


def extract6(a, k, h, ix, iy, j2, nrev=4.0, N=16000):
    n = math.sqrt(MU / a ** 3)
    sol = integrate6(a, k, h, ix, iy, j2, nrev=nrev, N=N)
    co = [[] for _ in range(6)]
    wc = wr = 0.0
    for lam, dr, dvdt in sol:
        B, Vb = basis6(a, k, h, ix, iy, lam)
        Mx = np.empty((6, 6))
        for c in range(6):
            Mx[0:3, c] = B[c]
            Mx[3:6, c] = Vb[c]
        rhs = np.concatenate([dr, dvdt])
        sc = np.maximum(np.abs(Mx).max(axis=0), 1e-300)
        xs = np.linalg.solve(Mx / sc, rhs)
        x = xs / sc
        co_res = np.abs(Mx @ x - rhs).max() / max(np.abs(rhs).max(), 1e-300)
        sv = np.linalg.svd(Mx / sc, compute_uv=False)
        wc = max(wc, sv[0] / sv[-1])
        wr = max(wr, co_res)
        for c in range(6):
            co[c].append(x[c])
    lams = [r[0] for r in sol]
    e = math.hypot(k, h)
    ts = [(lam - (k * math.sin(lam) - h * math.cos(lam))) / n for lam in lams]
    ts = [(lam - e * math.sin(lam - math.atan2(h, k))) / n for lam in lams]
    return dict(lams=lams, ts=ts, coeffs=co, cond=wc, solve_res=wr, sol=sol)


def sec_per(lams, ts, vals, nrev):
    nr = int(round(nrev))
    bu = [[] for _ in range(nr)]
    bt = [[] for _ in range(nr)]
    for j, lam in enumerate(lams):
        kk = min(int(lam / (2 * math.pi)), nr - 1)
        bu[kk].append(vals[j]); bt[kk].append(ts[j])
    m = [sum(v) / len(v) for v in bu]
    tm = [sum(v) / len(v) for v in bt]
    xb, yb = sum(tm) / nr, sum(m) / nr
    den = sum((t - xb) ** 2 for t in tm)
    rate = sum((tm[j] - xb) * (m[j] - yb) for j in range(nr)) / den if den else 0.0
    inter = yb - rate * xb
    return rate, [vals[j] - (inter + rate * ts[j]) for j in range(len(vals))]


# ---------------------------------------------------------------------------------------------
# TRUTH: a real 3-D propagation, osculating a and inclination off the state.
# ---------------------------------------------------------------------------------------------
def truth3(a, k, h, ix, iy, j2, nrev, N):
    n = math.sqrt(MU / a ** 3)
    T = 2 * math.pi / n
    r, v = ref_state(a, k, h, ix, iy, 0.0)
    hh = T * nrev / N
    ts, av, iv, nv = [], [], [], []

    def acc(rr):
        return a_kep(rr) + a_j2(rr, j2)

    for j in range(N + 1):
        rn = math.sqrt(r @ r)
        v2 = float(v @ v)
        hv = np.cross(r, v)
        hn = math.sqrt(hv @ hv)
        ts.append(j * hh)
        av.append(1.0 / (2.0 / rn - v2 / MU))
        iv.append(math.acos(max(-1.0, min(1.0, hv[2] / hn))))
        nv.append(math.atan2(hv[0], -hv[1]))          # RAAN
        a1v, a1a = v, acc(r)
        r2, v2b = r + .5 * hh * a1v, v + .5 * hh * a1a
        a2v, a2a = v2b, acc(r2)
        r3, v3 = r + .5 * hh * a2v, v + .5 * hh * a2a
        a3v, a3a = v3, acc(r3)
        r4, v4 = r + hh * a3v, v + hh * a3a
        a4v, a4a = v4, acc(r4)
        r = r + (hh / 6) * (a1v + 2 * a2v + 2 * a3v + a4v)
        v = v + (hh / 6) * (a1a + 2 * a2a + 2 * a3a + a4a)
    return ts, av, iv, nv


def revslope(ts, vals, nrev):
    T = ts[-1] / nrev
    nr = int(nrev)
    b, bt = [[] for _ in range(nr)], [[] for _ in range(nr)]
    for j, t in enumerate(ts):
        kk = min(int(t / T), nr - 1)
        b[kk].append(vals[j]); bt[kk].append(t)
    m = [sum(x) / len(x) for x in b]
    tm = [sum(x) / len(x) for x in bt]
    xb, yb = sum(tm) / nr, sum(m) / nr
    return (sum((tm[i] - xb) * (m[i] - yb) for i in range(nr))
            / sum((tm[i] - xb) ** 2 for i in range(nr)))


def main():
    print("=" * 94)
    print("THE INCLINED CASE -- the plane's orientation is a RODRIGUES VECTOR, not two angles")
    print("=" * 94)
    a = 7000.0
    print(f"\n  g = tan(i/2) * (cos Omega, sin Omega, 0) = (ix, iy, 0)")
    print(f"  M(g) = I + 2 (G + G^2)/(1 + |g|^2),  G = skew(g)")
    print(f"  r = M . r_plane(a, k, h, lam)      -- the planar partials are REUSED UNCHANGED")

    # ---- R1: the rotation is a rotation ------------------------------------------------
    print("\n-- R1  M IS A ROTATION, and M(0) = I --")
    worst_o = worst_i = 0.0
    for ix in (0.0, 0.05, 0.2, 0.5, 1.0):
        for iy in (0.0, 0.1, 0.3, 0.8):
            M = rot_M(ix, iy)
            worst_o = max(worst_o, np.abs(M @ M.T - np.eye(3)).max(),
                          abs(np.linalg.det(M) - 1.0))
    worst_i = np.abs(rot_M(0.0, 0.0) - np.eye(3)).max()
    check("M is orthogonal with det +1 for all (ix, iy)", worst_o < 1e-12,
          f"max |M M^T - I| and |det-1| = {worst_o:.3e}")
    check("M(0,0) == I exactly -- i = 0 is NOT a special case", worst_i == 0.0,
          f"max |M(0)-I| = {worst_i:.3e}")
    # the Rodrigues vector really encodes tan(i/2) about the node
    worst_ang = 0.0
    for inc in (0.0, 0.1, 0.5, 1.0, 1.5):
        for om in (0.0, 0.7, 2.0, 4.5):
            ix, iy = math.tan(inc / 2) * math.cos(om), math.tan(inc / 2) * math.sin(om)
            M = rot_M(ix, iy)
            # the orbit normal must be at inclination inc
            w = M @ np.array([0.0, 0.0, 1.0])
            worst_ang = max(worst_ang, abs(math.acos(max(-1, min(1, w[2]))) - inc))
    check("(ix,iy) encodes inclination about the node line", worst_ang < 1e-12,
          f"max inclination error = {worst_ang:.3e} rad")

    # ---- R2: the Cartesian force reduces to the validated planar one -------------------
    print("\n-- R2  THE CARTESIAN J2 FORCE REDUCES TO THE VALIDATED PLANAR f_r AT z = 0 --")
    worst_f = 0.0
    for rr in (6800.0, 7000.0, 9000.0):
        for th in (0.0, 0.9, 2.2, 5.0):
            r = np.array([rr * math.cos(th), rr * math.sin(th), 0.0])
            ac = a_j2(r, J2)
            planar = -1.5 * J2 * MU * RE * RE / rr ** 4
            got = float(ac @ (r / rr))
            worst_f = max(worst_f, abs(got - planar) / abs(planar), abs(ac[2]))
    check("a_J2 at z=0 == -(3/2) J2 MU RE^2 / r^4 radial, and a_z == 0", worst_f < 1e-12,
          f"max relative error = {worst_f:.3e}")

    # ---- R3: THE REDUCTION CONTROL -- the new code must reproduce the verified old -----
    print("\n-- R3  REDUCTION: at ix = iy = 0 the 6-D extraction must reproduce the --")
    print("       VERIFIED 4-D planar result. New code that cannot reproduce the old")
    print("       verified result in the limit is not an extension of it.")
    import importlib, sys as _s
    _s.path.insert(0, '.')
    P = importlib.import_module('tg_pair_regular')
    e0 = 0.01
    r6 = extract6(a, e0, 0.0, 0.0, 0.0, J2, nrev=4.0, N=16000)
    r4 = P.extract(a, e0, J2, nrev=4.0, N=16000)
    T = 2 * math.pi / math.sqrt(MU / a ** 3)
    names = ("delta_a", "delta_k", "delta_h", "delta_lam")
    print(f"\n     {'coefficient':<12} {'6-D secular':>16} {'4-D secular':>16} {'ratio':>9}")
    worst_red = 0.0
    for c in range(4):
        s6, _ = sec_per(r6['lams'], r6['ts'], r6['coeffs'][c], 4.0)
        s4, _ = P.sec_per(r4['Es'], r4['ts'], r4['coeffs'][c], 4.0)
        rat = s6 / s4 if s4 != 0 else float('nan')
        if abs(s4) > 1e-20:
            worst_red = max(worst_red, abs(rat - 1.0))
        print(f"     {names[c]:<12} {s6:>16.6e} {s4:>16.6e} {rat:>9.5f}")
    check("6-D reduces to the verified 4-D planar result at i = 0", worst_red < 1e-6,
          f"worst coefficient deviation {worst_red:.3e}")
    # and the out-of-plane coefficients must be IDENTICALLY ZERO at i=0 with planar forcing
    oop = max(max(abs(v) for v in r6['coeffs'][c]) for c in (4, 5))
    check("out-of-plane coefficients are 0 when the force is in-plane", oop < 1e-18,
          f"max |delta_ix|,|delta_iy| = {oop:.3e}")

    # ---- R4: ZERO control --------------------------------------------------------------
    print("\n-- R4  ZERO CONTROL at a real inclination --")
    inc, om = math.radians(51.6), 0.7
    ix0, iy0 = math.tan(inc / 2) * math.cos(om), math.tan(inc / 2) * math.sin(om)
    rz = extract6(a, e0, 0.0, ix0, iy0, 0.0, nrev=1.0, N=4000)
    mz = max(max(abs(v) for v in rz['coeffs'][c]) for c in range(6))
    check("J2 = 0 -> all six coefficients exactly 0", mz == 0.0, f"max = {mz:.6e}")

    # ---- R5: the inclined extraction, and the external witnesses -----------------------
    print(f"\n-- R5  THE INCLINED EXTRACTION. i = {math.degrees(inc):.1f} deg, "
          f"Omega = {math.degrees(om):.1f} deg, e = {e0} --")
    r = extract6(a, e0, 0.0, ix0, iy0, J2, nrev=4.0, N=16000)
    print(f"     worst solve residual = {r['solve_res']:.3e}   "
          f"condition number = {r['cond']:.4e}")
    nm6 = ("delta_a", "delta_k", "delta_h", "delta_lam", "delta_ix", "delta_iy")
    print(f"\n     {'coefficient':<12} {'secular rate':>16} {'per rev':>15} {'PERIODIC peak':>15}")
    rates = {}
    pers = {}
    for c in range(6):
        rt, pp = sec_per(r['lams'], r['ts'], r['coeffs'][c], 4.0)
        rates[c] = rt
        pers[c] = pp
        print(f"     {nm6[c]:<12} {rt:>16.6e} {rt*T:>15.6e} {max(abs(v) for v in pp):>15.6e}")

    print("\n-- R6  EXTERNAL WITNESSES: J2 is CONSERVATIVE and AXISYMMETRIC, so energy and --")
    print("       Hz are conserved => a AND THE INCLINATION HAVE NO SECULAR DRIFT.")
    print("       The node and apse DO precess. Compared AT MATCHED RESOLUTION (M47).")
    print(f"\n     {'steps/rev':>10} {'MINE da/dt':>15} {'TRUTH da/dt':>15}"
          f" {'MINE di/dt':>15} {'TRUTH di/dt':>15}")
    for spr in (4000, 8000):
        N = int(spr * 4)
        rr = extract6(a, e0, 0.0, ix0, iy0, J2, nrev=4.0, N=N)
        mda, _ = sec_per(rr['lams'], rr['ts'], rr['coeffs'][0], 4.0)
        # di/dt from the (ix,iy) rates: i = 2 arctan|g|, so di/dt = 2/(1+|g|^2) d|g|/dt
        mgx, _ = sec_per(rr['lams'], rr['ts'], rr['coeffs'][4], 4.0)
        mgy, _ = sec_per(rr['lams'], rr['ts'], rr['coeffs'][5], 4.0)
        gn = math.hypot(ix0, iy0)
        dgn = (ix0 * mgx + iy0 * mgy) / gn
        mdi = 2.0 / (1.0 + gn * gn) * dgn
        ts, av, iv, nv = truth3(a, e0, 0.0, ix0, iy0, J2, 4.0, N)
        tda = revslope(ts, av, 4.0)
        tdi = revslope(ts, iv, 4.0)
        print(f"     {spr:>10} {mda:>15.6e} {tda:>15.6e} {mdi:>15.6e} {tdi:>15.6e}")
    print("\n     (both da/dt and di/dt should scale as 1/N in BOTH columns -- M47 showed")
    print("      these estimators have 1/N floors, so a nonzero value that HALVES when")
    print("      steps double is a floor, not a drift.)")

    print("\n" + "=" * 94)
    if FAILED:
        print(f"=== FAIL  ({len(FAILED)} gate(s) did not pass)")
        for f in FAILED:
            print(f"      - {f}")
    else:
        print("=== PASS  (all gates, each with its control)")
    print("=" * 94)
    return 1 if FAILED else 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
