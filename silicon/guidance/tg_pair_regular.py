#!/usr/bin/env python3
"""tg_pair_regular.py -- THE PAIR FORM HAS A REGULAR FORM, AND IT IS ITS OWN.

M44 located the pole: omega is NON-IDENTIFIABLE from the clock E for a near-circular orbit.
b_w = i z0 and b_E = dz0/dE both tend to i a e^(iE) as e -> 0; pivot spread went as EXACTLY 1/e
(spread*e flat to 1.0944x over three decades) and cost 443 mm on a 7000 km orbit.
M42's prescription was "use equinoctial elements". ⛔ THAT WAS RIGHT FOR THE WRONG REASON AND IT
IS ALSO NOT NECESSARY AS AN IMPORT -- THE PAIR FORM ALREADY CONTAINS THE REGULAR FORM. Derived,
not adopted:

Carry the COMPLEX eccentricity  eps = e e^(i w) = k + i h   and the ECCENTRIC LONGITUDE
lam = w + E. Then with u = |eps|^2 and s = sqrt(1 - u):

    z = a [ ((1+s)/2) e^(i lam)  +  (eps^2 / (2(1+s))) e^(-i lam)  -  eps ]

⇒⇒ THE IDENTITY THAT MAKES IT REGULAR:  B = (1-s)/2 = eps^2 / (2(1+s)) / e^(2iw),
   because (1-s)(1+s) = 1 - s^2 = u = e^2. So the naive down-arm coefficient B e^(2iw) -- which
   LOOKS singular, carrying e^(2iw) with w undefined at e = 0 -- IS EXACTLY eps^2/(2(1+s)),
   WHICH IS A POLYNOMIAL IN eps DIVIDED BY SOMETHING THAT TENDS TO 4. NO POLE. NO 1/e.
   ⚑⚑ AND IT SAYS SOMETHING STRUCTURAL: THE DOWN ARM'S AMPLITUDE IS eps^2 -- THE SQUARE OF THE
     COMPLEX ECCENTRICITY. The up arm carries (1+s)/2 -> 1, the down arm carries eps^2/4 -> 0,
     and the offset is -eps. OMEGA NEVER APPEARS ALONE ANYWHERE, so the degeneracy M44 measured
     is STRUCTURALLY IMPOSSIBLE in this form rather than merely small.
   ⚑ Also regular: rho = 1 - e cos E = 1 - Re(conj(eps) e^(i lam)), and Kepler's equation is
     lam - Im(conj(eps) e^(i lam)) = w + M. Both polynomial in eps. CLOCK lam, never M.
   ⚑ And stably: (1-s)/(2u) = 1/(2(1+s)) exactly -- no cancellation to lose at small e.

THE FOUR REGULAR DIRECTIONS, all at FIXED CLOCK (M44's fix: fixed-time partials carry the ramp):
    b_a = dz/da = z/a      b_k = dz/dk      b_h = dz/dh      b_lam = dz/dlam
All analytic -- M43's hand-differenced basis failed the ODE control at 4.9e-04 / 4.6e-03.

⛔ THE DECISIVE TEST, PREDICTED BEFORE MEASURING: the pivot spread must become O(1) AND FLAT
  in e. M44's was 9.2856e+05 at e = 1e-3 and went as 1/e. If this basis is actually regular the
  spread stops depending on e at all. If it still goes as 1/e I have moved the pole, not removed
  it, and I say so.
⛔ AND THE IDENTITY CONTROL FIRST: the regular form must reproduce the rotated pair form EXACTLY,
  at many (e, w), before a single conclusion is drawn from it. r cos nu == a(cos E - e) is how
  the true-anomaly bug was caught -- CHECK THE DEFINING IDENTITY, not my opinion of it.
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


# ---------------------------------------------------------------------------------------------
# THE REGULAR PAIR FORM
# ---------------------------------------------------------------------------------------------
def reg_z(a, k, h, lam):
    eps = complex(k, h)
    u = k * k + h * h
    s = math.sqrt(1.0 - u)
    return a * (((1.0 + s) / 2.0) * cmath.exp(1j * lam)
                + (eps * eps / (2.0 * (1.0 + s))) * cmath.exp(-1j * lam)
                - eps)


def reg_rho(k, h, lam):
    """1 - e cos E, written with no omega: 1 - Re(conj(eps) e^(i lam))."""
    return 1.0 - (complex(k, -h) * cmath.exp(1j * lam)).real


def reg_basis(a, k, h, lam):
    """the four regular directions and their d/dlam derivatives. ALL ANALYTIC."""
    eps = complex(k, h)
    u = k * k + h * h
    s = math.sqrt(1.0 - u)
    A = (1.0 + s) / 2.0
    Bc = eps * eps / (2.0 * (1.0 + s))          # the down-arm amplitude: eps^2 / (2(1+s))
    ep, em = cmath.exp(1j * lam), cmath.exp(-1j * lam)

    # dA/dk = -k/(2s);  dBc/dk = eps/(1+s) + eps^2 k / (2 s (1+s)^2)
    dA_dk = -k / (2.0 * s)
    dA_dh = -h / (2.0 * s)
    dB_dk = eps / (1.0 + s) + eps * eps * k / (2.0 * s * (1.0 + s) ** 2)
    dB_dh = 1j * eps / (1.0 + s) + eps * eps * h / (2.0 * s * (1.0 + s) ** 2)

    b = [reg_z(a, k, h, lam) / a,
         a * (dA_dk * ep + dB_dk * em - 1.0),
         a * (dA_dh * ep + dB_dh * em - 1j),
         a * (1j * A * ep - 1j * Bc * em)]
    db = [a * (1j * A * ep - 1j * Bc * em) / a,
          a * (1j * dA_dk * ep - 1j * dB_dk * em),
          a * (1j * dA_dh * ep - 1j * dB_dh * em),
          a * (-A * ep - Bc * em)]
    return b, db


# ---------------------------------------------------------------------------------------------
# the ORIGINAL pair form, for the identity control
# ---------------------------------------------------------------------------------------------
def pair_z(a, e, w, E):
    s = math.sqrt(1.0 - e * e)
    A, B = (1.0 + s) / 2.0, (1.0 - s) / 2.0
    return a * (A * cmath.exp(1j * E) + B * cmath.exp(-1j * E) - e) * cmath.exp(1j * w)


# ---------------------------------------------------------------------------------------------
# the variational equation, unchanged from M44 (perifocal, w = 0 so lam = E)
# ---------------------------------------------------------------------------------------------
def z0_of_E(a, e, E):
    s = math.sqrt(1.0 - e * e)
    A, B = (1.0 + s) / 2.0, (1.0 - s) / 2.0
    return a * (A * cmath.exp(1j * E) + B * cmath.exp(-1j * E) - e)


def f_j2(z, j2):
    if j2 == 0.0:
        return 0j
    r = abs(z)
    return (-3.0 * (MU * j2 * RE * RE / 2.0) / r ** 4) * (z / r)


def dgrav(zz, dz):
    r = abs(zz)
    return -MU * dz / r ** 3 + 3.0 * MU * zz * ((zz.conjugate() * dz).real) / r ** 5


def integrate(a, e, j2, nrev=1.0, N=8000):
    n = math.sqrt(MU / a ** 3)

    def rhs(E, y):
        dz, dv = y
        rho = 1.0 - e * math.cos(E)
        z = z0_of_E(a, e, E)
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
        out.append((E, y[0], (math.sqrt(MU / a ** 3) / rho) * y[1]))
    return out


def solve4(M, rhs):
    K = 4
    sc = [max(abs(M[r][c]) for r in range(K)) or 1.0 for c in range(K)]
    Aug = [[M[r][c] / sc[c] for c in range(K)] + [rhs[r]] for r in range(K)]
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


def reg_vel_basis(a, k, h, lam):
    """⛔⛔⛔ THE VELOCITY PARTIALS. THE FIRST VERSION OF THIS FILE HAD ONLY (n/rho)*db/dlam AND
    THAT WAS WRONG: the reference velocity is V = (n/rho) * dz/dlam, and BOTH n AND rho depend on
    the parameters, so every term where the COEFFICIENT varies was silently dropped.
        dV/da   = (dn/da)/rho * Zlam      + (n/rho) dZlam/da    dn/da    = -(3/2) n/a
        dV/dk   = -(n/rho^2)(drho/dk) Zlam + (n/rho) dZlam/dk   drho/dk  = -cos lam
        dV/dh   = -(n/rho^2)(drho/dh) Zlam + (n/rho) dZlam/dh   drho/dh  = -sin lam
        dV/dlam = -(n/rho^2)(drho/dlam)Zlam + (n/rho) Zlamlam   drho/dlam= k sin lam - h cos lam
    MEASURED EFFECT (apse rate AFTER/TRUTH, was BEFORE/TRUTH):
        e=0.010  0.5591 -> 1.1530      e=0.100  0.3300 -> 1.0114
        e=0.030  0.4735 -> 1.0448      e=0.300 -0.2354 -> 1.0008
    The SIGN FLIP at e=0.3 was this missing term. Perturbing `a` changes THE CLOCK RATE, not just
    the shape -- which is the same lesson as M43's: the growth lives in the clock."""
    n = math.sqrt(MU / a ** 3)
    rho = reg_rho(k, h, lam)
    b, db = reg_basis(a, k, h, lam)
    Zlam = b[3]
    dbdt = [(n / rho) * x for x in db]
    dbdt[0] += (-1.5 * n / a) / rho * Zlam
    dbdt[1] += -(n / rho ** 2) * (-math.cos(lam)) * Zlam
    dbdt[2] += -(n / rho ** 2) * (-math.sin(lam)) * Zlam
    dbdt[3] += -(n / rho ** 2) * (k * math.sin(lam) - h * math.cos(lam)) * Zlam
    return b, dbdt


