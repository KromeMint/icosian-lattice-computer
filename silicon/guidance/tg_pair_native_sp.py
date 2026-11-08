#!/usr/bin/env python3
"""tg_pair_native_sp.py -- ITEM 1, BY THE NATIVE ROUTE.

M42 proved the classical-element route goes through a COORDINATE POLE: |dw| * e was flat at
5.867e-04 across e = 0.001 -> 0.1, so dw ~ 1/e, and the omega term read 4,094 km against a
MEASURED total residual of 1.086 km. A pole in omega cannot move a spacecraft.

⇒ THE FIX IS NOT A BIGGER e. The pair form is ALREADY REGULAR:
    z0(E) = a[ A e^(iE) + B e^(-iE) - e ],  A=(1+s)/2, B=(1-s)/2, s=sqrt(1-e^2)
         = a(cos E - e) + i a s sin E        <- THE PERIFOCAL POSITION, E AS CLOCK
  Every one of A, B, s and the offset is smooth in e. There is NO pole in the pair form.
  The pole lived ONLY in the classical (a,e,i,RAAN,w,M) elements I routed through -- which is
  the representation the work order forbids as a working form in the first place.

SO: DERIVE THE PERTURBATION DIRECTLY ON THE POSITION, AND NEVER FORM AN ELEMENT.
The exact first-order variational equation about the pair-form reference, in the clock E:

    d(dz)/dt = ...  ->  with d/dt = (n/rho) d/dE,  rho(E) = 1 - e cos E:
    dz'' = (rho'/rho) dz' + (rho^2/n^2) [ dg(dz) + f_J2(z0) ]
    dg(dz) = -MU dz/|z0|^3 + 3 MU z0 Re(conj(z0) dz)/|z0|^5
    rho' = e sin E

NO 1/e. NO transcendental solve -- E IS THE CLOCK (M28). NO index: dz is carried on the datum.

⛔ THE CONTROLS, AND C3 IS THE ONE THAT MATTERS:
  C1 ZERO    : J2 = 0 -> dz identically 0. (Necessary, and NOT sufficient: a pole is zero when
               its numerator is zero -- which is exactly why the zero control did not catch M42.)
  C2 LINEARITY: the ODE is linear with J2-proportional forcing, so dz(2*J2) == 2*dz(J2) exactly.
  C3 TRUTH   : at i = 0 the J2 problem is EXACTLY PLANAR (sin i = 0 kills the normal force), so
               a true 2-D full-J2 propagation is an apples-to-apples reference with NO scope
               mismatch. The variational dz must match truth with error ~ J2^2: HALVE J2 AND THE
               RELATIVE ERROR MUST HALVE. That is a test against PHYSICS, not against a second
               method of my own -- two of my methods agreeing is ONE witness (041830Z).
  C4 REGULARITY: sweep e down to 1e-4. THE DIRECT DISCRIMINATOR AGAINST M42. If peak|dz| * e is
               flat, this route has the pole too and I say so. If peak|dz| is bounded and smooth,
               the pair form is regular where the elements were not.
  C5 REFERENCE CONVERGENCE: step-halving on the truth propagation, at the span it is USED at
               (M22: a reference converged at 1 orbit and used at 100 carries its own error).
"""
import math, cmath, sys

FAILED = []
def check(label, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"   {detail}" if detail else ""))
    if not ok:
        FAILED.append(label)
    return ok

MU = 398600.4418      # km^3/s^2  -- EXTERNAL CALIBRATION, per M39/F17. Not drift.
RE = 6378.137         # km
J2 = 1.08262668e-3

# ----------------------------------------------------------------------------------------
# THE PAIR FORM. This is the reference orbit and it is the native state.
# ----------------------------------------------------------------------------------------
def pair_amplitudes(e):
    s = math.sqrt(1.0 - e * e)
    return 0.5 * (1.0 + s), 0.5 * (1.0 - s), s

def z0_of_E(a, e, E):
    """z0 = a[A e^(iE) + B e^(-iE) - e].  Written in the PAIR FORM, not as cos/sin."""
    A, B, s = pair_amplitudes(e)
    return a * (A * cmath.exp(1j * E) + B * cmath.exp(-1j * E) - e)

def dz0_dE(a, e, E):
    A, B, s = pair_amplitudes(e)
    return a * (1j * A * cmath.exp(1j * E) - 1j * B * cmath.exp(-1j * E))

def t_of_E(a, e, E):
    n = math.sqrt(MU / a ** 3)
    return (E - e * math.sin(E)) / n

