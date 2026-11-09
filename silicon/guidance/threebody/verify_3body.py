#!/usr/bin/env python3
"""verify_3body.py -- every derivation step in DERIVATIONS_3BODY.md, CHECKED NUMERICALLY.

RUN: python3 verify_3body.py        (rc=0 iff every gate passes)

⛔ A DERIVATION DOCUMENT THAT IS ONLY PROSE IS AN ASSERTION. Each section below re-derives a
   step two independent ways and compares. Where a step is a cited THEOREM (Bruns, Poincare,
   Routh) it is labelled as cited and NOT claimed as derived here.
"""
import sys, math
import numpy as np

G = 1.0            # dimensionless throughout this file unless stated
FAILED = []
def check(l, ok, d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}" + (f"   {d}" if d else ""))
    if not ok: FAILED.append(l)

# ----------------------------------------------------------------------------------------
# the general three-body equations of motion, straight from the definition
# ----------------------------------------------------------------------------------------
def accel(m, R):
    """R is (3,3): row i = position of body i. Returns (3,3) of accelerations."""
    A = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            if i == j: continue
            d = R[j] - R[i]
            A[i] += G * m[j] * d / np.linalg.norm(d) ** 3
    return A

def energy(m, R, Vl):
    T = 0.5 * sum(m[i] * float(Vl[i] @ Vl[i]) for i in range(3))
    U = -sum(G * m[i] * m[j] / np.linalg.norm(R[j] - R[i])
             for i in range(3) for j in range(i + 1, 3))
    return T + U

def angmom(m, R, Vl):
    return sum(m[i] * np.cross(R[i], Vl[i]) for i in range(3))

def rk4(m, R, Vl, T, N):
    h = T / N
    for _ in range(N):
        a1 = accel(m, R)
        R2 = R + .5*h*Vl;      V2 = Vl + .5*h*a1; a2 = accel(m, R2)
        R3 = R + .5*h*V2;      V3 = Vl + .5*h*a2; a3 = accel(m, R3)
        R4 = R + h*V3;         V4 = Vl + h*a3;    a4 = accel(m, R4)
        R = R + (h/6)*(Vl + 2*V2 + 2*V3 + V4)
        Vl = Vl + (h/6)*(a1 + 2*a2 + 2*a3 + a4)
    return R, Vl