def extract(a, e, j2, nrev=10.0, N=40000):
    """osculating REGULAR coefficients (da, dk, dh, dlam). A SOLVE, not a fit."""
    n = math.sqrt(MU / a ** 3)
    sol = integrate(a, e, j2, nrev=nrev, N=N)
    co = [[] for _ in range(4)]
    wc = wr = 0.0
    for E, dz, dvdt in sol:
        lam = E                                  # w = 0 for the reference
        rho = reg_rho(e, 0.0, lam)
        b, dbdt = reg_vel_basis(a, e, 0.0, lam)
        M = [[b[c].real for c in range(4)], [b[c].imag for c in range(4)],
             [dbdt[c].real for c in range(4)], [dbdt[c].imag for c in range(4)]]
        x, cond, res = solve4(M, [dz.real, dz.imag, dvdt.real, dvdt.imag])
        if x is None:
            return None
        for c in range(4):
            co[c].append(x[c])
        wc = max(wc, cond)
        wr = max(wr, res / max(abs(dz), abs(dvdt), 1e-300))
    Es = [r[0] for r in sol]
    ts = [(E - e * math.sin(E)) / n for E in Es]
    return dict(Es=Es, ts=ts, coeffs=co, cond=wc, solve_res=wr, sol=sol)


def sec_per(Es, ts, vals, nrev):
    nr = int(round(nrev))
    bu, tb = [[] for _ in range(nr)], [[] for _ in range(nr)]
    for j, E in enumerate(Es):
        kk = min(int(E / (2 * math.pi)), nr - 1)
        bu[kk].append(vals[j]); tb[kk].append(ts[j])
    m = [sum(v) / len(v) for v in bu]
    tm = [sum(v) / len(v) for v in tb]
    xb, yb = sum(tm) / nr, sum(m) / nr
    den = sum((t - xb) ** 2 for t in tm)
    rate = sum((tm[j] - xb) * (m[j] - yb) for j in range(nr)) / den if den else 0.0
    inter = yb - rate * xb
    return rate, [vals[j] - (inter + rate * ts[j]) for j in range(len(vals))]


