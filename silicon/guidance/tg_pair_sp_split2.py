#!/usr/bin/env python3
"""tg_pair_sp_split2.py -- THE SPLIT, WITH A BASIS THAT IS ACTUALLY THE SOLUTION SPACE.

WHY THERE IS A SECOND VERSION. tg_pair_shortperiod_native.py failed its own periodicity gate
with two numbers that were EXACT:
    removed as secular : 50.0000%        residual : exactly half the total
    closure / peak     : 2.000000e+00
Exact halves are not physics. THE RESIDUAL WAS A STRAIGHT RAMP WITH ITS MEAN REMOVED -- the
projection CENTRED the secular drift instead of removing it.

⛔ THE CAUSE: I DROPPED d z / d a FROM THE BASIS. I wrote in that file's own header that "the up
arm and the down arm are two of the four homogeneous modes" and substituted d/dA, d/dB for
d/da, d/de. But h_A = a e^(iE) holds the clock at the UNPERTURBED mean motion, and CHANGING a
CHANGES n -- that is the mode that carries the linear-in-t drift. The single mode that is
actually secular is the one I left out. (And A + B = 1 identically, so varying them
independently is not a tangent to the Keplerian family at all: two "modes", one parameter.)

⛔⛔ AND MY RECOVERY CONTROL COULD NOT HAVE CAUGHT IT. P1 returned 0.000e+00 coefficient error on
all four modes because RECOVERING A VECTOR FROM ITS OWN SPAN IS A TAUTOLOGY. It tested the
linear algebra and never the span. Same vacuous-discriminator class as testing dA == -dB after
writing them as exact negatives. ⇒ A CONTROL BUILT FROM THE OBJECT UNDER TEST IS NOT A CONTROL.

THE NON-VACUOUS CONTROL, AND IT IS THE POINT OF THIS FILE:
A homogeneous solution of the variational equation is defined by the ODE, not by me. So:
seed the HOMOGENEOUS variational equation (J2 = 0) with h_k(0) and dh_k/dt(0), integrate, and
require it to reproduce h_k(t) over the whole revolution. A basis function that is not a
solution FAILS. That is a test against the differential equation -- an external witness.
"""
import math, cmath, sys

FAILED = []
def check(label, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"   {detail}" if detail else ""))
    if not ok:
        FAILED.append(label)
    return ok

MU = 398600.4418
RE = 6378.137
J2 = 1.08262668e-3


def pair_amplitudes(e):
    s = math.sqrt(1.0 - e * e)
    return 0.5 * (1.0 + s), 0.5 * (1.0 - s), s


def solveE(M, e):
    E = M % (2.0 * math.pi)
    for _ in range(100):
        E -= (E - e * math.sin(E) - M % (2.0 * math.pi)) / (1.0 - e * math.cos(E))
    return E + (M - M % (2.0 * math.pi))


def z_kep(t, a, e, w, tau):
    """THE PAIR FORM in physical time: z = a[A e^(iE) + B e^(-iE) - e] e^(i w)."""
    n = math.sqrt(MU / a ** 3)
    E = solveE(n * (t - tau), e)
    A, B, _ = pair_amplitudes(e)
    return a * (A * cmath.exp(1j * E) + B * cmath.exp(-1j * E) - e) * cmath.exp(1j * w)


def z0_of_E(a, e, E):
    A, B, _ = pair_amplitudes(e)
    return a * (A * cmath.exp(1j * E) + B * cmath.exp(-1j * E) - e)


def t_of_E(a, e, E):
    return (E - e * math.sin(E)) / math.sqrt(MU / a ** 3)


def f_j2_planar(z, j2):
    if j2 == 0.0:
        return 0j
    r = abs(z)
    k = MU * j2 * RE * RE / 2.0
    return (-3.0 * k / r ** 4) * (z / r)


def dgrav(z0, dz):
    r = abs(z0)
    return -MU * dz / r ** 3 + 3.0 * MU * z0 * ((z0.conjugate() * dz).real) / r ** 5


