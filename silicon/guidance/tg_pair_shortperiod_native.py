#!/usr/bin/env python3
"""tg_pair_shortperiod_native.py -- SPLIT THE NATIVE SOLUTION INTO SECULAR + SHORT PERIOD.

WHERE THIS STARTS, AND WHAT IT IS FIXING:
tg_pair_native_sp.py derived the FULL first-order perturbation on the pair form and PROVED it
against real physics (relative error halves exactly when J2 halves: 0.4998, 0.4999, 0.5000) with
the M42 1/e pole GONE (peak |dz| spans 2.41x over e = 1e-4 -> 3e-1, where the classical route
spanned 1000x). ⛔ AND IT STILL ANSWERED THE WRONG QUESTION: 118,774 m against a MEASURED
short-period residual of 1,086 m -- 109x. All five gates passed because every one of them tested
whether the solution was RIGHT and not one tested whether it was THE QUANTITY ASKED FOR.
⇒ 118 km over one revolution is the TOTAL perturbation, dominated by SECULAR drift -- the linear
  along-track ramp M22 already taught me to read as a RATE term, not a short period.

THE DECOMPOSITION, AND IT IS NATIVE:
The homogeneous solutions of the variational equation about a Keplerian reference are exactly the
derivatives of that reference with respect to its four in-plane constants. In the pair variables:
    h_A  = d z0 / d(amplitude A)      <- the pair's own up arm
    h_B  = d z0 / d(amplitude B)      <- the pair's own down arm
    h_w  = d z0 / d(omega)  =  i z0   <- rotation, FREE (a phase)
    h_tau= d z0 / d(tau)    = -dz0/dt <- the CLOCK mode
THE UP ARM AND THE DOWN ARM ARE TWO OF THE FOUR HOMOGENEOUS MODES. The pair form supplies its own
decomposition basis; I do not have to import one. Projecting dz onto this basis with CONSTANT
coefficients and keeping the residual IS the short-period extraction -- and no classical element
is ever formed, so there is no 1/e anywhere.

⛔ THE PROJECTION IS DEFINED BEFORE THE ANSWER IS LOOKED AT, AND IT CARRIES ITS OWN CONTROLS:
  P1 RECOVERY  : feed in a PURE homogeneous mode -> coefficients must come back as the unit
                 vector and the residual must be 0. A projector that cannot recover a basis
                 vector is not a projector.
  P2 PERIODICITY: the residual must RETURN TO ITS START over one revolution. That is the
                 DEFINING property of a short period, so it is the test that the split is real
                 and not just a smaller number. [[the defining identity, not my opinion]]
  P3 CONDITION : report the condition number of the normal matrix. At small e the up and down
                 arms become nearly degenerate and the fit can be ill-posed -- IF IT IS, I SAY
                 SO AND THE NUMBER IS NOT USED.
  P4 J2 SCALING: the residual must be LINEAR in J2 (first-order short period), so halving J2
                 halves the residual. A non-monotonic or non-linear curve is a bug (M40).
  P5 e SWEEP   : the residual must stay bounded as e -> 0, or the pole came back in the split.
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
    E = M
    for _ in range(80):
        f = E - e * math.sin(E) - M
        E -= f / (1.0 - e * math.cos(E))
    return E


def z_kep(t, a, e, w, tau):
    """the pair form as a function of PHYSICAL TIME. z = a[A e^(iE) + B e^(-iE) - e] e^(i w)."""
    n = math.sqrt(MU / a ** 3)
    M = n * (t - tau)
    E = solveE(M, e)
    A, B, _ = pair_amplitudes(e)
    return a * (A * cmath.exp(1j * E) + B * cmath.exp(-1j * E) - e) * cmath.exp(1j * w)


def z0_of_E(a, e, E):
    A, B, _ = pair_amplitudes(e)
    return a * (A * cmath.exp(1j * E) + B * cmath.exp(-1j * E) - e)


def t_of_E(a, e, E):
    n = math.sqrt(MU / a ** 3)
    return (E - e * math.sin(E)) / n


def f_j2_planar(z, j2):
    if j2 == 0.0:
        return 0j
    r = abs(z)
    k = MU * j2 * RE * RE / 2.0
    return (-3.0 * k / r ** 4) * (z / r)


def dgrav(z0, dz):
    r = abs(z0)
    return -MU * dz / r ** 3 + 3.0 * MU * z0 * ((z0.conjugate() * dz).real) / r ** 5


def variational(a, e, j2, nrev=1.0, N=8000):
    n = math.sqrt(MU / a ** 3)

    def rhs(E, y):
        dz, dv = y
        rho = 1.0 - e * math.cos(E)
        rhop = e * math.sin(E)
        z0 = z0_of_E(a, e, E)
        acc = dgrav(z0, dz) + f_j2_planar(z0, j2)
        return (dv, (rhop / rho) * dv + (rho * rho / (n * n)) * acc)

    Emax = 2.0 * math.pi * nrev
    h = Emax / N
    y = (0j, 0j)
    out = [(0.0, 0j)]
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
# THE PAIR BASIS. Four homogeneous modes, two of which ARE the pair's own arms.
# All by central differences at FIXED PHYSICAL TIME -- no analytic slip, and no element formed.
# -------------------------------------------------------------------------------------------
def basis_at(t, a, e, w, tau):
    A, B, s = pair_amplitudes(e)
    n = math.sqrt(MU / a ** 3)

    # the up/down arms: vary A and B INDEPENDENTLY, holding the clock fixed.
    M = n * (t - tau)
    E = solveE(M, e)
    hA = a * cmath.exp(1j * E) * cmath.exp(1j * w)       # d z0 / dA
    hB = a * cmath.exp(-1j * E) * cmath.exp(1j * w)      # d z0 / dB
    hw = 1j * z_kep(t, a, e, w, tau)                     # rotation -- free phase
    ht = -(z_kep(t + 1.0, a, e, w, tau) - z_kep(t - 1.0, a, e, w, tau)) / 2.0  # clock mode
    return [hA, hB, hw, ht]


def project(ts, dzs, a, e, w, tau):
    """least squares dz = sum c_k h_k with REAL constant c_k. Returns (c, residual, cond)."""
    K = 4
    rows = []
    for t, dz in zip(ts, dzs):
        h = basis_at(t, a, e, w, tau)
        rows.append(([x.real for x in h], dz.real))
        rows.append(([x.imag for x in h], dz.imag))
    G = [[0.0] * K for _ in range(K)]
    b = [0.0] * K
    for hv, y in rows:
        for i in range(K):
            b[i] += hv[i] * y
            for j in range(K):
                G[i][j] += hv[i] * hv[j]
    # solve by Gauss-Jordan with partial pivoting; track the pivot spread as a conditioning proxy
    Aug = [G[i][:] + [b[i]] for i in range(K)]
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
    c = [Aug[i][K] for i in range(K)]
    cond = max(piv) / min(piv)
    res = []
    for t, dz in zip(ts, dzs):
        h = basis_at(t, a, e, w, tau)
        res.append(dz - sum(c[k] * h[k] for k in range(K)))
    return c, res, cond


def run_case(a, e, j2, N=8000, verbose=False):
    sol = variational(a, e, j2, N=N)
    Es = [r[0] for r in sol]
    ts = [t_of_E(a, e, E) for E in Es]
    dzs = [r[1] for r in sol]
    c, res, cond = project(ts, dzs, a, e, 0.0, 0.0)
    peak_tot = max(abs(v) for v in dzs)
    peak_res = max(abs(v) for v in res)
    closure = abs(res[-1] - res[0])
    return dict(total=peak_tot, resid=peak_res, cond=cond, c=c,
                closure=closure, res=res, ts=ts)


def main():
    print("=" * 90)
    print("ITEM 1 -- SECULAR / SHORT-PERIOD SPLIT IN THE PAIR BASIS (no element is ever formed)")
    print("=" * 90)

    a, e = 7000.0, 0.001
    print(f"\na = {a} km   e = {e}   J2 = {J2:.8e}")
    print("PREDICTION, STATED BEFORE THE MEASUREMENT: projecting out the four homogeneous modes")
    print("with constant coefficients leaves a BOUNDED, PERIODIC residual. If it stays near 109x")
    print("the measured 1,086 m, the decomposition is wrong -- not the scale.")

    # ---- P1: the projector must recover a basis vector --------------------------------
    print("\n-- P1  RECOVERY CONTROL: project a PURE homogeneous mode --")
    print("      A projector that cannot return the unit vector on a basis element is not one.")
    sol = variational(a, e, J2, N=2000)
    ts = [t_of_E(a, e, r[0]) for r in sol]
    for idx, nm in enumerate(("h_A (up arm)", "h_B (down arm)", "h_w (rotation)", "h_tau (clock)")):
        synth = [basis_at(t, a, e, 0.0, 0.0)[idx] * 1.0 for t in ts]
        c, res, cond = project(ts, synth, a, e, 0.0, 0.0)
        pr = max(abs(v) for v in res)
        pk = max(abs(v) for v in synth)
        want = [1.0 if k == idx else 0.0 for k in range(4)]
        cerr = max(abs(c[k] - want[k]) for k in range(4))
        check(f"recover {nm}", pr / pk < 1e-8 and cerr < 1e-6,
              f"coeff err {cerr:.3e}, residual/peak {pr/pk:.3e}")

    # ---- the split ---------------------------------------------------------------------
    print("\n-- THE SPLIT at a = 7000 km, e = 0.001 --")
    r = run_case(a, e, J2, N=8000)
    print(f"     total first-order perturbation : {r['total']*1000.0:>14.3f} m")
    print(f"     SHORT-PERIOD residual          : {r['resid']*1000.0:>14.3f} m")
    print(f"     removed as secular/homogeneous : {(r['total']-r['resid'])*1000.0:>14.3f} m"
          f"   ({100.0*(1-r['resid']/r['total']):.4f}%)")
    print(f"     coefficients  c_A={r['c'][0]:.6e}  c_B={r['c'][1]:.6e}  "
          f"c_w={r['c'][2]:.6e}  c_tau={r['c'][3]:.6e}")
    print(f"     M33 MEASURED short-period residual : 1086.000 m")
    print(f"     native / measured                  : {r['resid']*1000.0/1086.0:.4f}")

    # ---- P3: conditioning --------------------------------------------------------------
    print("\n-- P3  CONDITIONING of the normal matrix --")
    print(f"     pivot spread = {r['cond']:.4e}")
    check("normal matrix well-conditioned (pivot spread < 1e12)", r['cond'] < 1e12,
          f"{r['cond']:.4e}")

    # ---- P2: periodicity, the DEFINING property ---------------------------------------
    print("\n-- P2  PERIODICITY: the residual must RETURN TO ITS START over one revolution --")
    print("      THIS IS THE DEFINING PROPERTY OF A SHORT PERIOD, so it is the test that the")
    print("      split is REAL and not merely a smaller number.")
    print(f"     |residual(2pi) - residual(0)| = {r['closure']*1000.0:.6f} m")
    print(f"     peak residual                 = {r['resid']*1000.0:.6f} m")
    frac = r['closure'] / r['resid']
    print(f"     closure / peak                = {frac:.6e}")
    check("residual closes over one revolution (closure < 10% of peak)", frac < 0.10,
          f"closure is {100*frac:.4f}% of peak")

    # ---- P4: J2 linearity --------------------------------------------------------------
    print("\n-- P4  J2 SCALING: a first-order short period must be LINEAR in J2 --")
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
    ok = all(0.48 < x < 0.52 for x in ratios)
    check("residual HALVES when J2 halves -> linear, first order", ok,
          f"ratios {['%.5f' % x for x in ratios]}")

    # ---- P5: regularity of the SPLIT ---------------------------------------------------
    print("\n-- P5  e SWEEP: the residual must stay bounded as e -> 0 (did the pole return?) --")
    print(f"     {'e':>8}  {'total (m)':>15}  {'residual (m)':>15}  {'resid * e':>13}  {'cond':>11}")
    pks = []
    for ee in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1):
        rr = run_case(a, ee, J2, N=4000)
        pks.append((ee, rr['resid']))
        print(f"     {ee:>8.4f}  {rr['total']*1000.0:>15.3f}  {rr['resid']*1000.0:>15.6f}"
              f"  {rr['resid']*ee*1000.0:>13.6f}  {rr['cond']:>11.3e}")
    vals = [p for _, p in pks]
    spread = max(vals) / min(vals)
    prods = [p * ee for ee, p in pks]
    pspread = max(prods) / min(prods)
    print(f"\n     residual spans {spread:.4f}x ;  residual * e spans {pspread:.1f}x")
    print("     (a 1/e pole would make residual*e FLAT, i.e. pspread near 1)")
    check("short-period residual BOUNDED as e -> 0", spread < 20.0, f"spread {spread:.4f}x")
    check("no 1/e pole in the split", pspread > 50.0, f"product spans {pspread:.1f}x")

    print("\n" + "=" * 90)
    if FAILED:
        print(f"=== FAIL  ({len(FAILED)} gate(s) did not pass)")
        for f in FAILED:
            print(f"      - {f}")
    else:
        print("=== PASS  (all gates, each with its control)")
    print("=" * 90)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