# ----------------------------------------------------------------------------------------
# THE FORCING. i = 0 -> R = k/r^3, purely radial. The general i is kept for later but the
# TRUTH control runs at i = 0 where the problem is exactly planar.
# ----------------------------------------------------------------------------------------
def f_j2_planar(z, j2, inc=0.0, w=0.0):
    """in-plane J2 acceleration as a complex number in the perifocal frame."""
    if j2 == 0.0:
        return 0j
    r = abs(z)
    k = MU * j2 * RE * RE / 2.0
    si2 = math.sin(inc) ** 2
    if si2 == 0.0:
        f_r = -3.0 * k / r ** 4
        f_u = 0.0
    else:
        # u = w + nu, and nu is the polar angle of z in the perifocal frame
        u = w + math.atan2(z.imag, z.real)
        f_r = -3.0 * k / r ** 4 * (1.0 - 3.0 * si2 * math.sin(u) ** 2)
        f_u = -3.0 * k * si2 * math.sin(2.0 * u) / r ** 4
    rad = z / r
    return (f_r + 1j * f_u) * rad

def dgrav(z0, dz):
    """the exact variation of -MU z/|z|^3. Real-linear in dz, hence the Re(conj(z0) dz)."""
    r = abs(z0)
    return -MU * dz / r ** 3 + 3.0 * MU * z0 * ((z0.conjugate() * dz).real) / r ** 5

# ----------------------------------------------------------------------------------------
# THE VARIATIONAL SOLUTION, INTEGRATED IN THE CLOCK E
# ----------------------------------------------------------------------------------------
def variational(a, e, j2, inc=0.0, w=0.0, nrev=1.0, N=20000):
    """dz(E) and d(dz)/dt(E) by RK4 on the exact first-order variational equation."""
    n = math.sqrt(MU / a ** 3)

    def rhs(E, y):
        dz, dv = y                       # dv = d(dz)/dE
        rho = 1.0 - e * math.cos(E)
        rhop = e * math.sin(E)
        z0 = z0_of_E(a, e, E)
        acc = dgrav(z0, dz) + f_j2_planar(z0, j2, inc, w)
        return (dv, (rhop / rho) * dv + (rho * rho / (n * n)) * acc)

    Emax = 2.0 * math.pi * nrev
    h = Emax / N
    y = (0j, 0j)
    out = [(0.0, 0j, 0j)]
    for j in range(N):
        E = j * h
        k1 = rhs(E, y)
        y2 = (y[0] + 0.5 * h * k1[0], y[1] + 0.5 * h * k1[1])
        k2 = rhs(E + 0.5 * h, y2)
        y3 = (y[0] + 0.5 * h * k2[0], y[1] + 0.5 * h * k2[1])
        k3 = rhs(E + 0.5 * h, y3)
        y4 = (y[0] + h * k3[0], y[1] + h * k3[1])
        k4 = rhs(E + h, y4)
        y = (y[0] + (h / 6.0) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
             y[1] + (h / 6.0) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))
        E = (j + 1) * h
        rho = 1.0 - e * math.cos(E)
        out.append((E, y[0], (n / rho) * y[1]))
    return out

# ----------------------------------------------------------------------------------------
# TRUTH: a genuine 2-D propagation, full J2 and Kepler, from the SAME initial state.
# ----------------------------------------------------------------------------------------
def propagate2d(a, e, j2, tmax, N):
    """RK4 in TIME on the real dynamics. Returns a list of (t, z, zdot)."""
    rp = a * (1.0 - e)
    vp = math.sqrt(MU * (1.0 + e) / (a * (1.0 - e)))
    z = complex(rp, 0.0)
    v = complex(0.0, vp)
    h = tmax / N
    out = [(0.0, z, v)]

    def acc(zz):
        return -MU * zz / abs(zz) ** 3 + f_j2_planar(zz, j2, 0.0, 0.0)

    for j in range(N):
        a1v, a1a = v, acc(z)
        z2, v2 = z + 0.5 * h * a1v, v + 0.5 * h * a1a
        a2v, a2a = v2, acc(z2)
        z3, v3 = z + 0.5 * h * a2v, v + 0.5 * h * a2a
        a3v, a3a = v3, acc(z3)
        z4, v4 = z + h * a3v, v + h * a3a
        a4v, a4a = v4, acc(z4)
        z = z + (h / 6.0) * (a1v + 2 * a2v + 2 * a3v + a4v)
        v = v + (h / 6.0) * (a1a + 2 * a2a + 2 * a3a + a4a)
        out.append(((j + 1) * h, z, v))
    return out

