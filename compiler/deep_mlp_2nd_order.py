"""Next scale: DEEP MLP (multi-layer) -- does 2nd-order step-collapse + sub-linear
CG survive depth (harder nonconvexity/conditioning)? Analytic forward + Hessian-
vector products (Jv forward-mode, J^T u reverse-mode), GRADIENT-CHECKED before use.
"""
from __future__ import annotations
import numpy as np

def init(sizes, rng):                       # sizes e.g. [1,8,8,8,1]
    P = []
    for a, b in zip(sizes[:-1], sizes[1:]):
        P.append((rng.normal(size=(b, a))*0.7, rng.normal(size=b)*0.3))
    return P
def flat(P): return np.concatenate([w.ravel() for w, b in P] + [b for w, b in P])
def unflat(v, sizes):
    P = []; i = 0
    for a, b in zip(sizes[:-1], sizes[1:]):
        w = v[i:i+a*b].reshape(b, a); i += a*b; P.append([w, None])
    for k, (a, b) in enumerate(zip(sizes[:-1], sizes[1:])):
        P[k][1] = v[i:i+b]; i += b
    return [(w, bb) for w, bb in P]

def fwd_cache(P, X):
    h = X; cache = [(None, h)]
    for l, (W, b) in enumerate(P):
        z = h @ W.T + b
        h = np.tanh(z) if l < len(P)-1 else z
        cache.append((z, h))
    return h, cache
def fwd(P, X): return fwd_cache(P, X)[0]

def jvp(P, dP, X):                            # forward-mode J·v
    h = X; dh = np.zeros_like(X)
    for l, ((W, b), (dW, db)) in enumerate(zip(P, dP)):
        z = h @ W.T + b
        dz = h @ dW.T + dh @ W.T + db
        if l < len(P)-1:
            a = np.tanh(z); dh = (1-a*a)*dz; h = a
        else:
            dh = dz; h = z
    return dh
def vjp(P, u, X):                             # reverse-mode J^T·u
    _, cache = fwd_cache(P, X)
    g = u; grads = [None]*len(P)
    for l in reversed(range(len(P))):
        z, _ = cache[l+1]; _, hprev = cache[l]
        dz = g if l == len(P)-1 else g*(1-np.tanh(z)**2)
        grads[l] = (dz.T @ hprev, dz.sum(0))
        g = dz @ P[l][0]
    return grads

# ---- gradient check (adjoint): <u, Jv> == <J^T u, v> ; and Jv vs finite diff --
def check(sizes):
    rng = np.random.default_rng(0)
    P = init(sizes, rng); X = np.linspace(-1, 1, 12).reshape(-1, 1)
    dP = init(sizes, rng); u = rng.normal(size=(12, sizes[-1]))
    Jv = jvp(P, dP, X)
    JTu = vjp(P, u, X)
    lhs = float((u*Jv).sum())
    rhs = float(sum((g[0]*d[0]).sum()+(g[1]*d[1]).sum() for g, d in zip(JTu, dP)))
    fd = (fwd(unflat(flat(P)+1e-6*flat(dP), sizes), X) - fwd(P, X))/1e-6
    return abs(lhs-rhs) < 1e-8*(1+abs(lhs)), np.max(np.abs(Jv-fd)) < 1e-4

ok_adj, ok_fd = check([1, 6, 6, 1])
print("gradient check: adjoint <u,Jv>==<J^Tu,v> :", ok_adj, " | Jv vs finite-diff:", ok_fd)
assert ok_adj and ok_fd, "HV products failed gradient check -- aborting (no silent bug)"

EPS = 1e-8
def cg(mv, b, iters, tol=1e-24):
    x = np.zeros_like(b); r = b-mv(x); p = r.copy(); rs = r@r; used = 0
    for _ in range(iters):
        used += 1; Ap = mv(p); a = rs/(p@Ap+1e-30); x += a*p; r -= a*Ap
        rs2 = r@r
        if rs2 < tol: break
        p = r+(rs2/rs)*p; rs = rs2
    return x, used

def problem(sizes, seed):
    rng = np.random.default_rng(seed)
    X = np.linspace(-1.5, 1.5, max(4*len(flat(init(sizes, rng))), 40)).reshape(-1, 1)
    Ptrue = init(sizes, np.random.default_rng(seed+99)); Y = fwd(Ptrue, X)
    N = X.shape[0]; sz = sizes
    def resid(v): return (fwd(unflat(v, sz), X)-Y).ravel()
    def loss(v): r = resid(v); return 0.5*np.mean(r*r)
    def Jv(v, d): return jvp(unflat(v, sz), unflat(d, sz), X).ravel()
    def JTu(v, u):
        gr = vjp(unflat(v, sz), u.reshape(-1, 1), X)
        return np.concatenate([g[0].ravel() for g in gr]+[g[1] for g in gr])
    v0 = flat(init(sizes, np.random.default_rng(seed)))
    return dict(P=len(v0), N=N, v0=v0, resid=resid, loss=loss, Jv=Jv, JTu=JTu)

def run_gn(pb):
    v = pb["v0"].copy(); lam = 1e-3; P = pb["P"]; cg_tot = 0
    for step in range(1, 300):
        r = pb["resid"](v); g = pb["JTu"](v, r/pb["N"])
        def mv(vv): return pb["JTu"](v, pb["Jv"](v, vv))/pb["N"] + lam*vv
        d, used = cg(mv, g, iters=2*P); cg_tot += used
        vn = v-d
        if pb["loss"](vn) <= pb["loss"](v): v = vn; lam = max(lam*0.5, 1e-9)
        else: lam = min(lam*4, 1e6)
        if pb["loss"](v) < EPS: return step, cg_tot
    return None, cg_tot

def sgd_ok(pb, cap=15000, lr=0.2):
    v = pb["v0"].copy()
    for _ in range(cap):
        L = pb["loss"](v)
        if L < EPS: return True
        if not np.isfinite(L): return False
        v = v - lr*pb["JTu"](v, pb["resid"](v)/pb["N"])
    return False

print(flush=True)
print("DEEP nets (3 hidden layers), 2nd-order vs SGD, CG/solve averaged over 3 seeds", flush=True)
print(f"{'arch':>16} {'P':>5} {'GN steps':>9} {'CG/solve':>9} {'CG/P':>6} {'SGD<15k?':>9}", flush=True)
print("-"*66, flush=True)
for width in [4, 8, 12, 16]:
    sizes = [1, width, width, width, 1]        # DEPTH-3 hidden
    steps_l, cg_l = [], []
    for s in range(3):
        pb = problem(sizes, s)
        gs, ct = run_gn(pb)
        if gs: steps_l.append(gs); cg_l.append(ct/gs)
    sgd = sgd_ok(problem(sizes, 0))            # one cheap SGD check
    P = problem(sizes, 0)["P"]
    if cg_l:
        import statistics as st
        cga = st.mean(cg_l)
        print(f"{str(sizes):>16} {P:>5} {st.mean(steps_l):>9.1f} {cga:>9.1f} {cga/P:>6.2f} {str(sgd):>9}", flush=True)
    else:
        print(f"{str(sizes):>16} {P:>5} {'(no conv)':>9}", flush=True)
print("-"*66, flush=True)
print("Question: at DEPTH, does 2nd-order still converge where SGD doesn't, and does")
print("CG/P keep falling (sub-linear)? That's the mechanism transferring to deeper nets.")