def variational(a, e, j2, N=8000, dz0=0j, dv0=0j):
    """RK4 in the clock E. dv0 is d(dz)/dt at E = 0 (not d/dE)."""
    n = math.sqrt(MU / a ** 3)

    def rhs(E, y):
        dz, dv = y
        rho = 1.0 - e * math.cos(E)
        rhop = e * math.sin(E)
        acc = dgrav(z0_of_E(a, e, E), dz) + f_j2_planar(z0_of_E(a, e, E), j2)
        return (dv, (rhop / rho) * dv + (rho * rho / (n * n)) * acc)

    h = 2.0 * math.pi / N
    rho0 = 1.0 - e
    y = (dz0, dv0 * rho0 / n)          # convert d/dt -> d/dE at E = 0
    out = [(0.0, dz0)]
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
        out.append(((j + 1) * h, y[0]))
    return out


# -------------------------------------------------------------------------------------------
# THE BASIS: the four derivatives of the reference w.r.t. its four in-plane constants,
# by central differences AT FIXED PHYSICAL TIME. d/da is the one that carries the secular ramp.
# -------------------------------------------------------------------------------------------
def basis_at(t, a, e, w, tau):
    da, de, dw, dt = a * 1e-7, 1e-8, 1e-7, 1e-2
    ha = (z_kep(t, a + da, e, w, tau) - z_kep(t, a - da, e, w, tau)) / (2 * da)
    he = (z_kep(t, a, e + de, w, tau) - z_kep(t, a, e - de, w, tau)) / (2 * de)
    hw = 1j * z_kep(t, a, e, w, tau)
    ht = (z_kep(t, a, e, w, tau + dt) - z_kep(t, a, e, w, tau - dt)) / (2 * dt)
    return [ha, he, hw, ht]

BNAMES = ("h_a (SECULAR: dn/da ramp)", "h_e (eccentricity)",
          "h_w (rotation, free phase)", "h_tau (clock)")


def project(ts, dzs, a, e, w, tau):
    K = 4
    G = [[0.0] * K for _ in range(K)]
    b = [0.0] * K
    cache = [basis_at(t, a, e, w, tau) for t in ts]
    for h, dz in zip(cache, dzs):
        for part in (0, 1):
            hv = [x.real if part == 0 else x.imag for x in h]
            y = dz.real if part == 0 else dz.imag
            for i in range(K):
                b[i] += hv[i] * y
                for j in range(K):
                    G[i][j] += hv[i] * hv[j]
    # scale columns to unit norm before solving -- otherwise the pivot spread is reporting
    # my UNITS (km vs rad vs s), not the geometry of the basis.
    sc = [math.sqrt(G[i][i]) if G[i][i] > 0 else 1.0 for i in range(K)]
    Gs = [[G[i][j] / (sc[i] * sc[j]) for j in range(K)] for i in range(K)]
    bs = [b[i] / sc[i] for i in range(K)]
    Aug = [Gs[i][:] + [bs[i]] for i in range(K)]
    piv = []
    for i in range(K):
        p = max(range(i, K), key=lambda r: abs(Aug[r][i]))
        if abs(Aug[p][i]) == 0.0:
            return None, None, float('inf')
        Aug[i], Aug[p] = Aug[p], Aug[i]
        piv.append(abs(Aug[i][i]))
        d = Aug[i][i]
        for j in range(i, K + 1):
            Aug[i][j] /= d
        for r in range(K):
            if r != i and Aug[r][i] != 0.0:
                m = Aug[r][i]
                for j in range(i, K + 1):
                    Aug[r][j] -= m * Aug[i][j]
    c = [Aug[i][K] / sc[i] for i in range(K)]
    cond = max(piv) / min(piv)
    res = [dz - sum(c[k] * h[k] for k in range(K)) for h, dz in zip(cache, dzs)]
    return c, res, cond


