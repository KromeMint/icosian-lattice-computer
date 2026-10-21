"""How does full matrix-free 2nd-order scale vs SGD as P (params) grows?

For each P: same nonconvex net, realizable target, same init. Measure:
  - 2nd-order (matrix-free GN, Hessian never formed): outer steps, CG-iters-per-solve,
    total Hessian-vector products (the native-compute work unit).
  - SGD (best of a small lr sweep): steps to the same loss (or cap).
Work units: 1 SGD step ~ 1 backprop; 1 Hv ~ 2 backprops. Report the ratio and,
critically, whether CG-iters-per-solve GROWS with P (the thing that could kill it).
Printed per-P so partial results survive a timeout.
"""

from __future__ import annotations
import numpy as np

def make_problem(H, seed=0):
    rng = np.random.default_rng(seed)
    P = 3*H + 1
    N = max(4*P, 40)
    X = np.linspace(-1.5, 1.5, N)
    def unpack(t): return t[:H], t[H:2*H], t[2*H:3*H], t[3*H]
    def fwd(t):
        w1, b1, v, c = unpack(t)
        return np.tanh(np.outer(X, w1) + b1) @ v + c
    theta_true = rng.normal(size=P)*0.9
    Y = fwd(theta_true)
    theta0 = rng.normal(size=P)*0.5
    def resid(t): return fwd(t) - Y
    def loss(t): r = resid(t); return 0.5*np.mean(r*r)
    def Jv(t, vec):
        w1, b1, v, c = unpack(t); dw1, db1, dv, dc = unpack(vec)
        Hd = np.tanh(np.outer(X, w1) + b1)
        dHd = (1 - Hd*Hd) * (np.outer(X, dw1) + db1)
        return dHd @ v + Hd @ dv + dc
    def JTu(t, u):
        w1, b1, v, c = unpack(t); Hd = np.tanh(np.outer(X, w1) + b1)
        dpre = np.outer(u, v) * (1 - Hd*Hd)
        return np.concatenate([(dpre*X[:, None]).sum(0), dpre.sum(0), Hd.T @ u, [u.sum()]])
    return dict(P=P, N=N, theta0=theta0, resid=resid, loss=loss, Jv=Jv, JTu=JTu,
                grad=lambda t: JTu(t, resid(t))/N)

EPS = 1e-8

def cg(mv, b, iters, tol=1e-24):
    x = np.zeros_like(b); r = b - mv(x); p = r.copy(); rs = r @ r; used = 0
    for i in range(iters):
        used += 1
        Ap = mv(p); a = rs/(p @ Ap + 1e-30); x += a*p; r -= a*Ap
        rs2 = r @ r
        if rs2 < tol: break
        p = r + (rs2/rs)*p; rs = rs2
    return x, used

def run_gn(pb):
    t = pb["theta0"].copy(); lam = 1e-3; P = pb["P"]; cg_total = 0
    for step in range(1, 400):
        r = pb["resid"](t); g = pb["JTu"](t, r/pb["N"])
        def mv(vv): return pb["JTu"](t, pb["Jv"](t, vv))/pb["N"] + lam*vv
        d, used = cg(mv, g, iters=P)
        cg_total += used
        tn = t - d
        if pb["loss"](tn) <= pb["loss"](t):
            t = tn; lam = max(lam*0.5, 1e-9)
        else:
            lam = min(lam*4, 1e6)
        if pb["loss"](t) < EPS:
            return step, cg_total
    return None, cg_total

def run_sgd(pb, cap=200_000):
    best = None
    for lr in [1.0, 0.3, 0.1]:
        t = pb["theta0"].copy(); ok = None
        for step in range(1, cap+1):
            L = pb["loss"](t)
            if L < EPS: ok = step; break
            if not np.isfinite(L): break
            t = t - lr*pb["grad"](t)
        if ok is not None and (best is None or ok < best): best = ok
    return best

print("=" * 78)
print("SCALING: full matrix-free 2nd-order vs SGD as P grows")
print("=" * 78)
print(f"{'P':>5} {'GN steps':>9} {'CG/solve':>9} {'total Hv':>9} {'SGD steps':>11} {'work ratio':>11}")
print("-" * 78)
for H in [4, 8, 16, 32, 64]:
    pb = make_problem(H)
    P = pb["P"]
    gn_steps, cg_total = run_gn(pb)
    sgd_steps = run_sgd(pb)
    if gn_steps:
        cg_per = cg_total / gn_steps
        work_2nd = cg_total * 2                      # Hv ~ 2 backprops
        if sgd_steps:
            ratio = f"{sgd_steps/work_2nd:.1f}x"
        else:
            ratio = f">{200000/work_2nd:.0f}x"       # SGD hit cap
        sgd_str = str(sgd_steps) if sgd_steps else ">200k"
        print(f"{P:>5} {gn_steps:>9} {cg_per:>9.1f} {work_2nd:>9} {sgd_str:>11} {ratio:>11}", flush=True)
    else:
        print(f"{P:>5} {'(GN no conv)':>9}", flush=True)

print("-" * 78)
print("Watch CG/solve as P grows: if ~flat or sub-linear, full 2nd-order SCALES.")
print("work ratio = SGD backprops / (2nd-order Hv-work); >1 means 2nd-order wins on")
print("total native work too (not just step count). Hv + CG are the IAM's native ops.")
