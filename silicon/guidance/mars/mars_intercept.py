#!/usr/bin/env python3
"""mars_intercept.py -- the NATIVE pair form on an Earth->Mars intercept. 090131Z NOV 26.

RUN: python3 mars_intercept.py        (rc=0 iff every gate passes)

WHAT IS MEASURED, AND WHAT IS NOT
  MEASURED: the error of the native 6-parameter pair form (a,k,h,ix,iy,lam) + the regular
            clock, against refined RK4 truth FROM THE SAME INITIAL STATE; and the error of
            the native first-order variational form under real third-body perturbation.
  NOT MEASURED: the planetary ephemeris. The elements in lambert.py are published J2000 MEAN
            elements WITH NO CENTURY RATES, typed by hand, no network, no ephemeris library
            installed. They are EXTERNAL CALIBRATION in the F17 class (like MU/J2/RE, M39).
  ⛔ THESE TWO MUST NEVER BE ADDED TOGETHER. The ephemeris error is not the method's error.
     Conflating them is M22's "the two things I compared were actually one".

⛔ DATES ARE EPOCH-RELATIVE DAYS, NOT CALENDAR DATES. With no century rates a calendar date
   would be a fiction. Saying "a 2033 launch" here would be fabrication.

⛔ EARTH AND MARS ARE EXCLUDED FROM THE THIRD-BODY BUDGET, DELIBERATELY. Lambert's v1 is the
   heliocentric velocity AT Earth's position, so Earth's gravity is excluded BY CONSTRUCTION;
   adding it as a third body applies it twice. Measured double count: 1.06e7 km, from a
   spurious 0.128 km/s = GM_e/(v_inf * r_SOI). Mars at the far endpoint is the same error --
   min distance 0.1 km, because Lambert TARGETS Mars's centre.
"""
import sys, math, json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from lambert import MU_SUN, AU, PLANETS, GM, planet_rv, lambert
import native_transfer as nt
from native_transfer import native_state, rv_to_native, clock_M, solve_clock, spins
nt.set_sun()
import tg_pair_inclined as tgi
from native_pert import integrate6_pert, params6

FAILED = []
def check(label, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"   {detail}" if detail else ""))
    if not ok:
        FAILED.append(label)

PB = ("jupiter", "venus", "saturn")      # NOT earth, NOT mars -- see header

def third(nm, dep):
    gm = GM[nm]
    def f(x, ts):
        rb = np.array(planet_rv(nm, dep + ts / 86400.0)[0]); d = rb - x
        return gm * (d / np.linalg.norm(d) ** 3 - rb / np.linalg.norm(rb) ** 3)
    return f

def allp(dep):
    fs = [third(nm, dep) for nm in PB]
    def f(x, ts):
        s = np.zeros(3)
        for g in fs: s = s + g(x, ts)
        return s
    return f

def rk4(r0, v0, T0, N, mu, pert=None, t0=0.0):
    def acc(x, ts):
        aa = -mu * x / np.linalg.norm(x) ** 3
        return aa + pert(x, ts) if pert is not None else aa
    x = np.array(r0, float); v = np.array(v0, float); hs = T0 / N; t = t0
    for _ in range(N):
        a1 = acc(x, t)
        k2v, k2a = v + .5 * hs * a1, acc(x + .5 * hs * v, t + .5 * hs)
        k3v, k3a = v + .5 * hs * k2a, acc(x + .5 * hs * k2v, t + .5 * hs)
        k4v, k4a = v + hs * k3a, acc(x + hs * k3v, t + hs)
        x = x + (hs / 6) * (v + 2 * k2v + 2 * k3v + k4v)
        v = v + (hs / 6) * (a1 + 2 * k2a + 2 * k3a + k4a); t += hs
    return x, v

def porkchop(dmax=901, step=5):
    best = None
    for dp in range(0, dmax, step):
        re_, ve_ = planet_rv("earth", float(dp))
        for tf in range(120, 401, step):
            rm_, vm_ = planet_rv("mars", float(dp + tf))
            try:
                vv1, vv2, _ = lambert(re_, rm_, tf * 86400.0)
            except Exception:
                continue
            vid = np.linalg.norm(np.array(vv1) - np.array(ve_))
            via = np.linalg.norm(np.array(vv2) - np.array(vm_))
            if not (math.isfinite(vid) and math.isfinite(via)): continue
            if best is None or vid + via < best[0]:
                best = (vid + via, dp, tf, vid, via)
    return best