def run_case(a, e, j2, N=8000):
    sol = variational(a, e, j2, N=N)
    ts = [t_of_E(a, e, r[0]) for r in sol]
    dzs = [r[1] for r in sol]
    c, res, cond = project(ts, dzs, a, e, 0.0, 0.0)
    return dict(total=max(abs(v) for v in dzs), resid=max(abs(v) for v in res),
                cond=cond, c=c, closure=abs(res[-1] - res[0]), res=res, ts=ts)


def main():
    print("=" * 92)
    print("ITEM 1 -- THE SPLIT WITH A VERIFIED HOMOGENEOUS BASIS")
    print("=" * 92)
    a, e = 7000.0, 0.001
    n = math.sqrt(MU / a ** 3)
    print(f"\na = {a} km   e = {e}   J2 = {J2:.8e}   period = {2*math.pi/n:.3f} s")

    # ---- B1: THE NON-VACUOUS BASIS CONTROL -------------------------------------------
    print("\n-- B1  BASIS CONTROL AGAINST THE ODE (not against itself) --")
    print("      Seed the HOMOGENEOUS variational equation with h_k(0), dh_k/dt(0) and require")
    print("      it to reproduce h_k(t). The ODE is the external witness; my span is the suspect.")
    N = 4000
    sol = variational(a, e, 0.0, N=N)
    Es = [r[0] for r in sol]
    ts = [t_of_E(a, e, E) for E in Es]
    for idx, nm in enumerate(BNAMES):
        hk = [basis_at(t, a, e, 0.0, 0.0)[idx] for t in ts]
        dtn = 1e-2
        h0 = hk[0]
        hp = basis_at(ts[0] + dtn, a, e, 0.0, 0.0)[idx]
        hm = basis_at(ts[0] - dtn, a, e, 0.0, 0.0)[idx]
        v0 = (hp - hm) / (2 * dtn)
        prop = variational(a, e, 0.0, N=N, dz0=h0, dv0=v0)
        err = max(abs(prop[j][1] - hk[j]) for j in range(len(hk)))
        pk = max(abs(v) for v in hk)
        check(f"{nm} IS a solution of the variational ODE", err / pk < 2e-4,
              f"max err/peak = {err/pk:.3e}")

    # ---- is h_a actually secular? the claim that was wrong last time -----------------
    print("\n-- B2  WHICH MODE IS THE SECULAR ONE? (last version had NO secular mode at all) --")
    for idx, nm in enumerate(BNAMES):
        hk = [abs(basis_at(t, a, e, 0.0, 0.0)[idx]) for t in ts]
        growth = hk[-1] / max(hk[0], 1e-30)
        print(f"     {nm:<30} |h(T)|/|h(0)| = {growth:>12.4f}")
    ha_end = abs(basis_at(ts[-1], a, e, 0.0, 0.0)[0])
    ha_beg = abs(basis_at(ts[0], a, e, 0.0, 0.0)[0])
    check("h_a GROWS over one revolution -> it is the secular mode", ha_end / ha_beg > 3.0,
          f"grows {ha_end/ha_beg:.3f}x")

    # ---- the split --------------------------------------------------------------------
    print("\n-- THE SPLIT --")
    r = run_case(a, e, J2, N=8000)
    print(f"     total first-order perturbation : {r['total']*1000.0:>14.3f} m")
    print(f"     SHORT-PERIOD residual          : {r['resid']*1000.0:>14.3f} m")
    pct = 100.0 * (1 - r['resid'] / r['total'])
    print(f"     removed as secular/homogeneous : {(r['total']-r['resid'])*1000.0:>14.3f} m"
          f"   ({pct:.4f}%)")
    print(f"     coefficients: c_a={r['c'][0]:.6e} km/km  c_e={r['c'][1]:.6e}  "
          f"c_w={r['c'][2]:.6e} rad  c_tau={r['c'][3]:.6e} s")
    print(f"     pivot spread (unit-normalised) : {r['cond']:.4e}")
    check("normal matrix well-conditioned", r['cond'] < 1e9, f"{r['cond']:.4e}")
    check("removal is NOT the suspicious exact 50% of the last version",
          abs(pct - 50.0) > 0.01, f"removed {pct:.4f}%")

    # ---- P2: periodicity, the DEFINING property --------------------------------------
    print("\n-- P2  PERIODICITY -- THE DEFINING PROPERTY. This is the gate that failed before. --")
    frac = r['closure'] / r['resid']
    print(f"     |residual(2pi) - residual(0)| = {r['closure']*1000.0:.6f} m")
    print(f"     peak residual                 = {r['resid']*1000.0:.6f} m")
    print(f"     closure / peak                = {frac:.6e}   (was 2.000000e+00)")
    check("residual closes over one revolution", frac < 0.10,
          f"closure is {100*frac:.4f}% of peak")

    # ---- P4: J2 linearity -------------------------------------------------------------
    print("\n-- P4  J2 SCALING: must be LINEAR (a non-monotonic curve is a bug, M40) --")
    print(f"     {'J2 factor':>10}  {'residual (m)':>16}  {'ratio':>9}")
    prev = None
    ratios = []
    for fac in (1.0, 0.5, 0.25, 0.125):
        rr = run_case(a, e, J2 * fac, N=4000)
        rat = "" if prev is None else f"{rr['resid']/prev:.5f}"
        if prev is not None:
            ratios.append(rr['resid'] / prev)
        print(f"     {fac:>10.3f}  {rr['resid']*1000.0:>16.6f}  {rat:>9}")
        prev = rr['resid']
    check("residual HALVES when J2 halves", all(0.48 < x < 0.52 for x in ratios),
          f"ratios {['%.5f' % x for x in ratios]}")

    # ---- P5: regularity ---------------------------------------------------------------
    print("\n-- P5  e SWEEP: bounded as e -> 0? (M42's pole must stay gone) --")
    print(f"     {'e':>8}  {'total (m)':>14}  {'residual (m)':>14}  {'resid*e':>11}"
          f"  {'closure/pk':>11}  {'cond':>10}")
    vals = []
    for ee in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1):
        rr = run_case(a, ee, J2, N=4000)
        vals.append((ee, rr['resid']))
        print(f"     {ee:>8.4f}  {rr['total']*1000.0:>14.3f}  {rr['resid']*1000.0:>14.6f}"
              f"  {rr['resid']*ee*1000.0:>11.6f}  {rr['closure']/rr['resid']:>11.3e}"
              f"  {rr['cond']:>10.2e}")
    vv = [p for _, p in vals]
    spread = max(vv) / min(vv)
    prods = [p * ee for ee, p in vals]
    pspread = max(prods) / min(prods)
    print(f"\n     residual spans {spread:.4f}x ;  residual*e spans {pspread:.1f}x")
    check("residual BOUNDED as e -> 0", spread < 50.0, f"spread {spread:.4f}x")
    check("no 1/e pole", pspread > 50.0, f"product spans {pspread:.1f}x")

    # ---- the comparison that item 1 is actually about ---------------------------------
    print("\n-- WHERE THIS LANDS --")
    rr = run_case(a, 0.001, J2, N=8000)
    print(f"     native derived short period (i=0, a=7000, e=0.001) : "
          f"{rr['resid']*1000.0:.3f} m")
    print(f"     M33 MEASURED LEO short-period residual             : 1086.000 m")
    print(f"     M42 classical omega term (THE POLE)                : 4107034.000 m")
    print("     ⚑ NOT YET LIKE-FOR-LIKE: this run is i = 0 (exactly planar, radial-only J2)")
    print("       and M33 is an inclined orbit. The inclined case adds the sin^2(i) terms and")
    print("       the out-of-plane force. SCOPE STATED, NOT GLOSSED.")

    print("\n" + "=" * 92)
    if FAILED:
        print(f"=== FAIL  ({len(FAILED)} gate(s) did not pass)")
        for f in FAILED:
            print(f"      - {f}")
    else:
        print("=== PASS  (all gates, each with its control)")
    print("=" * 92)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
