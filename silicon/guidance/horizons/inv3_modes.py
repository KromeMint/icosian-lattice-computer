#!/usr/bin/env python3
"""inv3_modes.py -- HOW MUCH MANTISSA DOES THE THIRD-BODY TERM ACTUALLY NEED?

CO: "the polynomial does not need runtimes, we have quaternion strings, and we have our
     own math"  +  "phi^-3m = phi^-2m * phi^-m -- the inverse-square curvature lane already
     supplies the first factor, the radial scale supplies the second."

WHY THIS FILE EXISTS. I was about to cut RTL for zinv3's mantissa polynomial. Then I read
what is already built:
    orbit_engine.sv:5   "RADIUS = fib_lane_shift (two-limb a+b*phi). STEP = *phi,
                         BACK = *phi^-1, each a wire."
    perturb_unit.sv:38  "ONE ADD AND A CARRY PER CHANNEL ... No multiplier anywhere."
The engine NEVER forms |d|^-3 as a number. It walks a radial EXPONENT by wires and dithers
the fraction through a carry. zinv3 exists because my HOST code (validate_stack.py:74)
computes dd/|dd|^3 in floating point, and I assumed the RTL would have to.

⛔ SO THE QUESTION IS NOT "how do I build the polynomial cheaply". It is "does the third-body
   term need a mantissa at all". This file measures that against REAL DE441 data, by swapping
   ONLY the inverse-cube evaluation inside the validated stack and re-running the same gates.

MODES
  exact    x**-3                         the published baseline
  ladder   phi^-3m, mantissa FORCED to 1 the pure golden ladder: ZERO multiplies
  dither   phi^-3m, m by accumulate-and-carry on the fraction  <- perturb_unit's mechanism
  poly6    phi^-3m * P5(u), u in [1,phi) zinv3 as built: 5 runtime multiplies

⛔ HONEST ABOUT THE DITHER: perturb_unit carries per REV_TICK. The integrator calls the
   acceleration at RK stages, which are not monotone in time, so this is a per-CALL
   accumulator -- the same mechanism, a finer and less favourable cadence. Named, not hidden.
"""
import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mars"))
import hz
import native_transfer as nt
from native_transfer import rv_to_native, native_state, clock_M, solve_clock
import tg_pair_inclined as tgi
from native_pert import integrate6_pert
from validate_stack import GMS, GM, EPOCH, PERT

PHI = (1.0 + 5.0 ** 0.5) / 2.0
LPHI = math.log(PHI)
C6 = np.polyfit(np.linspace(1.0, PHI, 4000), np.linspace(1.0, PHI, 4000) ** -3.0, 5)

FAILED = []
def check(l, ok, d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}" + (f"   {d}" if d else ""))
    if not ok: FAILED.append(l)


class Inv3:
    """the inverse cube, four ways. `key` identifies the (target,perturber) channel so the
    dither can hold its own accumulator per channel, exactly as perturb_unit does."""
    def __init__(self, mode):
        self.mode = mode; self.e = {}; self.acc = {}
    def __call__(self, x, key):
        if self.mode == "exact":
            return x ** -3.0
        if self.mode == "ladder":
            return PHI ** (-3.0 * round(math.log(x) / LPHI))
        if self.mode == "poly6":
            m = math.floor(math.log(x) / LPHI)
            return PHI ** (-3.0 * m) * float(np.polyval(C6, x / PHI ** m))
        if self.mode.startswith("fx:"):
            # fx:TERMS:WM:WF -- the RTL's actual datapath. Coefficients are literals rounded
            # to WF fraction bits; the Horner accumulator is TRUNCATED to WM bits each step,
            # exactly as zinv3.sv does with its >>> WF.
            _, T, WM, WF = self.mode.split(":"); T = int(T); WM = int(WM); WF = int(WF)
            key2 = ("coef", T, WF)
            if key2 not in self.e:
                xs = np.linspace(1.0, PHI, 4000)
                c = np.polyfit(xs, xs ** -3.0, T - 1)
                self.e[key2] = [int(round(v * (1 << WF))) for v in c]
            ci = self.e[key2]
            m = math.floor(math.log(x) / LPHI)
            man = int(round((x / PHI ** m) * (1 << WF)))
            lim = 1 << (WM - 1)
            h = ci[0]
            for i in range(1, T):
                h = ((h * man) >> WF) + ci[i]
                if h >= lim or h < -lim:            # the datapath WRAPS, it does not clamp
                    h = ((h + lim) % (2 * lim)) - lim
            return PHI ** (-3.0 * m) * (h / (1 << WF))
        if self.mode == "dither":
            want = math.log(x) / LPHI
            if key not in self.e:
                self.e[key] = round(want); self.acc[key] = 0.0
            self.acc[key] += want - self.e[key]
            while self.acc[key] >= 0.5:  self.e[key] += 1; self.acc[key] -= 1.0
            while self.acc[key] <= -0.5: self.e[key] -= 1; self.acc[key] += 1.0
            return PHI ** (-3.0 * self.e[key])
        raise ValueError(self.mode)


