"""Clean baseline: CG-iters-per-solve vs P for full matrix-free 2nd-order,
AVERAGED over seeds (kills instance noise that made single points misleading).
Higher P range. Cheap SGD check (just confirm it doesn't converge). Detached run.
"""
from __future__ import annotations
import numpy as np

def make_problem(H, seed):
    rng = np.random.default_rng(seed)
    P = 3*H + 1; N = max(4*P, 40); X = np.linspace(-1.5, 1.5, N)
    def unpack(t): return t[:H], t[H:2*H], t[2*H:3*H], t[3*H]
    def fwd(t):
        w1, b1, v, c = unpack(t); return np.tanh(np.outer(X, w1)+b1) @ v + c
    Y = fwd(rng.normal(size=P)*0.9); theta0 = rng.normal(size=P)*0.5
    def resid(t): return fwd(t)-Y
    def loss(t): r = resid(t); return 0.5*np.mean(r*r)
    def Jv(t, vec):
        w1, b1, v, c = unpack(t); dw1, db1, dv, dc = unpack(vec)
        Hd = np.tanh(np.outer(X, w1)+b1); dHd = (1-Hd*Hd)*(np.outer(X, dw1)+db1)
        return dHd@v + Hd@dv + dc
    def JTu(t, u):
        w1, b1, v, c = unpack(t); Hd = np.tanh(np.outer(X, w1)+b1)
        dpre = np.outer(u, v)*(1-Hd*Hd)
        return np.concatenate([(dpre*X[:, None]).sum(0), dpre.sum(0), Hd.T@u, [u.sum()]])
    return dict(P=P, N=N, theta0=theta0, resid=resid, loss=loss, Jv=Jv, JTu=JTu,
                grad=lambda t: JTu(t, resid(t))/N)

EPS = 1e-8
def cg(mv, b, iters, tol=1e-24):
    x = np.zeros_like(b); r = b-mv(x); p = r.copy(); rs = r@r; used = 0
    for _ in range(iters):
        used += 1; Ap = mv(p); a = rs/(p@Ap+1e-30); x += a*p; r -= a*Ap
        rs2 = r@r
        if rs2 < tol: break
        p = r + (rs2/rs)*p; rs = rs2
    return x, used

def run_gn(pb):
    t = pb["theta0"].copy(); lam = 1e-3; P = pb["P"]; cg_tot = 0
    for step in range(1, 400):
        r = pb["resid"](t); g = pb["JTu"](t, r/pb["N"])
        def mv(vv): return pb["JTu"](t, pb["Jv"](t, vv))/pb["N"] + lam*vv
        d, used = cg(mv, g, iters=2*P); cg_tot += used
        tn = t-d
        if pb["loss"](tn) <= pb["loss"](t): t = tn; lam = max(lam*0.5, 1e-9)
        else: lam = min(lam*4, 1e6)
        if pb["loss"](t) < EPS: return step, cg_tot
    return None, cg_tot

def sgd_converges(pb, cap=20000, lr=0.3):     # cheap: does SGD even get close?
    t = pb["theta0"].copy()
    for _ in range(cap):
        L = pb["loss"](t)
        if L < EPS: return True
        if not np.isfinite(L): return False
        t = t - lr*pb["grad"](t)
    return False

SEEDS = 5
print("="*82, flush=True)
print("SCALING v2: CG-iters-per-solve vs P (averaged over seeds)", flush=True)
print("="*82, flush=True)
print(f"{'P':>5} {'GN steps(avg)':>14} {'CG/solve(avg)':>14} {'CG/solve range':>16} {'CG/P':>7} {'SGD<20k?':>9}", flush=True)
print("-"*82, flush=True)
for H in [4, 8, 16, 32, 64, 128, 256]:
    steps_l, cgper_l = [], []; sgd_any = False
    P = 3*H+1
    for s in range(SEEDS):
        pb = make_problem(H, seed=s)
        gs, cgt = run_gn(pb)
        if gs:
            steps_l.append(gs); cgper_l.append(cgt/gs)
        if sgd_converges(pb): sgd_any = True
    if cgper_l:
        import statistics as st
        cgavg = st.mean(cgper_l)
        print(f"{P:>5} {st.mean(steps_l):>14.1f} {cgavg:>14.1f} "
              f"{min(cgper_l):>7.1f}-{max(cgper_l):<7.1f} {cgavg/P:>7.2f} {str(sgd_any):>9}", flush=True)
    else:
        print(f"{P:>5} {'(no GN conv)':>14}", flush=True)
print("-"*82, flush=True)
print("Key column: CG/P. If it TRENDS DOWN as P grows, CG/solve is sub-linear (scales).", flush=True)
print("If ~flat, it's ~linear (needs native preconditioning). Averaged => not instance noise.", flush=True)