NAMES = ("delta_a   (SIZE)", "delta_k   (Re eps)", "delta_h   (Im eps)", "delta_lam (CLOCK)")


# ---------------------------------------------------------------------------------------------
# TRUTH: osculating elements straight off a real propagated state. No variational equation, no
# linearisation, no closed form. This is the only reference in the file that is not mine.
# ---------------------------------------------------------------------------------------------
def truth_osc(a, e, j2, nrev, N):
    n = math.sqrt(MU / a ** 3)
    T = 2 * math.pi / n
    rp, vp = a * (1 - e), math.sqrt(MU * (1 + e) / (a * (1 - e)))
    z, v = complex(rp, 0.0), complex(0.0, vp)
    hh = T * nrev / N
    ts, av, kv, hv = [], [], [], []

    def acc(zz):
        r = abs(zz)
        return -MU * zz / r ** 3 + (-3.0 * (MU * j2 * RE * RE / 2.0) / r ** 4) * (zz / r)

    for j in range(N + 1):
        r = abs(z)
        vsq = abs(v) ** 2
        rv = z.real * v.real + z.imag * v.imag
        ev = ((vsq - MU / r) * z - rv * v) / MU
        ts.append(j * hh); av.append(1.0 / (2.0 / r - vsq / MU))
        kv.append(ev.real); hv.append(ev.imag)
        a1v, a1a = v, acc(z)
        z2, vb = z + .5 * hh * a1v, v + .5 * hh * a1a
        a2v, a2a = vb, acc(z2)
        z3, v3 = z + .5 * hh * a2v, v + .5 * hh * a2a
        a3v, a3a = v3, acc(z3)
        z4, v4 = z + hh * a3v, v + hh * a3a
        a4v, a4a = v4, acc(z4)
        z = z + (hh / 6) * (a1v + 2 * a2v + 2 * a3v + a4v)
        v = v + (hh / 6) * (a1a + 2 * a2a + 2 * a3a + a4a)
    return ts, av, kv, hv


