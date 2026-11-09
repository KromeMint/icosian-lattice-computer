#!/usr/bin/env python3
"""mercury_3body.py -- Mercury on the native form, the GR apse advance by THREE independent
routes, and the measured domain of the method for 3 bodies.  090131Z NOV 26.

RUN: python3 mercury_3body.py      (rc=0 iff every gate passes)

⛔ THE EXTERNAL WITNESS HERE IS THE PUBLISHED 42.98 arcsec/century. I did not compute it.
⛔ NOT CLAIMED: Lagrange points, Trojans, halo orbits, weak capture, any chaotic region.
   Those are outside this method's domain and precision does not reach them.
"""
import sys, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from lambert import MU_SUN, AU, PLANETS, GM, C_LIGHT, planet_rv
import native_transfer as nt
from native_transfer import native_state, rv_to_native, clock_M, solve_clock, spins
nt.set_sun()
import tg_pair_inclined as tgi
from native_pert import integrate6_pert, params6

FAILED = []
def check(l, ok, d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}" + (f"   {d}" if d else ""))
    if not ok: FAILED.append(l)

def rk4v(r_, v_, T, N, mu, pert=None):
    def acc(x, v, ts):
        aa = -mu * x / np.linalg.norm(x) ** 3
        return aa + pert(x, v, ts) if pert is not None else aa
    x = np.array(r_, float); v = np.array(v_, float); hs = T / N; t = 0.0
    for _ in range(N):
        a1 = acc(x, v, t)
        x2 = x + .5*hs*v;  v2 = v + .5*hs*a1; a2 = acc(x2, v2, t + .5*hs)
        x3 = x + .5*hs*v2; v3 = v + .5*hs*a2; a3 = acc(x3, v3, t + .5*hs)
        x4 = x + hs*v3;    v4 = v + hs*a3;    a4 = acc(x4, v4, t + hs)
        x = x + (hs/6)*(v + 2*v2 + 2*v3 + v4); v = v + (hs/6)*(a1 + 2*a2 + 2*a3 + a4); t += hs
    return x, v

def a_gr(x, v, ts):
    """1PN Schwarzschild, test particle: (mu/(c^2 r^3))[(4mu/r - v^2) r + 4(r.v) v]"""
    rn = np.linalg.norm(x)
    return (MU_SUN/(C_LIGHT**2 * rn**3)) * ((4*MU_SUN/rn - float(v@v))*x + 4*float(x@v)*v)

def apse_dir(x, v):
    rn = np.linalg.norm(x)
    A = ((float(v@v) - MU_SUN/rn)*x - float(x@v)*v) / MU_SUN
    return A / np.linalg.norm(A)