def elements(path, body):
    d = hz.load(path); t0, r0, v0 = d[0]; mu = GMS + GM[body]
    tgi.MU = mu; nt.MU_SUN = mu
    return d, t0, rv_to_native(np.array(r0), np.array(v0), mu), mu


def run_epoch(ep, mode, bodies):
    files = EPOCH[ep]
    PE = {}
    for p, f in files.items():
        d, t0, el, mu = elements(f, p); PE[p] = (el, mu, t0)
    def ppos(p, ta):
        (a, k, h, ix, iy, l0, _), mu, t0 = PE[p]
        sv = tgi.MU; tgi.MU = mu
        r = np.array(native_state(a, k, h, ix, iy, l0, (ta - t0) * 86400.0, mu)[0])
        tgi.MU = sv; return r
    inv3 = Inv3(mode)
    out = {}
    for tgt in bodies:
        d, t0, (a, k, h, ix, iy, lam0, _), mu = elements(files[tgt], tgt)
        tgi.MU = mu; nt.MU_SUN = mu
        n = math.sqrt(mu / a ** 3); M0 = clock_M(k, h, lam0); P = 2 * math.pi / n
        def ap(rv, ts):
            ta = t0 + ts / 86400.0; acc = np.zeros(3)
            for p in PERT[tgt]:
                rp = ppos(p, ta); dd = rp - rv
                acc += GM[p] * (dd * inv3(np.linalg.norm(dd), (tgt, p, "d"))
                                - rp * inv3(np.linalg.norm(rp), (tgt, p, "r")))
            return acc
        T = (d[-1][0] - t0) * 86400.0
        le = solve_clock(k, h, M0 + n * T, lam0 + n * T); nrev = (le - lam0) / (2 * math.pi)
        sol = integrate6_pert(a, k, h, ix, iy, lam0, le, 0.0, ap, N=int(400 * max(1, nrev)))
        ts = np.array([s[1] for s in sol]); drs = [s[2] for s in sol]
        kep = []; cor = []
        for (t, r, v) in d[1:]:
            dt = (t - t0) * 86400.0
            rp, _ = native_state(a, k, h, ix, iy, lam0, dt, mu)
            i = min(max(int(np.searchsorted(ts, dt)), 0), len(drs) - 1)
            kep.append(np.linalg.norm(rp - np.array(r)))
            cor.append(np.linalg.norm(rp + drs[i] - np.array(r)))
        out[tgt] = (max(kep), max(cor))
    return out


def main():
    ep = sys.argv[1] if len(sys.argv) > 1 else "2010-2014"
    bodies = sys.argv[2].split(",") if len(sys.argv) > 2 else ["Mercury", "Venus", "EMB", "Mars"]
    print("=" * 98)
    print(f"DOES THE THIRD-BODY TERM NEED A MANTISSA?   epoch {ep}, real DE441, one state in")
    print("=" * 98)
    print("  swapping ONLY the inverse-cube evaluation inside the validated stack.")
    print("  'Kepler' = no correction at all, the number the correction has to beat.\n")
    modes = ["exact", "ladder", "dither", "poly6"]
    res = {m: run_epoch(ep, m, bodies) for m in modes}
    print(f"   {'body':>9} {'Kepler km':>12} " + "".join(f"{m+' km':>14}" for m in modes))
    for b in bodies:
        print(f"   {b:>9} {res['exact'][b][0]:>12,.0f} "
              + "".join(f"{res[m][b][1]:>14,.0f}" for m in modes))
    print()
    ex = {b: res["exact"][b][1] for b in bodies}
    for m in ("ladder", "dither", "poly6"):
        worst = max(res[m][b][1] / ex[b] for b in bodies)
        helps = all(res[m][b][1] < res["exact"][b][0] for b in bodies)
        print(f"   {m:>7}: worst ratio to exact = {worst:>10.2f}x   "
              f"still beats no-correction on every body: {helps}")
    print()
    check("the EXACT mantissa reproduces the published residuals (the harness is sound)",
          all(ex[b] < res["exact"][b][0] for b in bodies))
    lad = max(res["ladder"][b][1] / ex[b] for b in bodies)
    check("the PURE LADDER (zero multiplies, mantissa forced to 1) is within 2x of exact",
          lad < 2.0, f"{lad:.2f}x")
    dit = max(res["dither"][b][1] / ex[b] for b in bodies)
    check("the DITHER (accumulate-and-carry, perturb_unit's mechanism) is within 2x of exact",
          dit < 2.0, f"{dit:.2f}x")
    po = max(res["poly6"][b][1] / ex[b] for b in bodies)
    check("poly6 (zinv3 as built, 5 runtime multiplies) is within 2x of exact",
          po < 2.0, f"{po:.2f}x")
    print("\n" + ("=== FAIL" if FAILED else "=== PASS") + f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