def main():
    print("=" * 88)
    print("§1  THE GENERAL THREE-BODY PROBLEM AND ITS TEN INTEGRALS")
    print("=" * 88)
    m = np.array([1.0, 0.3, 0.1])
    R = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.6, 0.25]])
    Vl = np.array([[0.0, -0.25, 0.0], [0.0, 0.95, 0.03], [-0.75, 0.0, 0.0]])

    print("\n-- 1a  Newton's third law must make the INTERNAL forces sum to zero --")
    A = accel(m, R)
    tot = sum(m[i] * A[i] for i in range(3))
    print(f"   | sum m_i r''_i |  =  {np.linalg.norm(tot):.3e}")
    check("sum of m_i r''_i vanishes => the barycentre has zero acceleration (6 integrals)",
          np.linalg.norm(tot) < 1e-14, f"{np.linalg.norm(tot):.2e}")

    print("\n-- 1b  the torque of the internal forces must vanish --")
    tq = sum(np.cross(R[i], m[i] * A[i]) for i in range(3))
    print(f"   | sum r_i x m_i r''_i |  =  {np.linalg.norm(tq):.3e}")
    check("the internal torque vanishes => L is conserved (3 integrals)",
          np.linalg.norm(tq) < 1e-14, f"{np.linalg.norm(tq):.2e}")

    print("\n-- 1c  dE/dt = 0 by direct differentiation along the flow --")
    dT = sum(m[i] * float(Vl[i] @ A[i]) for i in range(3))
    dU = 0.0
    for i in range(3):
        for j in range(i + 1, 3):
            d = R[j] - R[i]; dn = np.linalg.norm(d)
            dU += G*m[i]*m[j] * float(d @ (Vl[j] - Vl[i])) / dn**3
    print(f"   d(kinetic)/dt = {dT:+.9f}   d(potential)/dt = {dU:+.9f}   sum = {dT+dU:.3e}")
    check("dT/dt + dU/dt = 0 => E is conserved (1 integral), total 10",
          abs(dT + dU) < 1e-12, f"{dT+dU:.2e}")

    print("\n-- 1d  and they hold along a real integration (not just instantaneously) --")
    print("   ⛔ FIRST, THE HONEST CAVEAT, MEASURED: this configuration has a CLOSE ENCOUNTER,")
    print("      and fixed-step RK4 loses the integrals there. That is a property of the")
    print("      THREE-BODY PROBLEM, not of the derivation. Measure it, do not hide it.")
    def minsep(m, R, Vl, T, N):
        h = T/N; best = 1e18
        for _ in range(N):
            best = min(best, min(np.linalg.norm(R[j]-R[i])
                                 for i in range(3) for j in range(i+1, 3)))
            a1 = accel(m, R)
            R2 = R+.5*h*Vl; V2 = Vl+.5*h*a1; a2 = accel(m, R2)
            R3 = R+.5*h*V2; V3 = Vl+.5*h*a2; a3 = accel(m, R3)
            R4 = R+h*V3;    V4 = Vl+h*a3;    a4 = accel(m, R4)
            R = R+(h/6)*(Vl+2*V2+2*V3+V4); Vl = Vl+(h/6)*(a1+2*a2+2*a3+a4)
        return best, R, Vl
    P0 = sum(m[i]*Vl[i] for i in range(3)); E0 = energy(m, R, Vl); L0 = angmom(m, R, Vl)
    sep, Rf, Vf = minsep(m, R.copy(), Vl.copy(), 20.0, 400000)
    Pf = sum(m[i]*Vf[i] for i in range(3)); Ef = energy(m, Rf, Vf); Lf = angmom(m, Rf, Vf)
    print(f"   CHAOTIC CASE: min separation {sep:.3e} (initial pair separation 1.0)")
    print(f"     momentum {np.linalg.norm(Pf-P0):.3e}  energy {abs(Ef-E0)/abs(E0):.3e}"
          f"  |L| {np.linalg.norm(Lf-L0)/np.linalg.norm(L0):.3e}")
    check("momentum survives even the encounter (it is linear in the forces, so roundoff only)",
          np.linalg.norm(Pf-P0) < 1e-12, f"{np.linalg.norm(Pf-P0):.2e}")
    check("energy and |L| are LOST at a close encounter => fixed-step RK4 is not a valid "
          "instrument there, and this is reported, not hidden",
          abs(Ef-E0)/abs(E0) > 1e-3)
    print("\n   NOW A HIERARCHICAL configuration (m3 far out), where the integrals must hold:")
    mh = np.array([1.0, 0.001, 0.0005])
    Rh = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [8.0, 0.0, 0.6]])
    Vh = np.array([[0.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.3536, 0.0]])
    Vh[0] = -(mh[1]*Vh[1] + mh[2]*Vh[2])/mh[0]          # zero total momentum
    P0 = sum(mh[i]*Vh[i] for i in range(3)); E0 = energy(mh, Rh, Vh)
    L0 = angmom(mh, Rh, Vh)
    sep, Rf, Vf = minsep(mh, Rh.copy(), Vh.copy(), 60.0, 600000)
    Pf = sum(mh[i]*Vf[i] for i in range(3)); Ef = energy(mh, Rf, Vf); Lf = angmom(mh, Rf, Vf)
    print(f"     min separation {sep:.4f}  (no encounter)")
    print(f"     momentum {np.linalg.norm(Pf-P0):.3e}  energy {abs(Ef-E0)/abs(E0):.3e}"
          f"  |L| {np.linalg.norm(Lf-L0)/np.linalg.norm(L0):.3e}")
    check("all ten integrals hold to 1e-11 on a hierarchical configuration over 60 units",
          np.linalg.norm(Pf-P0) < 1e-12 and abs(Ef-E0)/abs(E0) < 1e-11
          and np.linalg.norm(Lf-L0)/np.linalg.norm(L0) < 1e-11,
          f"E {abs(Ef-E0)/abs(E0):.2e}, L {np.linalg.norm(Lf-L0)/np.linalg.norm(L0):.2e}")
    print("   ⇒ THE SAME CODE, SAME STEP COUNT: the integrals hold when the bodies stay apart")
    print("     and fail when they do not. THAT IS THE DOMAIN STATEMENT, measured.")
    print("   ⛔ CITED, NOT DERIVED HERE: Bruns (1887) no further ALGEBRAIC integrals;")
    print("      Poincare (1890) no further uniform ANALYTIC ones. The problem is")
    print("      NON-INTEGRABLE, which is why M73's SO(4) dictionary has no analogue.")

    print("\n" + "=" * 88)
    print("§2  JACOBI COORDINATES -- the perturbed-Kepler form the native method uses")
    print("=" * 88)
    M12 = m[0] + m[1]; beta = m[0] / M12
    r  = R[1] - R[0]
    rho = R[2] - (m[0]*R[0] + m[1]*R[1]) / M12
    print(f"   beta = m1/(m1+m2) = {beta:.9f}")

    print("\n-- 2a  the stated identities for r3-r1 and r3-r2 --")
    e1 = np.linalg.norm((R[2]-R[0]) - (rho + (1-beta)*r))
    e2 = np.linalg.norm((R[2]-R[1]) - (rho - beta*r))
    print(f"   |(r3-r1) - (rho + (1-beta) r)| = {e1:.3e}")
    print(f"   |(r3-r2) - (rho -    beta  r)| = {e2:.3e}")
    check("the Jacobi substitutions are exact identities", e1 < 1e-14 and e2 < 1e-14)

    print("\n-- 2b  the DERIVED r'' must equal r2'' - r1'' from the raw equations --")
    d1 = rho + (1-beta)*r; d2 = rho - beta*r
    rdd_derived = (-G*M12*r/np.linalg.norm(r)**3
                   + G*m[2]*(d2/np.linalg.norm(d2)**3 - d1/np.linalg.norm(d1)**3))
    rdd_direct = A[1] - A[0]
    er = np.linalg.norm(rdd_derived - rdd_direct)/np.linalg.norm(rdd_direct)
    print(f"   derived {rdd_derived}")
    print(f"   direct  {rdd_direct}")
    print(f"   relative difference {er:.3e}")
    check("the derived inner-pair equation reproduces r2''-r1'' exactly", er < 1e-14,
          f"{er:.2e}")

    print("\n-- 2c  and the DERIVED rho'' must equal r3'' - R12'' --")
    rhodd_derived = -(G*(M12+m[2])/M12)*(m[0]*d1/np.linalg.norm(d1)**3
                                         + m[1]*d2/np.linalg.norm(d2)**3)
    rhodd_direct = A[2] - (m[0]*A[0] + m[1]*A[1])/M12
    ep = np.linalg.norm(rhodd_derived - rhodd_direct)/np.linalg.norm(rhodd_direct)
    print(f"   relative difference {ep:.3e}")
    check("the derived outer equation reproduces r3'' - R12'' exactly", ep < 1e-14,
          f"{ep:.2e}")

    print("\n-- 2d  THE POINT OF ALL THIS: the leading term is a PURE KEPLER ARC --")
    kep = -G*M12*r/np.linalg.norm(r)**3
    pert = rdd_direct - kep
    eta = np.linalg.norm(pert)/np.linalg.norm(kep)
    print(f"   |Kepler term| {np.linalg.norm(kep):.6f}   |perturbation| {np.linalg.norm(pert):.6f}")
    print(f"   eta = |a_pert|/|a_Kepler| = {eta:.6e}   <- THE expansion parameter (M74)")
    check("the split is exact: Kepler + perturbation == the full equation",
          np.linalg.norm(kep + pert - rdd_direct) < 1e-14)

    print("\n" + "=" * 88)
    print("§3  THE ROTATING FRAME AND THE JACOBI INTEGRAL")
    print("=" * 88)
    mu = 0.1                       # dimensionless: G(m1+m2)=1, a=1, n=1
    x1, x2 = -mu, 1.0 - mu
    def Om(p):
        r1 = math.sqrt((p[0]-x1)**2 + p[1]**2 + p[2]**2)
        r2 = math.sqrt((p[0]-x2)**2 + p[1]**2 + p[2]**2)
        return 0.5*(p[0]**2 + p[1]**2) + (1-mu)/r1 + mu/r2
    def gradOm(p):
        r1v = np.array([p[0]-x1, p[1], p[2]]); r2v = np.array([p[0]-x2, p[1], p[2]])
        r1 = np.linalg.norm(r1v); r2 = np.linalg.norm(r2v)
        g = -(1-mu)*r1v/r1**3 - mu*r2v/r2**3
        return g + np.array([p[0], p[1], 0.0])
    def num_grad(p, hh=1e-7):
        out = np.zeros(3)
        for c in range(3):
            a_ = p.copy(); b_ = p.copy(); a_[c] += hh; b_[c] -= hh
            out[c] = (Om(a_) - Om(b_))/(2*hh)
        return out
    p = np.array([0.55, 0.42, 0.11])
    print("\n-- 3a  the stated gradient of Omega must match a numerical derivative --")
    gd = np.linalg.norm(gradOm(p) - num_grad(p))/np.linalg.norm(gradOm(p))
    print(f"   analytic vs numerical grad Omega: relative {gd:.3e}")
    check("the effective potential's gradient is as stated", gd < 1e-7, f"{gd:.2e}")

    print("\n-- 3b  the ROTATING-frame equations must reproduce an INERTIAL integration --")
    def crt(p, v, T, N):
        h = T/N
        def acc(p, v):
            g = gradOm(p)
            return g + np.array([2*v[1], -2*v[0], 0.0])
        for _ in range(N):
            a1 = acc(p, v)
            p2 = p+.5*h*v;  v2 = v+.5*h*a1; a2 = acc(p2, v2)
            p3 = p+.5*h*v2; v3 = v+.5*h*a2; a3 = acc(p3, v3)
            p4 = p+h*v3;    v4 = v+h*a3;    a4 = acc(p4, v4)
            p = p+(h/6)*(v+2*v2+2*v3+v4); v = v+(h/6)*(a1+2*a2+2*a3+a4)
        return p, v
    def inert(X, V, T, N):
        h = T/N; t = 0.0
        def acc(X, t):
            P1 = np.array([x1*math.cos(t), x1*math.sin(t), 0.0])
            P2 = np.array([x2*math.cos(t), x2*math.sin(t), 0.0])
            d1 = P1-X; d2 = P2-X
            return (1-mu)*d1/np.linalg.norm(d1)**3 + mu*d2/np.linalg.norm(d2)**3
        for _ in range(N):
            a1 = acc(X, t)
            X2 = X+.5*h*V;  V2 = V+.5*h*a1; a2 = acc(X2, t+.5*h)
            X3 = X+.5*h*V2; V3 = V+.5*h*a2; a3 = acc(X3, t+.5*h)
            X4 = X+h*V3;    V4 = V+h*a3;    a4 = acc(X4, t+h)
            X = X+(h/6)*(V+2*V2+2*V3+V4); V = V+(h/6)*(a1+2*a2+2*a3+a4); t += h
        return X, V
    p0 = np.array([0.6, 0.35, 0.08]); v0 = np.array([-0.25, 0.30, 0.02])
    # rotating -> inertial at t=0 is the identity; velocity gains omega x r
    X0 = p0.copy(); V0 = v0 + np.cross(np.array([0, 0, 1.0]), p0)
    T = 3.0; N = 600000
    pf, vf = crt(p0.copy(), v0.copy(), T, N)
    Xf, Vf = inert(X0.copy(), V0.copy(), T, N)
    c, s = math.cos(T), math.sin(T)
    Rt = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    diff = np.linalg.norm(Rt @ pf - Xf)/np.linalg.norm(Xf)
    print(f"   | R(T) x_rotating(T) - X_inertial(T) | / |X| = {diff:.3e}")
    check("the rotating-frame equations (Coriolis + centrifugal) ARE the inertial problem",
          diff < 1e-9, f"{diff:.2e}")

    print("\n-- 3c  the Jacobi integral, derived by dotting the equations with the velocity --")
    print("   Coriolis contributes  x'(-2y') + y'(+2x') = 0  EXACTLY => it does no work.")
    cor = np.array([2*v0[1], -2*v0[0], 0.0])
    print(f"   v . (Coriolis term) = {float(v0 @ cor):.3e}")
    check("the Coriolis term is orthogonal to the velocity (the key step)",
          abs(float(v0 @ cor)) < 1e-15)
    CJ0 = 2*Om(p0) - float(v0 @ v0)
    print(f"   C_J(0) = {CJ0:.12f}")
    for T2, N2 in ((10.0, 400000), (40.0, 1600000)):
        pf2, vf2 = crt(p0.copy(), v0.copy(), T2, N2)
        CJ = 2*Om(pf2) - float(vf2 @ vf2)
        print(f"   T = {T2:>5.1f}:  C_J = {CJ:.12f}   relative drift {abs(CJ-CJ0)/abs(CJ0):.3e}")
        dd = abs(CJ-CJ0)/abs(CJ0)
    check("C_J = 2*Omega - v^2 is conserved => it is the ONE surviving integral", dd < 1e-11,
          f"{dd:.2e}")
    print("\n-- 3d  NEGATIVE CONTROL: energy in the rotating frame is NOT conserved --")
    Erot0 = 0.5*float(v0 @ v0) - ((1-mu)/np.linalg.norm(p0-np.array([x1,0,0]))
                                  + mu/np.linalg.norm(p0-np.array([x2,0,0])))
    pf2, vf2 = crt(p0.copy(), v0.copy(), 40.0, 1600000)
    Erot = 0.5*float(vf2 @ vf2) - ((1-mu)/np.linalg.norm(pf2-np.array([x1,0,0]))
                                   + mu/np.linalg.norm(pf2-np.array([x2,0,0])))
    print(f"   rotating-frame 'energy' drifts {abs(Erot-Erot0)/abs(Erot0):.3e}"
          f"  (C_J drifted {dd:.3e})")
    check("rotating-frame energy is NOT conserved, so C_J's conservation is not vacuous",
          abs(Erot-Erot0)/abs(Erot0) > 1e-4, f"{abs(Erot-Erot0)/abs(Erot0):.2e}")

    print("\n" + "=" * 88)
    print("§4  THE EQUILIBRIA")
    print("=" * 88)
    print("\n-- 4a  L4/L5 = (1/2 - mu, +-sqrt(3)/2) must be EXACT equilibria, for every mu --")
    print(f"   {'mu':>10} {'|grad Omega| at L4':>22}")
    worst = 0.0
    for mu_t in (0.0001, 0.01, 0.1, 0.3, 0.5):
        x1t, x2t = -mu_t, 1.0-mu_t
        pl = np.array([0.5-mu_t, math.sqrt(3)/2, 0.0])
        r1v = np.array([pl[0]-x1t, pl[1], 0.0]); r2v = np.array([pl[0]-x2t, pl[1], 0.0])
        g = (-(1-mu_t)*r1v/np.linalg.norm(r1v)**3 - mu_t*r2v/np.linalg.norm(r2v)**3
             + np.array([pl[0], pl[1], 0.0]))
        print(f"   {mu_t:>10.4f} {np.linalg.norm(g):>22.3e}"
              f"   (r1 = {np.linalg.norm(r1v):.15f}, r2 = {np.linalg.norm(r2v):.15f})")
        worst = max(worst, np.linalg.norm(g))
    check("L4/L5 are exact equilibria and equilateral (r1 = r2 = 1) at every mass ratio",
          worst < 1e-15, f"worst |grad Omega| {worst:.2e}")
    print("   ⛔ CITED: linear stability iff mu < (1 - sqrt(69)/9)/2 = "
          f"{(1-math.sqrt(69)/9)/2:.9f} (Routh). NOT derived here.")

    print("\n-- 4b  the COLLINEAR points: roots of the on-axis equation, found numerically --")
    MU_S, MU_J = 1.32712440018e11, 126712764.8
    mu_sj = MU_J/(MU_S+MU_J)
    def f_axis(x, mu_):
        a_ = x + mu_; b_ = x - 1 + mu_
        return x - (1-mu_)*a_/abs(a_)**3 - mu_*b_/abs(b_)**3
    def bisect(lo, hi, mu_):
        for _ in range(400):
            mid = 0.5*(lo+hi)
            if f_axis(lo, mu_)*f_axis(mid, mu_) <= 0: hi = mid
            else: lo = mid
        return 0.5*(lo+hi)
    L1 = bisect(1-mu_sj-0.3, 1-mu_sj-1e-9, mu_sj)
    L2 = bisect(1-mu_sj+1e-9, 1-mu_sj+0.3, mu_sj)
    L3 = bisect(-1.5, -mu_sj-1e-9, mu_sj)
    hill = (mu_sj/3.0)**(1/3.0)
    print(f"   Sun-Jupiter mu = {mu_sj:.9e}")
    print(f"   {'point':>6} {'x':>18} {'dist from m2':>16} {'|f(x)|':>12}")
    for nm, xx in (("L1", L1), ("L2", L2), ("L3", L3)):
        print(f"   {nm:>6} {xx:>18.12f} {abs(xx-(1-mu_sj)):>16.9f} "
              f"{abs(f_axis(xx,mu_sj)):>12.2e}")
    print(f"   Hill approximation (mu/3)^(1/3) = {hill:.9f}")
    print(f"   L1 offset/Hill = {abs(L1-(1-mu_sj))/hill:.6f}   "
          f"L2 offset/Hill = {abs(L2-(1-mu_sj))/hill:.6f}")
    check("the collinear roots satisfy the axis equation to 1e-12",
          all(abs(f_axis(x, mu_sj)) < 1e-12 for x in (L1, L2, L3)))
    check("L1 and L2 sit within 5% of the Hill radius (the leading-order prediction)",
          abs(abs(L1-(1-mu_sj))/hill - 1) < 0.05 and abs(abs(L2-(1-mu_sj))/hill - 1) < 0.05)

    print("\n" + "=" * 88)
    print("§5  THE TWO RADII -- derived separately, because they are NOT the same thing")
    print("=" * 88)
    aJ = 5.20336301*1.495978707e8
    n2 = (MU_S+MU_J)/aJ**3
    rH = aJ*(MU_J/(3*(MU_S+MU_J)))**(1/3.0)
    rEq = aJ*math.sqrt(MU_J/MU_S)
    print("\n  HILL: the secondary's pull balances the TIDAL + centrifugal field, ~3 n^2 d:")
    print("     G m2/d^2 = 3 n^2 d,  n^2 = G(m1+m2)/a^3   =>   d = a (m2/3(m1+m2))^(1/3)")
    lhs = MU_J/rH**2; rhs = 3*n2*rH
    print(f"     check at d = r_H:  G m2/d^2 = {lhs:.6e},  3 n^2 d = {rhs:.6e},"
          f"  ratio {lhs/rhs:.12f}")
    check("the Hill radius is exactly where G m2/d^2 = 3 n^2 d", abs(lhs/rhs-1) < 1e-12)
    print("\n  FORCE EQUALITY: the secondary's pull equals the PRIMARY's pull at distance a:")
    print("     G m2/d^2 = G m1/a^2   =>   d = a sqrt(m2/m1)")
    l2_ = MU_J/rEq**2; r2_ = MU_S/aJ**2
    print(f"     check at d = r_eq: G m2/d^2 = {l2_:.6e},  G m1/a^2 = {r2_:.6e},"
          f"  ratio {l2_/r2_:.12f}")
    check("the force-equality radius is exactly where eta = 1", abs(l2_/r2_-1) < 1e-12)
    print(f"\n  r_H   = {rH:.6e} km = {rH/1.495978707e8:.6f} AU")
    print(f"  r_eq  = {rEq:.6e} km = {rEq/1.495978707e8:.6f} AU = {rEq/rH:.6f} r_H")
    print(f"  eta at ONE Hill radius = {(MU_J/rH**2)/(MU_S/aJ**2):.6f}   <- NOT 1")
    check("the two radii differ by ~2.2x, so they are different boundaries",
          abs(rH/rEq - 2.22) < 0.1, f"r_H/r_eq = {rH/rEq:.4f}")

    print("\n" + ("=== FAIL" if FAILED else "=== PASS") + f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0

if __name__ == "__main__":
    sys.exit(main())