def sample_at(traj, ts):
    """linear-in-index lookup on a uniform-step trajectory, cubic in time."""
    T = traj[-1][0]
    N = len(traj) - 1
    res = []
    for t in ts:
        x = t / T * N
        j = min(max(int(x) - 1, 0), N - 3)
        # 4-point Lagrange in t
        pts = traj[j:j + 4]
        acc = 0j
        for m in range(4):
            wgt = 1.0
            for q in range(4):
                if q != m:
                    wgt *= (t - pts[q][0]) / (pts[m][0] - pts[q][0])
            acc += wgt * pts[m][1]
        res.append(acc)
    return res


def main():
    print("=" * 88)
    print("ITEM 1 BY THE NATIVE ROUTE -- VARIATIONAL EQUATION ON THE PAIR FORM, CLOCK E")
    print("=" * 88)

    a, e = 7000.0, 0.001
    n = math.sqrt(MU / a ** 3)
    print(f"\na = {a} km   e = {e}   n = {n:.9e} rad/s   period = {2*math.pi/n:.3f} s")
    A, B, s = pair_amplitudes(e)
    print(f"PAIR AMPLITUDES: A = {A:.15f}  B = {B:.15f}  A+B = {A+B:.15f}  A-B = {A-B:.15f}  s = {s:.15f}")

    # ---- the pair form IS the perifocal position; prove it before using it -------------
    print("\n-- PAIR FORM == PERIFOCAL POSITION (the form is not re-derived, only confirmed) --")
    worst = 0.0
    for j in range(721):
        E = 2 * math.pi * j / 720
        zp = z0_of_E(a, e, E)
        zc = complex(a * (math.cos(E) - e), a * s * math.sin(E))
        worst = max(worst, abs(zp - zc))
    check("z0 from PAIR AMPLITUDES == a(cos E - e) + i a s sin E", worst < 1e-9,
          f"max |diff| = {worst:.3e} km")
    worst = 0.0
    for j in range(721):
        E = 2 * math.pi * j / 720
        worst = max(worst, abs(abs(z0_of_E(a, e, E)) - a * (1 - e * math.cos(E))))
    check("|z0| == a(1 - e cos E)  -- THE RADIUS FALLS OUT", worst < 1e-9,
          f"max |diff| = {worst:.3e} km")

    # ---- C1: ZERO CONTROL -------------------------------------------------------------
    print("\n-- C1  ZERO CONTROL: J2 = 0 must give dz identically 0 --")
    sol0 = variational(a, e, 0.0, N=4000)
    mx0 = max(abs(r[1]) for r in sol0)
    check("J2 = 0 -> max |dz| == 0 exactly", mx0 == 0.0, f"max |dz| = {mx0:.6e} km")
    print("     ⛔ NECESSARY, NOT SUFFICIENT: a pole is zero when its numerator is zero.")
    print("        This same control PASSED all through M40-M42 while the route was singular.")

    # ---- C2: LINEARITY ----------------------------------------------------------------
    print("\n-- C2  LINEARITY: forcing is proportional to J2, so dz(2 J2) == 2 dz(J2) --")
    s1 = variational(a, e, J2, N=4000)
    s2 = variational(a, e, 2 * J2, N=4000)
    num = max(abs(s2[j][1] - 2.0 * s1[j][1]) for j in range(len(s1)))
    den = max(abs(r[1]) for r in s1)
    check("dz(2 J2) == 2 dz(J2)", num / den < 1e-10,
          f"max |dz(2J2) - 2 dz(J2)| = {num:.3e} km  (rel {num/den:.3e})")
    print(f"     peak |dz| at J2 = {J2:.8e} : {den*1000.0:.6f} m")

    # ---- C5: reference convergence, at the span it is used at -------------------------
    print("\n-- C5  TRUTH-PROPAGATION CONVERGENCE (step-halving, at the span used) --")
    T1 = 2.0 * math.pi / n
    prev = None
    for N in (20000, 40000, 80000):
        tr = propagate2d(a, e, J2, T1, N)
        zf = tr[-1][1]
        if prev is not None:
            print(f"     N = {N:6d}   |z_end change vs N/2| = {abs(zf-prev)*1000.0:.9f} m")
        prev = zf
    check("truth propagation converged at 1 revolution", abs(zf - prev) * 1000.0 < 1e-3,
          "step-halving change < 1 um")

    # ---- C3: THE TRUTH TEST -- error must scale as J2^2 -------------------------------
    print("\n-- C3  TRUTH at i = 0 (EXACTLY PLANAR). Variational vs real propagation. --")
    print("      THE DISCRIMINATOR: first-order theory has error O(J2^2), so HALVING J2 MUST")
    print("      HALVE THE RELATIVE ERROR. A fixed relative error would mean a WRONG DERIVATION.")
    print()
    print(f"     {'J2 factor':>10}  {'peak |dz| var (m)':>19}  {'peak |dz| truth (m)':>21}"
          f"  {'rel err':>11}")
    NT = 40000
    rows = []
    for fac in (1.0, 0.5, 0.25, 0.125):
        j2 = J2 * fac
        sol = variational(a, e, j2, N=4000)
        Es = [r[0] for r in sol]
        ts = [t_of_E(a, e, E) for E in Es]
        tmax = ts[-1]
        tp = propagate2d(a, e, j2, tmax, NT)
        tk = propagate2d(a, e, 0.0, tmax, NT)
        zp = sample_at(tp, ts)
        zk = sample_at(tk, ts)
        dz_truth = [zp[j] - zk[j] for j in range(len(ts))]
        dz_var = [r[1] for r in sol]
        pv = max(abs(v) for v in dz_var)
        pt = max(abs(v) for v in dz_truth)
        err = max(abs(dz_var[j] - dz_truth[j]) for j in range(len(ts)))
        rel = err / pt if pt > 0 else float('nan')
        rows.append((fac, pv, pt, rel))
        print(f"     {fac:>10.3f}  {pv*1000.0:>19.6f}  {pt*1000.0:>21.6f}  {rel:>11.3e}")

    ratios = [rows[j + 1][3] / rows[j][3] for j in range(len(rows) - 1)]
    print(f"\n     relative-error ratios on halving J2: "
          + ", ".join(f"{r:.4f}" for r in ratios))
    print("     EXPECTED 0.5 for a correct first-order derivation (error O(J2^2) / O(J2)).")
    ok = all(0.40 < r < 0.62 for r in ratios)
    check("relative error HALVES when J2 halves -> derivation is correct to first order", ok,
          f"ratios {['%.4f' % r for r in ratios]}")

    # ---- C4: REGULARITY -- the direct discriminator against M42 ------------------------
    print("\n-- C4  REGULARITY IN e. THE DIRECT DISCRIMINATOR AGAINST THE M42 POLE. --")
    print("      M42 (classical route): |dw| * e was FLAT at 5.867e-04 -> dw ~ 1/e,")
    print("      and the omega term read 4,107 km at e = 0.001 against a 1.086 km residual.")
    print()
    print(f"     {'e':>8}  {'peak |dz| (m)':>16}  {'peak|dz| * e':>15}  {'verdict':>10}")
    prev = None
    reg = []
    for ee in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1):
        sol = variational(a, ee, J2, N=4000)
        pk = max(abs(r[1]) for r in sol)
        reg.append((ee, pk))
        print(f"     {ee:>8.4f}  {pk*1000.0:>16.6f}  {pk*ee*1000.0:>15.6f}")
    pks = [p for _, p in reg]
    spread = max(pks) / min(pks)
    prods = [p * ee for ee, p in reg]
    pspread = max(prods) / min(prods)
    print(f"\n     peak |dz| spans a factor of {spread:.4f} over e = 1e-4 -> 3e-1")
    print(f"     peak |dz| * e spans a factor of {pspread:.1f}  (a 1/e pole would make THIS flat)")
    check("peak |dz| BOUNDED as e -> 0 (no pole)", spread < 10.0,
          f"spread {spread:.4f}x over 3.5 decades of e")
    check("peak |dz| * e is NOT flat -> the 1/e pole is GONE", pspread > 100.0,
          f"product spans {pspread:.1f}x")

    # ---- what the native route says the short period actually is ----------------------
    print("\n-- THE ANSWER: short-period size by the native route, vs the measured residual --")
    sol = variational(a, e, J2, N=8000)
    pk = max(abs(r[1]) for r in sol)
    print(f"     peak |dz| over one revolution : {pk*1000.0:.3f} m")
    print(f"     M33 measured LEO residual     : 1086.000 m")
    print(f"     M42 classical omega term      : 4107034.000 m   <- THE POLE, 3,770x too big")
    print(f"     native / measured             : {pk*1000.0/1086.0:.4f}")

    print("\n" + "=" * 88)
    if FAILED:
        print(f"=== FAIL  ({len(FAILED)} of the gates below did not pass)")
        for f in FAILED:
            print(f"      - {f}")
    else:
        print("=== PASS  (all gates, each with its control)")
    print("=" * 88)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