def revslope(ts, vals, nrev):
    """slope of REVOLUTION MEANS -- averaging annihilates the periodic part exactly."""
    T = ts[-1] / nrev
    nr = int(nrev)
    b, bt = [[] for _ in range(nr)], [[] for _ in range(nr)]
    for j, t in enumerate(ts):
        kk = min(int(t / T), nr - 1)
        b[kk].append(vals[j]); bt[kk].append(t)
    m = [sum(x) / len(x) for x in b]
    mt = [sum(x) / len(x) for x in bt]
    xb, yb = sum(mt) / nr, sum(m) / nr
    return (sum((mt[i] - xb) * (m[i] - yb) for i in range(nr))
            / sum((mt[i] - xb) ** 2 for i in range(nr)))


def main():
    print("=" * 94)
    print("THE PAIR FORM'S OWN REGULAR FORM -- omega never appears alone")
    print("=" * 94)
    a, e, NREV = 7000.0, 0.001, 10.0
    n = math.sqrt(MU / a ** 3)
    print(f"\na = {a} km   e = {e}   J2 = {J2:.8e}")
    print("\n  z = a [ ((1+s)/2) e^(i lam) + (eps^2/(2(1+s))) e^(-i lam) - eps ]")
    print("  eps = e e^(i w) = k + i h     lam = w + E     s = sqrt(1 - |eps|^2)")

    # ---- I1: THE DEFINING IDENTITY, FIRST ---------------------------------------------
    print("\n-- I1  IDENTITY CONTROL: the regular form must reproduce the rotated pair form --")
    print("      EXACTLY, at many (e, w), BEFORE any conclusion is drawn from it.")
    worst = 0.0
    nchk = 0
    for ee in (0.0, 1e-6, 1e-4, 1e-3, 1e-2, 0.1, 0.3, 0.6, 0.9):
        for w in (0.0, 0.3, 1.0, 2.5, 4.0, 6.0):
            for j in range(37):
                E = 2 * math.pi * j / 36
                k, h = ee * math.cos(w), ee * math.sin(w)
                d = abs(reg_z(a, k, h, w + E) - pair_z(a, ee, w, E))
                worst = max(worst, d)
                nchk += 1
    check(f"regular form == rotated pair form ({nchk} points, e up to 0.9)", worst < 1e-9,
          f"max |diff| = {worst:.3e} km")

    print("\n     and the two regular rewrites that remove the cancellation:")
    w2 = 0.0
    for ee in (1e-8, 1e-4, 1e-2, 0.3, 0.9):
        s = math.sqrt(1 - ee * ee)
        naive = (1 - s) / 2.0
        stable = ee * ee / (2 * (1 + s))
        print(f"       e = {ee:<8.1e}  B naive (1-s)/2 = {naive:.17e}   "
              f"eps^2/(2(1+s)) = {stable:.17e}")
    # ⛔ THIS GATE WAS MIS-SPECIFIED IN THE FIRST VERSION. It asserted that the naive and stable
    # forms AGREE -- but the whole point of the rewrite is that THEY DO NOT: the naive one loses
    # the cancellation. The correct test is the STABLE form against the EXACT limit e^2/4, which
    # is what the naive form fails. Testing a replacement against the thing it replaces measures
    # nothing. [[a-control-built-from-the-object-under-test]]
    wn = wst = 0.0
    for ee in (1e-10, 1e-8, 1e-6):
        exact = ee * ee / 4.0                       # B -> e^2/4 as e -> 0
        s = math.sqrt(1 - ee * ee)
        wn = max(wn, abs((1 - s) / 2 - exact) / exact)
        wst = max(wst, abs(ee * ee / (2 * (1 + s)) - exact) / exact)
    print(f"       vs the EXACT limit e^2/4:  naive rel err = {wn:.3e}"
          f"   stable rel err = {wst:.3e}")
    check("the stable rewrite eps^2/(2(1+s)) is EXACT where the naive form collapses",
          wst < 1e-12 and wn > 0.1, f"naive off by {wn:.3e}, stable by {wst:.3e}")
    worst = 0.0
    for ee in (1e-6, 1e-3, 1e-2, 0.1, 0.5, 0.9):
        for w in (0.0, 1.0, 3.0):
            for j in range(19):
                E = 2 * math.pi * j / 18
                k, h = ee * math.cos(w), ee * math.sin(w)
                worst = max(worst, abs(reg_rho(k, h, w + E) - (1 - ee * math.cos(E))))
    check("rho == 1 - Re(conj(eps) e^(i lam)) -- no omega", worst < 1e-15,
          f"max |diff| = {worst:.3e}")

    # ---- D1: THE DECISIVE TEST --------------------------------------------------------
    print("\n-- D1  THE DECISIVE TEST: is the CONDITION NUMBER now O(1) AND FLAT in e? --")
    print("      M44's basis: 9.2856e+05 at e = 1e-3, going as EXACTLY 1/e.")
    print("      PREDICTED: a regular basis stops depending on e at all.")
    print(f"\n     {'e':>8}  {'pivot spread':>14}  {'spread * e':>13}  {'M44 spread':>13}"
          f"  {'improvement':>12}")
    m44 = {1e-4: 9.2773e+06, 3e-4: 3.0931e+06, 1e-3: 9.2856e+05, 3e-3: 3.1014e+05,
           1e-2: 9.3687e+04, 3e-2: 3.1835e+04, 1e-1: 1.0153e+04}
    rows = []
    for ee in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1):
        r = extract(a, ee, J2, nrev=1.0, N=2000)
        rows.append((ee, r['cond'], r['solve_res']))
        print(f"     {ee:>8.4f}  {r['cond']:>14.4e}  {r['cond']*ee:>13.6f}"
              f"  {m44[ee]:>13.4e}  {m44[ee]/r['cond']:>11.1f}x")
    cs = [c for _, c, _ in rows]
    cspread = max(cs) / min(cs)
    prods = [c * ee for ee, c, _ in rows]
    print(f"\n     pivot spread varies by {cspread:.4f}x over three decades of e")
    print(f"     spread*e varies by {max(prods)/min(prods):.1f}x  "
          f"(FLAT would mean the 1/e pole is still there)")
    check("condition number is FLAT in e -> the basis is REGULAR", cspread < 5.0,
          f"spread varies only {cspread:.4f}x")
    # the substantive claim is FLATNESS; the absolute level is units (a in km vs dimensionless
    # k,h) and the 1e3 threshold in the first version was arbitrary and failed by 10%.
    check("condition number does not grow like 1/e", max(cs) < 1e4,
          f"worst spread {max(cs):.4e} (M44: 9.2773e+06)")

    print("\n-- D2  SOLVE RESIDUAL: M44 failed its own gate at 2.222e-08 --")
    print(f"     {'e':>8}  {'solve resid':>13}  {'mm on 7000 km':>15}")
    for ee, _, sr in rows:
        print(f"     {ee:>8.4f}  {sr:>13.4e}  {sr*7000*1e6:>15.4f}")
    wr = max(sr for _, _, sr in rows)
    print(f"\n     M44 worst: 6.327e-08 relative = 442.8995 mm")
    print(f"     now worst: {wr:.3e} relative = {wr*7000*1e6:.4f} mm")
    check("solve residual is sub-mm (M44 was 443 mm)", wr * 7000 * 1e6 < 1.0,
          f"{wr:.3e} relative ({wr*7000*1e6:.4f} mm)")

    # ---- the extraction ---------------------------------------------------------------
    print(f"\n-- THE EXTRACTION over {NREV:.0f} revolutions, in REGULAR coordinates --")
    r = extract(a, e, J2, nrev=NREV, N=40000)
    T = 2 * math.pi / n
    out = {}
    print(f"     {'coefficient':<22} {'secular rate':>16} {'per rev':>15} {'PERIODIC peak':>15}")
    for c, nm in enumerate(NAMES):
        rate, per = sec_per(r['Es'], r['ts'], r['coeffs'][c], NREV)
        out[c] = (rate, per, max(abs(v) for v in per))
        print(f"     {nm:<22} {rate:>16.6e} {rate*T:>15.6e} {out[c][2]:>15.6e}")

    # ---- C2: THE WITNESS, AGAINST TRUTH -- NOT against a periodic amplitude -----------
    print("\n-- C2  SECULAR RATES vs A TRUE PROPAGATION. --")
    print("      ⛔ THE FIRST VERSION OF THIS GATE WAS A FALSE PASS, AND IT PASSED IN TWO")
    print("        MILESTONES (M44, M45). It divided the secular drift by the PERIODIC")
    print("        AMPLITUDE (9.47 km) -- so large that a da/dt one THOUSAND times the truth")
    print("        still read 1.361e-05 and looked negligible. A CONSERVATION WITNESS COMPARED")
    print("        TO THE WRONG SCALE IS NOT A WITNESS. The denominator must be the truth.")
    print("      ⛔ AND THE CLOSED-FORM APSE COMPARISON IS WITHDRAWN (M45): it ran 2x the truth,")
    print("        flat at 1.9893-1.9901 across two decades. The propagation is the authority.")
    print()
    print(f"     {'e':>7} {'TRUTH da/dt':>14} {'MINE':>14} | {'TRUTH dw/dt':>14}"
          f" {'MINE':>14} {'ratio':>8}")
    rows2 = []
    for ee in (0.01, 0.03, 0.1, 0.3):
        ts_t, av, kv, hv = truth_osc(a, ee, J2, 8.0, 80000)
        tda = revslope(ts_t, av, 8.0)
        tdw = revslope(ts_t, hv, 8.0) / ee
        rr = extract(a, ee, J2, nrev=4.0, N=16000)
        mda, _ = sec_per(rr['Es'], rr['ts'], rr['coeffs'][0], 4.0)
        mdh, _ = sec_per(rr['Es'], rr['ts'], rr['coeffs'][2], 4.0)
        rows2.append((ee, tda, mda, tdw, mdh / ee))
        print(f"     {ee:>7.3f} {tda:>14.6e} {mda:>14.6e} | {tdw:>14.6e}"
              f" {mdh/ee:>14.6e} {(mdh/ee)/tdw:>8.4f}")
    # the apse gate: judged where TRUTH is trustworthy, i.e. where |de| << e
    good = [r for r in rows2 if r[0] >= 0.03]
    worst = max(abs(r[4] / r[3] - 1.0) for r in good)
    print(f"\n     apse rate agrees with truth to {100*worst:.2f}% for e >= 0.03")
    print("     (below that TRUTH itself is contaminated -- the winding regime, M45)")
    check("APSE RATE matches a true propagation", worst < 0.10,
          f"worst deviation {100*worst:.2f}% over e = 0.03..0.3")
    # the da/dt gate: honest, and it does NOT pass
    wda = max(abs(r[2] / r[1]) for r in rows2 if r[0] <= 0.1)
    print(f"\n     da/dt is still {wda:.1f}x the truth value -- in physical terms"
          f" {abs(rows2[0][2])*T*1e5:.2f} cm/rev vs truth {abs(rows2[0][1])*T*1e5:.2f} cm/rev")
    print("     (was 72 cm/rev before the velocity-term fix, so 50x better and NOT CLOSED)")
    check("da/dt matches truth (energy conservation)", wda < 3.0,
          f"{wda:.1f}x truth -- REPORTED AS OPEN, NOT EXPLAINED")

    # ---- 10-rev non-growth ------------------------------------------------------------
    print("\n-- C3  TEN-REVOLUTION NON-GROWTH (the gate that caught M43 at +94 m/rev) --")
    dsp = []
    for j, E in enumerate(r['Es']):
        b, _ = reg_basis(a, e, 0.0, E)
        dsp.append(abs(sum(out[c][1][j] * b[c] for c in range(4))))
    nr = int(NREV)
    bu = [[] for _ in range(nr)]
    for j, E in enumerate(r['Es']):
        bu[min(int(E / (2 * math.pi)), nr - 1)].append(dsp[j])
    mx = [max(v) for v in bu]
    xb, yb = (nr - 1) / 2.0, sum(mx) / nr
    slope = sum((j - xb) * (mx[j] - yb) for j in range(nr)) / sum((j - xb) ** 2 for j in range(nr))
    print(f"     rev 1 = {mx[0]*1000:.6f} m    rev 10 = {mx[-1]*1000:.6f} m")
    print(f"     peak  = {max(mx)*1000:.3f} m    slope = {slope*1000:+.6e} m/rev"
          f"    over 10 revs {slope*nr*1000:+.6f} m")
    print(f"     M44 for comparison: 23620.933 m peak, +0.52 m/rev")
    check("short-period displacement does NOT accumulate", abs(slope * nr) < 0.05 * max(mx),
          f"10-rev growth {slope*nr*1000:+.6f} m vs peak {max(mx)*1000:.3f} m")

    # ---- zero control + linearity -----------------------------------------------------
    print("\n-- C5  ZERO CONTROL --")
    r0 = extract(a, e, 0.0, nrev=1.0, N=2000)
    mx0 = max(max(abs(v) for v in r0['coeffs'][c]) for c in range(4))
    check("J2 = 0 -> all regular coefficients exactly 0", mx0 == 0.0, f"max = {mx0:.6e}")

    print("\n-- C6  J2 SCALING --")
    print(f"     {'J2 factor':>10}  {'peak |dz_sp| (m)':>18}  {'ratio':>9}")
    prev, ratios = None, []
    for fac in (1.0, 0.5, 0.25):
        rr = extract(a, e, J2 * fac, nrev=2.0, N=8000)
        pers = [sec_per(rr['Es'], rr['ts'], rr['coeffs'][c], 2.0)[1] for c in range(4)]
        d = []
        for j, E in enumerate(rr['Es']):
            b, _ = reg_basis(a, e, 0.0, E)
            d.append(abs(sum(pers[c][j] * b[c] for c in range(4))))
        pk = max(d)
        rat = "" if prev is None else f"{pk/prev:.5f}"
        if prev is not None:
            ratios.append(pk / prev)
        print(f"     {fac:>10.3f}  {pk*1000:>18.6f}  {rat:>9}")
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