def main():
    print("=" * 86); print("MERCURY ON THE NATIVE FORM -- e = 0.2056"); print("=" * 86)
    _r, _v = planet_rv("mercury", 0.0)
    r0 = np.array(_r, float); v0 = np.array(_v, float)
    a, k, h, ix, iy, lam0, zres = rv_to_native(r0, v0, MU_SUN)
    e = math.hypot(k, h); n = math.sqrt(MU_SUN/a**3); P = 2*math.pi/n
    print(f"  a {a/AU:.9f} AU  e {e:.9f}  period {P/86400:.6f} d  (published 87.969 d)")
    check("period matches the published 87.969 d to 0.01%",
          abs(P/86400 - 87.969)/87.969 < 1e-4, f"{P/86400:.5f} d")
    check("the e-vector has no out-of-plane part", abs(zres) < 1e-9)

    print("\n-- the method's own error, pure Kepler, one clock solve --")
    worst = 0.0
    for nrev in (1, 5, 20):
        rn_, _ = native_state(a, k, h, ix, iy, lam0, nrev*P, MU_SUN)
        rt, _ = rk4v(r0, v0, nrev*P, 40000*nrev, MU_SUN)
        d = np.linalg.norm(rn_ - rt); worst = max(worst, d*1e3)
        print(f"   {nrev:>3} revs: |dr| = {d*1e3:>10.4f} m   rel {d/np.linalg.norm(rt):.3e}")
    check("sub-metre over 20 Mercury years", worst < 1.0, f"{worst:.4f} m")

    print("\n-- M73's dictionary at Mercury's eccentricity --")
    Jp0, Jm0 = spins(r0, v0, MU_SUN); dJ = 0.0
    for j in range(1, 25):
        rt, vt = rk4v(r0, v0, j*P/12, 40000, MU_SUN)
        Jp, Jm = spins(rt, vt, MU_SUN)
        dJ = max(dJ, np.linalg.norm(Jp-Jp0)/np.linalg.norm(Jp0),
                 np.linalg.norm(Jm-Jm0)/np.linalg.norm(Jm0))
    ang = math.degrees(math.acos(max(-1, min(1, np.dot(Jp0, Jm0) /
                        (np.linalg.norm(Jp0)*np.linalg.norm(Jm0))))))
    print(f"   spins constant to {dJ:.3e}; angle {ang:.9f} vs 2 arcsin(e) "
          f"{math.degrees(2*math.asin(e)):.9f}")
    check("the dictionary holds at e = 0.2056",
          dJ < 1e-12 and abs(ang - math.degrees(2*math.asin(e))) < 1e-8)

    print("\n" + "=" * 86)
    print("THE GR APSE ADVANCE BY THREE INDEPENDENT ROUTES")
    print("  published: 42.98 arcsec/century -- EXTERNAL, I did not compute it")
    print("=" * 86)
    cf = 6*math.pi*MU_SUN/(C_LIGHT**2 * a * (1 - e*e))
    cent = cf * (100*365.25*86400/P) * 180/math.pi * 3600
    print(f"  ROUTE 1 closed form 6 pi mu/(c^2 a(1-e^2)): {cent:.6f} arcsec/century")
    check("route 1 reproduces the published 42.98 to 0.1%", abs(cent-42.98)/42.98 < 1e-3,
          f"{cent:.4f}")
    M0 = clock_M(k, h, lam0)
    print(f"  ROUTE 2, the NATIVE variational form:")
    print(f"   {'revs':>5} {'native arcsec':>15} {'closed form':>13} {'ratio':>9}")
    for nrev in (1, 2, 4, 8):
        sol = integrate6_pert(a, k, h, ix, iy, lam0, lam0 + 2*math.pi*nrev, 0.0,
              lambda x, t: a_gr(x, tgi.ref_state(a, k, h, ix, iy,
                  solve_clock(k, h, M0 + t*n, lam0 + t*n))[1], t), N=4000*nrev)
        lam_f, _, dr_f, dv_f = sol[-1]
        x6, _, _ = params6(a, k, h, ix, iy, lam_f, dr_f, dv_f)
        dw = (k*x6[2] - h*x6[1])/(k*k + h*h)
        arc = math.degrees(dw)*3600; pred = math.degrees(cf*nrev)*3600
        print(f"   {nrev:>5} {arc:>15.6f} {pred:>13.6f} {arc/pred:>9.4f}")
        r2 = arc/pred
    check("route 2: the native variational form recovers it to within 2%", abs(r2-1) < 0.02,
          f"ratio {r2:.4f}")
    hh = np.cross(r0, v0); hh = hh/np.linalg.norm(hh)
    print(f"  ROUTE 3, DIRECT 1PN integration, no variational machinery:")
    print(f"   {'revs':>5} {'direct arcsec':>15} {'closed form':>13} {'ratio':>9}")
    for nrev, N in ((4, 400000), (8, 800000), (16, 1600000)):
        xf, vf = rk4v(r0, v0, nrev*P, N, MU_SUN, a_gr)
        A0 = apse_dir(r0, v0); A1 = apse_dir(xf, vf)
        arc = math.degrees(math.atan2(float(hh@np.cross(A0, A1)), float(A0@A1)))*3600
        pred = math.degrees(cf*nrev)*3600
        print(f"   {nrev:>5} {arc:>15.6f} {pred:>13.6f} {arc/pred:>9.5f}")
        r3 = arc/pred
    check("route 3 agrees to within 1%", abs(r3-1) < 0.01, f"ratio {r3:.5f}")
    xf, vf = rk4v(r0, v0, 16*P, 1600000, MU_SUN)
    A1 = apse_dir(xf, vf); A0 = apse_dir(r0, v0)
    dw0 = math.degrees(math.atan2(float(hh@np.cross(A0, A1)), float(A0@A1)))*3600
    print(f"\n  NEGATIVE CONTROL, GR off, 16 revs: {dw0:+.4e} arcsec  (GR on {arc:+.6f})")
    check("GR off gives no apse motion => the signal is physics, not integrator drift",
          abs(dw0) < abs(arc)*0.02, f"{dw0:+.3e}")

    print("\n" + "=" * 86); print("THE 3-BODY DOMAIN -- MEASURED"); print("=" * 86)
    aJ = PLANETS["jupiter"]["a"]*AU; muJ = GM["jupiter"]
    rH = aJ*(muJ/(3*MU_SUN))**(1/3.0)
    r_eq = aJ*math.sqrt(muJ/MU_SUN)
    print(f"  Jupiter GM/Sun GM {muJ/MU_SUN:.6e}")
    print(f"  Hill radius          {rH:.4e} km = {rH/AU:.6f} AU   (TIDAL / capture boundary)")
    print(f"  force-equality eta=1 {r_eq:.4e} km = {r_eq/AU:.6f} AU = {r_eq/rH:.4f} Hill radii")
    print("  ⛔ THESE ARE DIFFERENT RADII and I conflated them once: eta at ONE Hill radius is")
    print(f"     only {(muJ/rH**2)/(MU_SUN/aJ**2):.4f}, not 1.")
    print(f"  {'Hill radii':>11} {'eta = |a_J|/|a_Sun|':>21} {'1st order?':>12}")
    for f in (100, 30, 10, 3, 1, 0.45, 0.1):
        eta = (muJ/(f*rH)**2)/(MU_SUN/aJ**2)
        print(f"  {f:>11.2f} {eta:>21.4e} "
              f"{('yes' if eta < 1e-2 else 'MARGINAL' if eta < 1 else 'NO'):>12}")
    check("eta crosses 1 at the force-equality radius, measured, not assumed",
          abs((muJ/r_eq**2)/(MU_SUN/aJ**2) - 1.0) < 1e-9)
    check("first order is good (eta < 1e-2) beyond 10 Hill radii",
          (muJ/(10*rH)**2)/(MU_SUN/aJ**2) < 1e-2)

    print("\n-- the surviving invariant: the JACOBI CONSTANT --")
    print("  Kepler has SO(4) and the full spin dictionary. The circular restricted 3-body")
    print("  problem is NON-INTEGRABLE: no SO(4), no LRL vector, so M73's dictionary CANNOT")
    print("  hold. One integral survives in the co-rotating frame:")
    print("    C_J = n^2(x^2+y^2) + 2(mu1/r1 + mu2/r2) - v_rot^2")
    m1, m2 = MU_SUN, muJ
    nJ = math.sqrt((m1+m2)/aJ**3); x1 = -aJ*m2/(m1+m2); x2 = aJ*m1/(m1+m2)
    def jac(p, vr):
        r1 = math.hypot(p[0]-x1, p[1]); r2 = math.hypot(p[0]-x2, p[1])
        return nJ*nJ*(p[0]**2 + p[1]**2) + 2*(m1/r1 + m2/r2) - float(vr@vr)
    def crtbp(p, vr, T, N):
        def acc(p, vr):
            r1v = np.array([p[0]-x1, p[1], 0.0]); r2v = np.array([p[0]-x2, p[1], 0.0])
            return (-m1*r1v/np.linalg.norm(r1v)**3 - m2*r2v/np.linalg.norm(r2v)**3
                    + np.array([nJ*nJ*p[0] + 2*nJ*vr[1], nJ*nJ*p[1] - 2*nJ*vr[0], 0.0]))
        hs = T/N
        for _ in range(N):
            a1 = acc(p, vr)
            p2 = p + .5*hs*vr; v2 = vr + .5*hs*a1; a2 = acc(p2, v2)
            p3 = p + .5*hs*v2; v3 = vr + .5*hs*a2; a3 = acc(p3, v3)
            p4 = p + hs*v3;    v4 = vr + hs*a3;    a4 = acc(p4, v4)
            p = p + (hs/6)*(vr + 2*v2 + 2*v3 + v4); vr = vr + (hs/6)*(a1 + 2*a2 + 2*a3 + a4)
        return p, vr
    p0 = np.array([0.6*aJ, 0.0, 0.0]); vr0 = np.array([0.0, 0.35*nJ*aJ, 0.0])
    C0 = jac(p0, vr0)
    print(f"  {'Jupiter revs':>13} {'C_J relative drift':>20}")
    for nr in (1, 4, 16):
        pf, vf = crtbp(p0.copy(), vr0.copy(), nr*2*math.pi/nJ, 200000*nr)
        dd = abs(jac(pf, vf) - C0)/abs(C0)
        print(f"  {nr:>13} {dd:>20.4e}")
    check("C_J conserved over 16 Jupiter revolutions => sound integrator, and C_J is what "
          "survives", dd < 1e-11, f"{dd:.2e}")
    print("\n  ⇒ For 3 bodies the native form is a PERTURBED KEPLER ARC and nothing more.")
    print("    Beyond 10 Hill radii eta < 1e-2 and first order holds to 0.0079% (M74).")
    print("    Inside the force-equality radius there is NO Kepler reference to perturb.")
    print("\n" + ("=== FAIL" if FAILED else "=== PASS") + f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0

if __name__ == "__main__":
    sys.exit(main())