def main():
    print("=" * 86)
    print("NATIVE EARTH->MARS INTERCEPT -- 090131Z NOV 26")
    print("=" * 86)

    print("\n-- A. THE OPPORTUNITY (porkchop scan, epoch-relative days) ------------------")
    tot, dep, tof, vid, via = porkchop()
    T = tof * 86400.0
    print(f"   depart day {dep}, TOF {tof} d, arrive day {dep + tof}")
    print(f"   v_inf dep {vid:.4f} km/s   arr {via:.4f} km/s   sum {tot:.4f} km/s")
    r1, ve_ = planet_rv("earth", float(dep)); r2, vm_ = planet_rv("mars", float(dep + tof))
    v1, v2, tach = lambert(r1, r2, T)
    check("Lambert hits the requested time of flight", abs(tach - T) / T < 1e-9,
          f"rel {abs(tach - T) / T:.2e}")
    a, k, h, ix, iy, lam0, zres = rv_to_native(r1, v1, MU_SUN)
    e = math.hypot(k, h)
    print(f"   NATIVE PARAMS: a {a/AU:.6f} AU  e {e:.6f}  k {k:+.6f} h {h:+.6f}")
    print(f"                  ix {ix:+.6e} iy {iy:+.6e}  lam0 {math.degrees(lam0):+.4f} deg")
    print(f"   (Hohmann reference a=1.262 AU e=0.208 -- EXTERNAL cross-check, not my own method)")
    check("the transfer is Hohmann-like (a within 3%, e within 5% of the Hohmann value)",
          abs(a / AU - 1.262) / 1.262 < 0.03 and abs(e - 0.208) / 0.208 < 0.05,
          f"a {a/AU:.4f} AU e {e:.4f}")
    check("the e-vector has no out-of-plane part (the Rodrigues frame is exact)", abs(zres) < 1e-9,
          f"{zres:.2e} km")

    print("\n-- B. THE METHOD'S OWN ERROR: one clock solve vs refined RK4 -----------------")
    rn_, vn_ = native_state(a, k, h, ix, iy, lam0, T, MU_SUN)
    rr0, vv0 = tgi.ref_state(a, k, h, ix, iy, lam0)
    check("round trip: the parameterisation reproduces its own initial state",
          np.linalg.norm(rr0 - np.array(r1)) < 1e-6, f"{np.linalg.norm(rr0-np.array(r1)):.2e} km")
    errs = []
    for N in (25000, 50000, 100000, 200000):
        rt, vt = rk4(r1, v1, T, N, MU_SUN)
        errs.append(np.linalg.norm(rn_ - rt) * 1e3)
    floor = min(errs); rmag = np.linalg.norm(r2) * 1e3
    print(f"   RK4 N=25k/50k/100k/200k -> " + " / ".join(f"{d:.4f}" for d in errs) + " m")
    print(f"   FLOOR {floor:.6f} m on a {rmag:.4e} m arc = {floor/rmag:.3e} relative")
    print(f"   double-precision roundoff at this magnitude ~ {rmag*2.2e-16:.6f} m")
    check("the native form's error sits at the double-precision floor (< 1000x eps*r)",
          floor < rmag * 2.2e-16 * 1000, f"{floor:.6f} m")
    # NEGATIVE CONTROL -- the comparison must be able to SEE an error
    nn = math.sqrt(MU_SUN / a ** 3) * (1.0 + 1e-12)
    lm = solve_clock(k, h, clock_M(k, h, lam0) + nn * T, lam0 + nn * T)
    rb, _ = tgi.ref_state(a, k, h, ix, iy, lm)
    rt, _ = rk4(r1, v1, T, 100000, MU_SUN)
    det = np.linalg.norm(rb - rt) * 1e3
    print(f"   NEGATIVE CONTROL: detune n by 1e-12 -> error {det:.3f} m")
    check("a 1e-12 mean-motion detune is visible, so the floor above is not vacuous",
          det > floor * 10, f"{det:.3f} m vs floor {floor:.6f} m")

    print("\n-- C. EXTERNAL WITNESS, no integrator in the loop ----------------------------")
    M0 = clock_M(k, h, lam0); n = math.sqrt(MU_SUN / a ** 3)
    wE = wL = wC = dJ = 0.0; E0 = L0 = None
    Jp0, Jm0 = spins(*native_state(a, k, h, ix, iy, lam0, 0.0, MU_SUN), MU_SUN)
    for j in range(25):
        dt = j * T / 24.0
        rr, vv = native_state(a, k, h, ix, iy, lam0, dt, MU_SUN)
        en = np.dot(vv, vv) / 2 - MU_SUN / np.linalg.norm(rr)
        Ln = np.linalg.norm(np.cross(rr, vv))
        if E0 is None: E0, L0 = en, Ln
        wE = max(wE, abs(en - E0) / abs(E0)); wL = max(wL, abs(Ln - L0) / L0)
        ap, kp, hp, _, _, lmp, _ = rv_to_native(rr, vv, MU_SUN)
        rc = (clock_M(kp, hp, lmp) - (M0 + n * dt)) % (2 * math.pi)   # mod 2pi: atan2 branch
        wC = max(wC, min(rc, 2 * math.pi - rc))
        Jp, Jm = spins(rr, vv, MU_SUN)
        dJ = max(dJ, np.linalg.norm(Jp - Jp0) / np.linalg.norm(Jp0),
                 np.linalg.norm(Jm - Jm0) / np.linalg.norm(Jm0))
    print(f"   energy {wE:.3e}  |L| {wL:.3e}  clock {wC:.3e} rad  spins {dJ:.3e}")
    check("25 native states lie on ONE Kepler orbit, both spins exact constants",
          wE < 1e-14 and wL < 1e-14 and wC < 1e-13 and dJ < 1e-13)
    ang = math.degrees(math.acos(max(-1, min(1, np.dot(Jp0, Jm0) /
                       (np.linalg.norm(Jp0) * np.linalg.norm(Jm0))))))
    tgt = math.degrees(2 * math.asin(e))
    print(f"   M73's dictionary at e={e:.4f}: angle(J+,J-) {ang:.9f} deg, 2 arcsin(e) {tgt:.9f}")
    check("M73's angle == 2 arcsin(e) holds at TRANSFER eccentricity (validated at e=0.001)",
          abs(ang - tgt) < 1e-9, f"diff {abs(ang-tgt):.2e} deg")

    print("\n-- D. THE CRUISE ARC AND THE BUDGET -----------------------------------------")
    SOI = {"earth": 924000.0, "mars": 577000.0}
    tex = tent = None
    for j in range(0, 20001):
        dt = j * T / 20000.0
        rr, _ = native_state(a, k, h, ix, iy, lam0, dt, MU_SUN)
        if tex is None and np.linalg.norm(
                rr - np.array(planet_rv("earth", dep + dt / 86400.0)[0])) > SOI["earth"]:
            tex = dt
        if tent is None and dt > T / 2 and np.linalg.norm(
                rr - np.array(planet_rv("mars", dep + dt / 86400.0)[0])) < SOI["mars"]:
            tent = dt
    print(f"   Earth SOI exit  t = {tex/86400.0:.3f} d")
    print(f"   Mars  SOI entry t = {tent/86400.0:.3f} d   => cruise {(tent-tex)/86400.0:.2f} d")
    check("the cruise arc is well inside the transfer (both SOI crossings found)",
          tex is not None and tent is not None and tent > tex)
    Tc = tent - tex
    rc0, vc0 = native_state(a, k, h, ix, iy, lam0, tex, MU_SUN)
    base, _ = rk4(rc0, vc0, Tc, 40000, MU_SUN, t0=tex)
    print(f"   {'perturber':>9} {'arrival shift km':>18} {'x Mars radius':>14}")
    rows = []
    for nm in PB:
        xp, _ = rk4(rc0, vc0, Tc, 40000, MU_SUN, third(nm, dep), t0=tex)
        d = np.linalg.norm(xp - base); rows.append((nm, d))
        print(f"   {nm:>9} {d:>18.1f} {d/3390.0:>14.2f}")
    xa, _ = rk4(rc0, vc0, Tc, 40000, MU_SUN, allp(dep), t0=tex)
    comb = np.linalg.norm(xa - base)
    print(f"   {'ALL THREE':>9} {comb:>18.1f} {comb/3390.0:>14.2f}")
    check("Jupiter dominates the budget", max(rows, key=lambda z: z[1])[0] == "jupiter")

    print("\n-- E. THE NATIVE VARIATIONAL FORM UNDER PERTURBATION ------------------------")
    lam_s = solve_clock(k, h, M0 + n * tex, lam0 + n * tex)
    lam_e = solve_clock(k, h, M0 + n * tent, lam0 + n * tent)
    rk_, _ = native_state(a, k, h, ix, iy, lam0, tent, MU_SUN)
    sol = integrate6_pert(a, k, h, ix, iy, lam_s, lam_e, tex, allp(dep), N=8000)
    dr1, dv1 = sol[-1][2], sol[-1][3]
    resid = np.linalg.norm(rk_ + dr1 - xa)
    print(f"   deviation {comb:.3f} km   native 1st order {np.linalg.norm(dr1):.3f} km")
    print(f"   RESIDUAL {resid:.6f} km = {resid/comb*100:.4f}% of the deviation")
    x6, res, cond = params6(a, k, h, ix, iy, lam_e, dr1, dv1)
    print(f"   as native params: da {x6[0]:+.4e} dk {x6[1]:+.3e} dh {x6[2]:+.3e} "
          f"dlam {x6[3]:+.3e} dix {x6[4]:+.3e} diy {x6[5]:+.3e}")
    print(f"   basis solve residual {res:.2e}  cond {cond:.3e}")
    check("the native 1st order captures the real perturbation to better than 0.1%",
          resid / comb < 1e-3, f"{resid/comb*100:.4f}%")
    check("the 6-parameter basis is well conditioned on the arc", cond < 1e9 and res < 1e-9)
    # quadrature control: refining the variational integration must NOT move the residual
    sol2 = integrate6_pert(a, k, h, ix, iy, lam_s, lam_e, tex, allp(dep), N=32000)
    r2b = np.linalg.norm(rk_ + sol2[-1][2] - xa)
    print(f"   QUADRATURE CONTROL: N=8000 {resid:.6f} km, N=32000 {r2b:.6f} km")
    check("the residual is NOT quadrature error (4x steps changes it < 1%)",
          abs(r2b - resid) / resid < 0.01, f"{abs(r2b-resid)/resid*100:.4f}%")

    print("\n-- F. THE DECISIVE WITNESS: HALVE THE PERTURBING MASSES ---------------------")
    print("   2nd-order theory: residual/deviation must scale LINEARLY with the force ratio.")
    print(f"   {'GM scale':>9} {'deviation km':>14} {'residual km':>13} {'resid/dev':>13} {'ratio':>8}")
    prev = None; ratios = []
    AP = allp(dep)
    for sc in (1.0, 0.5, 0.25, 0.125):
        sp = (lambda s: (lambda x, ts: s * AP(x, ts)))(sc)
        rt, _ = rk4(rc0, vc0, Tc, 40000, MU_SUN, sp, tex)
        s6 = integrate6_pert(a, k, h, ix, iy, lam_s, lam_e, tex, sp, N=8000)
        dev = np.linalg.norm(rt - rk_); rs = np.linalg.norm(rk_ + s6[-1][2] - rt)
        q = rs / dev
        print(f"   {sc:>9.3f} {dev:>14.3f} {rs:>13.6f} {q:>13.6e} "
              f"{(f'{prev/q:.4f}' if prev else '--'):>8}")
        if prev: ratios.append(prev / q)
        prev = q
    check("resid/dev halves EXACTLY when the perturbing mass halves => it IS the 2nd-order term",
          all(1.95 < r < 2.05 for r in ratios), f"{['%.4f' % r for r in ratios]}")

    print("\n-- G. EPHEMERIS SENSITIVITY: plan to a WRONG Mars, miss the REAL one ---------")
    print(f"   {'element':>8} {'Mars pos err km':>17} {'ACTUAL MISS km':>16} {'miss/err':>9}")
    worst = 0.0
    for nmv, dl in (("M0", 1e-5), ("a", 1e-7), ("e", 1e-7), ("i", 1e-5), ("raan", 1e-5)):
        sv = PLANETS["mars"][nmv]; PLANETS["mars"][nmv] = sv + dl
        rw = np.array(planet_rv("mars", float(dep + tof))[0])
        PLANETS["mars"][nmv] = sv
        rtrue = np.array(planet_rv("mars", float(dep + tof))[0])
        eph = np.linalg.norm(rw - rtrue)
        vb, _, _ = lambert(r1, rw, T)
        pb = rv_to_native(r1, vb, MU_SUN)
        rbb, _ = native_state(pb[0], pb[1], pb[2], pb[3], pb[4], pb[5], T, MU_SUN)
        miss = np.linalg.norm(rbb - rtrue)
        worst = max(worst, abs(miss / eph - 1.0))
        print(f"   {nmv:>8} {eph:>17.6f} {miss:>16.6f} {miss/eph:>9.4f}")
    check("1 km of Mars ephemeris error = 1 km of miss; the method contributes nothing",
          worst < 0.02, f"worst deviation from 1.0: {worst:.4f}")

    print("\n" + "=" * 86)
    print("ERROR ATTRIBUTION AT MARS ARRIVAL -- NEVER SUMMED, THEY ARE DIFFERENT THINGS")
    print("=" * 86)
    print(f"   native Kepler propagation, one clock solve  {floor:>12.4f} m   MEASURED")
    print(f"   native 1st-order perturbation residual      {resid*1e3:>12.1f} m   MEASURED")
    print(f"   omitted physics if perturbations ignored    {comb*1e3:>12.3e} m   MEASURED")
    print(f"   planetary ephemeris (mean elements)         {'NOT MEASURED':>12}   DOMINATES")
    print(f"   Mars radius 3.390e6 m => the native method's share is "
          f"{resid/3390.0*100:.3f}% of one radius.")
    print("\n" + ("=== FAIL" if FAILED else "=== PASS") + f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0

if __name__ == "__main__":
    sys.exit(main())
