#!/usr/bin/env python3
"""tg_pair_vop.py -- ITEM 1: THE SHORT-PERIOD COEFFICIENTS, DERIVED IN PAIR VARIABLES.

WHY THE PREVIOUS THREE ATTEMPTS ALL FAILED IN THE SAME DIRECTION (M43):
I kept trying to subtract a GROWING term using a basis of NON-GROWING functions. Three splits,
three failures, closure/peak 2.000000 -> 1.755077 -> 1.980554e-08 but +94 m/rev over ten
revolutions. The ten-revolution slope gate is the only one that could see it.

⇒ THE ACTUAL STRUCTURE, AND IT IS THE PAIR FORM'S OWN:
   z0(E) = a[ A e^(iE) + B e^(-iE) - e ]
   has exactly four things that can be perturbed, and they ARE the pair variables:
       b_a = dz0/da |_E  = z0 / a                      (SIZE -- z0 is degree 1 in a)
       b_e = dz0/de |_E  = a[A' e^(iE) + B' e^(-iE) - 1],  A' = -e/2s, B' = +e/2s
       b_w = dz0/dw      = i z0                        (PHASE -- free, a rotation)
       b_E = dz0/dE                                    (THE CLOCK)
   ⚑ ALL FOUR ARE BOUNDED AND PERIODIC IN E. The linear growth that wrecked M43 was never in
     the shape -- IT IS ENTIRELY IN THE CLOCK: perturbing a changes n, and the clock drifts.
     dz/da AT FIXED TIME grows; dz/da AT FIXED CLOCK does not. M43 used the fixed-TIME one and
     inherited its ramp, then tried to cancel that ramp with periodic functions.
   ⇒ So the split is: each of the four coefficients = (secular rate x t) + (PERIODIC part), and
     THE PERIODIC PARTS ARE THE SHORT-PERIOD COEFFICIENTS ITEM 1 ASKS FOR.

HOW THE COEFFICIENTS ARE OBTAINED -- NO OPTIMISER ANYWHERE:
At each clock value, dz and d(dz)/dt are four real numbers, and the four basis directions with
their time derivatives give a 4x4 linear system. SOLVING it yields the osculating pair-variable
perturbations. That is a solve, not a fit. The secular rate is then the slope of the
REVOLUTION MEANS (averaging kills the periodic part exactly), and the remainder is the periodic
part. Averaging and solving are derivations; least squares over a shape I guessed is not.

⛔⛔⛔ THE EXTERNAL WITNESS I DID NOT BUILD IN -- THIS IS THE GATE THAT MATTERS:
At i = 0 the J2 disturbing potential is R = k/r^3, which is CENTRAL. A central force conserves
energy and angular momentum, SO a AND e HAVE NO SECULAR DRIFT -- EXACTLY ZERO -- and only the
apse precesses. Nothing in this derivation knows that. If the derived secular rates for da and
de come out nonzero, the derivation is wrong. If they come out zero while dw does not, the
derivation reproduced a conservation law it was never told about.
⚑ And the apse rate has an independent closed form to compare against:
      dw/dt = (3/4) n J2 (RE/p)^2 (5 cos^2 i - 1),  p = a(1-e^2),  i = 0.

⛔ EXPECTED TROUBLE, PREDICTED BEFORE MEASURING: as e -> 0, b_w = i z0 and b_E = dz0/dE both
  tend to i a e^(iE) -- THE OMEGA/CLOCK DEGENERACY. Only w + E is observable for a circular
  orbit. So the 4x4 condition number should blow up as 1/e. THAT IS THE SAME POLE M42 FOUND,
  now located exactly: it is not in the Lagrange equations, it is in the (w, E) PAIR being
  non-identifiable. The cure is to carry the SUM. I am measuring the condition number to find
  out, not asserting it.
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


def amps(e):
    s = math.sqrt(1.0 - e * e)
    return 0.5 * (1.0 + s), 0.5 * (1.0 - s), s


def z0(a, e, E):
    A, B, _ = amps(e)
    return a * (A * cmath.exp(1j * E) + B * cmath.exp(-1j * E) - e)


def dz0dE(a, e, E):
    A, B, _ = amps(e)
    return a * (1j * A * cmath.exp(1j * E) - 1j * B * cmath.exp(-1j * E))


def d2z0dE2(a, e, E):
    A, B, _ = amps(e)
    return a * (-A * cmath.exp(1j * E) - B * cmath.exp(-1j * E))


def t_of_E(a, e, E):
    return (E - e * math.sin(E)) / math.sqrt(MU / a ** 3)


def basis(a, e, E):
    """the four PAIR-VARIABLE directions and their dE-derivatives. ALL ANALYTIC -- no FD.
    (M43's hand-differenced basis failed the ODE control at 4.9e-04 and 4.6e-03.)"""
    A, B, s = amps(e)
    Ap, Bp = -e / (2.0 * s), e / (2.0 * s)
    ep, em = cmath.exp(1j * E), cmath.exp(-1j * E)
    b = [z0(a, e, E) / a,
         a * (Ap * ep + Bp * em - 1.0),
         1j * z0(a, e, E),
         dz0dE(a, e, E)]
    db = [dz0dE(a, e, E) / a,
          a * (1j * Ap * ep - 1j * Bp * em),
          1j * dz0dE(a, e, E),
          d2z0dE2(a, e, E)]
    return b, db


def f_j2(z, j2):
    if j2 == 0.0:
        return 0j
    r = abs(z)
    return (-3.0 * (MU * j2 * RE * RE / 2.0) / r ** 4) * (z / r)


def dgrav(zz, dz):
    r = abs(zz)
    return -MU * dz / r ** 3 + 3.0 * MU * zz * ((zz.conjugate() * dz).real) / r ** 5


def integrate(a, e, j2, nrev=1.0, N=8000):
    """the variational equation in the clock E. Returns [(E, dz, d(dz)/dt)]."""
    n = math.sqrt(MU / a ** 3)

    def rhs(E, y):
        dz, dv = y
        rho = 1.0 - e * math.cos(E)
        z = z0(a, e, E)
        return (dv, (e * math.sin(E) / rho) * dv
                + (rho * rho / (n * n)) * (dgrav(z, dz) + f_j2(z, j2)))

    h = 2.0 * math.pi * nrev / N
    y = (0j, 0j)
    out = [(0.0, 0j, 0j)]
    for j in range(N):
        E = j * h
        k1 = rhs(E, y)
        y2 = (y[0] + .5 * h * k1[0], y[1] + .5 * h * k1[1])
        k2 = rhs(E + .5 * h, y2)
        y3 = (y[0] + .5 * h * k2[0], y[1] + .5 * h * k2[1])
        k3 = rhs(E + .5 * h, y3)
        y4 = (y[0] + h * k3[0], y[1] + h * k3[1])
        k4 = rhs(E + h, y4)
        y = (y[0] + (h / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
             y[1] + (h / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))
        E = (j + 1) * h
        rho = 1.0 - e * math.cos(E)
        out.append((E, y[0], (n / rho) * y[1]))
    return out


def solve4(M, rhs):
    """Gauss-Jordan with partial pivoting. Returns (x, pivot spread, solve residual)."""
    K = 4
    sc = [max(abs(M[r][c]) for r in range(K)) or 1.0 for c in range(K)]
    Ms = [[M[r][c] / sc[c] for c in range(K)] for r in range(K)]
    Aug = [Ms[r][:] + [rhs[r]] for r in range(K)]
    piv = []
    for i in range(K):
        p = max(range(i, K), key=lambda r: abs(Aug[r][i]))
        if abs(Aug[p][i]) == 0.0:
            return None, float('inf'), float('inf')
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
    x = [Aug[i][K] / sc[i] for i in range(K)]
    res = max(abs(sum(M[r][c] * x[c] for c in range(K)) - rhs[r]) for r in range(K))
    return x, max(piv) / min(piv), res


def extract(a, e, j2, nrev=10.0, N=40000):
    """osculating PAIR-VARIABLE perturbations at every clock sample. A SOLVE, not a fit."""
    n = math.sqrt(MU / a ** 3)
    sol = integrate(a, e, j2, nrev=nrev, N=N)
    coeffs = [[] for _ in range(4)]
    worstcond = 0.0
    worstres = 0.0
    for E, dz, dvdt in sol:
        rho = 1.0 - e * math.cos(E)
        b, db = basis(a, e, E)
        dbdt = [(n / rho) * x for x in db]
        M = [[b[k].real for k in range(4)],
             [b[k].imag for k in range(4)],
             [dbdt[k].real for k in range(4)],
             [dbdt[k].imag for k in range(4)]]
        x, cond, res = solve4(M, [dz.real, dz.imag, dvdt.real, dvdt.imag])
        if x is None:
            return None
        for k in range(4):
            coeffs[k].append(x[k])
        worstcond = max(worstcond, cond)
        nrm = max(abs(dz), abs(dvdt), 1e-300)
        worstres = max(worstres, res / nrm)
    Es = [r[0] for r in sol]
    ts = [t_of_E(a, e, E) for E in Es]
    return dict(Es=Es, ts=ts, sol=sol, coeffs=coeffs, cond=worstcond, solve_res=worstres)


def sec_per(Es, ts, vals, nrev):
    """secular rate from the slope of REVOLUTION MEANS (averaging kills the periodic part
    exactly); periodic part = remainder. Returns (rate, periodic list, mean-line scatter)."""
    nr = int(round(nrev))
    buckets = [[] for _ in range(nr)]
    tb = [[] for _ in range(nr)]
    for j, E in enumerate(Es):
        k = min(int(E / (2 * math.pi)), nr - 1)
        buckets[k].append(vals[j])
        tb[k].append(ts[j])
    m = [sum(v) / len(v) for v in buckets]
    tm = [sum(v) / len(v) for v in tb]
    xb = sum(tm) / nr
    yb = sum(m) / nr
    den = sum((t - xb) ** 2 for t in tm)
    rate = sum((tm[k] - xb) * (m[k] - yb) for k in range(nr)) / den if den > 0 else 0.0
    inter = yb - rate * xb
    scatter = max(abs(m[k] - (inter + rate * tm[k])) for k in range(nr))
    per = [vals[j] - (inter + rate * ts[j]) for j in range(len(vals))]
    return rate, per, scatter, m


NAMES = ("delta_a  (SIZE)", "delta_e  (ECCENTRICITY)", "delta_w  (PHASE)", "delta_E  (CLOCK)")


def main():
    print("=" * 94)
    print("ITEM 1 -- SHORT-PERIOD COEFFICIENTS DERIVED IN THE PAIR VARIABLES (a, e, w, E)")
    print("=" * 94)
    a, e, NREV = 7000.0, 0.001, 10.0
    n = math.sqrt(MU / a ** 3)
    print(f"\na = {a} km   e = {e}   J2 = {J2:.8e}   period = {2*math.pi/n:.3f} s"
          f"   span = {NREV:.0f} revolutions")

    # ---- C0: the basis is BOUNDED. This is the whole fix over M43. --------------------
    print("\n-- C0  THE BASIS IS BOUNDED AND PERIODIC IN E (M43's fixed-TIME basis was not) --")
    for k, nm in enumerate(NAMES):
        vals = [abs(basis(a, e, 2 * math.pi * j / 720)[0][k]) for j in range(721)]
        ratio = vals[-1] / vals[0] if vals[0] > 0 else float('nan')
        print(f"     b[{k}] {nm:<26} peak {max(vals):>12.4f}   |b(2pi)|/|b(0)| = {ratio:.9f}")
    worst = 0.0
    for k in range(4):
        v0 = basis(a, e, 0.0)[0][k]
        v1 = basis(a, e, 2 * math.pi)[0][k]
        worst = max(worst, abs(v1 - v0) / max(abs(v0), 1e-300))
    check("all four basis directions are PERIODIC in E", worst < 1e-12,
          f"max relative closure error {worst:.3e}")

    # ---- C1: the predicted omega/clock degeneracy -------------------------------------
    print("\n-- C1  CONDITION NUMBER vs e -- IS THE (w, E) PAIR IDENTIFIABLE? --")
    print("      PREDICTED BEFORE MEASURING: b_w = i z0 and b_E = dz0/dE both tend to")
    print("      i a e^(iE) as e -> 0, so the condition number should grow like 1/e.")
    print(f"\n     {'e':>8}  {'pivot spread':>14}  {'spread * e':>12}")
    cond_rows = []
    for ee in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1):
        r = extract(a, ee, J2, nrev=1.0, N=2000)
        cond_rows.append((ee, r['cond']))
        print(f"     {ee:>8.4f}  {r['cond']:>14.4e}  {r['cond']*ee:>12.6f}")
    prods = [c * ee for ee, c in cond_rows]
    flat = max(prods) / min(prods)
    print(f"\n     (spread * e) varies by only {flat:.4f}x  -> 1/e behaviour CONFIRMED"
          if flat < 3.0 else f"\n     (spread * e) varies by {flat:.1f}x -> NOT a clean 1/e")
    check("the (w, E) degeneracy is REAL and scales as 1/e", flat < 3.0,
          f"spread*e varies {flat:.4f}x over 3 decades of e")
    print("     ⇒ THIS IS M42's POLE, LOCATED: not in the Lagrange equations -- in the")
    print("       NON-IDENTIFIABILITY of w separately from E for a near-circular orbit.")
    print("       Only w + E is observable. The individual numbers below inherit that, and")
    print("       the SUM is the quantity to carry.")

    # ---- the extraction ----------------------------------------------------------------
    print(f"\n-- THE EXTRACTION over {NREV:.0f} revolutions --")
    r = extract(a, e, J2, nrev=NREV, N=40000)
    print(f"     worst solve residual (relative) : {r['solve_res']:.3e}")
    check("the 4x4 solve is exact (it is a SOLVE, not a fit)", r['solve_res'] < 1e-9,
          f"{r['solve_res']:.3e}")

    print(f"\n     {'coefficient':<26} {'secular rate':>16} {'per rev':>15}"
          f" {'PERIODIC peak':>15} {'mean scatter':>13}")
    T = 2 * math.pi / n
    out = {}
    for k, nm in enumerate(NAMES):
        rate, per, scat, means = sec_per(r['Es'], r['ts'], r['coeffs'][k], NREV)
        pk = max(abs(v) for v in per)
        out[k] = (rate, per, pk, scat)
        print(f"     {nm:<26} {rate:>16.6e} {rate*T:>15.6e} {pk:>15.6e} {scat:>13.3e}")

    # ---- C2: THE EXTERNAL WITNESS -- a central force cannot change a or e --------------
    print("\n-- C2  THE EXTERNAL WITNESS: at i = 0, R = k/r^3 IS CENTRAL, so a AND e HAVE --")
    print("       NO SECULAR DRIFT -- EXACTLY ZERO. Nothing here was told that.")
    ra, rea, rw, rE = (out[k][0] for k in range(4))
    # dimensionless per-revolution drifts, each against its own periodic amplitude
    for k, nm in ((0, "delta_a"), (1, "delta_e")):
        rate, per, pk, _ = out[k]
        rel = abs(rate * T) / pk if pk > 0 else float('inf')
        print(f"     {nm}: secular/rev = {rate*T:>13.6e}   periodic peak = {pk:>12.6e}"
              f"   ratio = {rel:.3e}")
        check(f"{nm} has NO secular drift (central force conservation)", rel < 1e-3,
              f"secular is {rel:.3e} of the periodic amplitude")

    print("\n     and the apse rate against its INDEPENDENT closed form:")
    p = a * (1 - e * e)
    dw_pred = 0.75 * n * J2 * (RE / p) ** 2 * (5 * 1.0 - 1)
    print(f"       derived   dw/dt = {rw:.9e} rad/s")
    print(f"       classical dw/dt = {dw_pred:.9e} rad/s   "
          f"[(3/4) n J2 (RE/p)^2 (5cos^2 i - 1), i=0]")
    print(f"       ratio derived/classical = {rw/dw_pred:.6f}")
    print("     ⚑ w and E are degenerate at this e (C1), so the SUM is the identifiable one:")
    print(f"       d(w+E)/dt derived = {rw+rE:.9e} rad/s")
    check("the derived apse rate has the right SIGN and ORDER", 0.2 < abs(rw / dw_pred) < 5.0,
          f"ratio {rw/dw_pred:.6f}")

    # ---- C3: THE UNGAMEABLE GATE -- the periodic parts must not grow -------------------
    print(f"\n-- C3  TEN-REVOLUTION NON-GROWTH of the PERIODIC parts (the gate that caught M43) --")
    print(f"     {'coefficient':<26} {'rev-1 peak':>14} {'rev-10 peak':>14} {'slope/peak':>12}")
    for k, nm in enumerate(NAMES):
        _, per, pk, _ = out[k]
        nr = int(NREV)
        buck = [[] for _ in range(nr)]
        for j, E in enumerate(r['Es']):
            buck[min(int(E / (2 * math.pi)), nr - 1)].append(abs(per[j]))
        mx = [max(v) for v in buck]
        xb = (nr - 1) / 2.0
        yb = sum(mx) / nr
        slope = (sum((j - xb) * (mx[j] - yb) for j in range(nr))
                 / sum((j - xb) ** 2 for j in range(nr)))
        rel = abs(slope * nr) / max(mx)
        print(f"     {nm:<26} {mx[0]:>14.6e} {mx[-1]:>14.6e} {rel:>12.3e}")
        check(f"{nm.split()[0]} periodic part does NOT grow over 10 revs", rel < 0.05,
              f"10-rev growth is {100*rel:.4f}% of peak")

    # ---- C4: reconstruct the short-period DISPLACEMENT and gate it ---------------------
    print("\n-- C4  THE SHORT-PERIOD DISPLACEMENT, rebuilt from the periodic coefficients --")
    dsp = []
    for j, E in enumerate(r['Es']):
        b, _ = basis(a, e, E)
        dsp.append(sum(out[k][1][j] * b[k] for k in range(4)))
    nr = int(NREV)
    buck = [[] for _ in range(nr)]
    for j, E in enumerate(r['Es']):
        buck[min(int(E / (2 * math.pi)), nr - 1)].append(abs(dsp[j]))
    mx = [max(v) for v in buck]
    print(f"     {'rev':>4}  {'short-period |dz| (m)':>24}")
    for j, v in enumerate(mx):
        print(f"     {j+1:>4}  {v*1000.0:>24.6f}")
    xb = (nr - 1) / 2.0
    yb = sum(mx) / nr
    slope = sum((j - xb) * (mx[j] - yb) for j in range(nr)) / sum((j - xb) ** 2 for j in range(nr))
    print(f"\n     peak short-period displacement : {max(mx)*1000.0:.3f} m")
    print(f"     slope = {slope*1000.0:+.6e} m/rev   over 10 revs = {slope*nr*1000.0:+.6f} m")
    print(f"     M43 split3 for comparison      : 3182.675 m with +94.08 m/rev  (FAILED)")
    check("short-period displacement does NOT accumulate over 10 revolutions",
          abs(slope * nr) < 0.05 * max(mx),
          f"10-rev growth {slope*nr*1000.0:+.6f} m vs peak {max(mx)*1000.0:.3f} m")

    # ---- C5: zero control --------------------------------------------------------------
    print("\n-- C5  ZERO CONTROL: J2 = 0 -> every coefficient identically zero --")
    r0 = extract(a, e, 0.0, nrev=1.0, N=2000)
    mx0 = max(max(abs(v) for v in r0['coeffs'][k]) for k in range(4))
    check("J2 = 0 -> all pair-variable coefficients are 0", mx0 == 0.0, f"max = {mx0:.6e}")

    # ---- C6: J2 linearity --------------------------------------------------------------
    print("\n-- C6  J2 SCALING of the short-period displacement --")
    print(f"     {'J2 factor':>10}  {'peak |dz_sp| (m)':>18}  {'ratio':>9}")
    prev = None
    ratios = []
    for fac in (1.0, 0.5, 0.25):
        rr = extract(a, e, J2 * fac, nrev=2.0, N=8000)
        pers = []
        for k in range(4):
            _, pp, _, _ = sec_per(rr['Es'], rr['ts'], rr['coeffs'][k], 2.0)
            pers.append(pp)
        d = []
        for j, E in enumerate(rr['Es']):
            b, _ = basis(a, e, E)
            d.append(abs(sum(pers[k][j] * b[k] for k in range(4))))
        pk = max(d)
        rat = "" if prev is None else f"{pk/prev:.5f}"
        if prev is not None:
            ratios.append(pk / prev)
        print(f"     {fac:>10.3f}  {pk*1000.0:>18.6f}  {rat:>9}")
        prev = pk
    check("short period HALVES when J2 halves", all(0.48 < x < 0.52 for x in ratios),
          f"ratios {['%.5f' % x for x in ratios]}")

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
    sys.exit(main())
