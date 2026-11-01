"""Does the second-order step-collapse survive ATTENTION? — the open exponent.

WHY THIS EXISTS
    scaling_2nd_order_v2.py measured CG-iters-per-solve ~P^0.34 on a 1-hidden-layer
    tanh net, and deep_mlp_2nd_order.py measured ~P^0.67 on three hidden layers. The
    exponent roughly DOUBLED with depth. Attention is not MLP depth, and the open
    question (HAILO, 210500Z SEP) is: if the exponent passes 1.0 on a transformer
    block, the per-solve cost stops being sub-linear and the "minutes not weeks"
    advantage narrows to step-collapse alone.

    This runs the SAME harness (same CG, same matrix-free Gauss-Newton with the same
    LM lambda schedule, same EPS target, same seed averaging, same CG/P column) and
    changes ONLY the model: a real single-head self-attention block + MLP, with the
    softmax Jacobian carried exactly.

NO AUTODIFF IS AVAILABLE HERE (numpy only, no torch/jax), so Jv and JTu are
hand-derived. **That derivation is the single most likely source of a wrong answer**,
so nothing is reported until three checks pass:

    [1] ADJOINT IDENTITY   <Jv(v), u> == <v, JTu(u)>   -- catches any transpose error
    [2] JV vs FINITE DIFF  Jv(v) == (f(t+hv)-f(t-hv))/2h
    [3] GRADIENT CHECK     JTu(r)/N == central-difference grad of the loss

and until the MLP POSITIVE CONTROL reproduces the known ~P^0.34. A harness that
cannot recover the published number has not earned the right to report a new one.
"""
from __future__ import annotations
import numpy as np, math, statistics as st, sys, time

EPS = 1e-8

# ─────────────────────────────── shared harness (verbatim method) ──────────────
def cg(mv, b, iters, tol=1e-24):
    x = np.zeros_like(b); r = b - mv(x); p = r.copy(); rs = r @ r; used = 0
    for _ in range(iters):
        used += 1; Ap = mv(p); a = rs / (p @ Ap + 1e-30); x += a * p; r -= a * Ap
        rs2 = r @ r
        if rs2 < tol: break
        p = r + (rs2 / rs) * p; rs = rs2
    return x, used

def run_gn(pb, max_steps=400):
    t = pb["theta0"].copy(); lam = 1e-3; P = pb["P"]; cg_tot = 0
    for step in range(1, max_steps + 1):
        r = pb["resid"](t); g = pb["JTu"](t, r / pb["N"])
        def mv(vv): return pb["JTu"](t, pb["Jv"](t, vv)) / pb["N"] + lam * vv
        d, used = cg(mv, g, iters=2 * P); cg_tot += used
        tn = t - d
        if pb["loss"](tn) <= pb["loss"](t): t = tn; lam = max(lam * 0.5, 1e-9)
        else: lam = min(lam * 4, 1e6)
        if pb["loss"](t) < EPS: return step, cg_tot
    return None, cg_tot

def sgd_converges(pb, cap=20000, lr=0.3):
    t = pb["theta0"].copy()
    for _ in range(cap):
        L = pb["loss"](t)
        if L < EPS: return True
        if not np.isfinite(L): return False
        t = t - lr * pb["grad"](t)
    return False

# ─────────────────── MODEL A: the 1-hidden-layer MLP (POSITIVE CONTROL) ────────
def make_mlp(H, seed):
    rng = np.random.default_rng(seed)
    P = 3 * H + 1; N = max(4 * P, 40); X = np.linspace(-1.5, 1.5, N)
    def unpack(t): return t[:H], t[H:2*H], t[2*H:3*H], t[3*H]
    def fwd(t):
        w1, b1, v, c = unpack(t); return np.tanh(np.outer(X, w1) + b1) @ v + c
    Y = fwd(rng.normal(size=P) * 0.9); theta0 = rng.normal(size=P) * 0.5
    def Jv(t, vec):
        w1, b1, v, c = unpack(t); dw1, db1, dv, dc = unpack(vec)
        Hd = np.tanh(np.outer(X, w1) + b1); dHd = (1 - Hd*Hd) * (np.outer(X, dw1) + db1)
        return dHd @ v + Hd @ dv + dc
    def JTu(t, u):
        w1, b1, v, c = unpack(t); Hd = np.tanh(np.outer(X, w1) + b1)
        dpre = np.outer(u, v) * (1 - Hd*Hd)
        return np.concatenate([(dpre * X[:, None]).sum(0), dpre.sum(0), Hd.T @ u, [u.sum()]])
    def resid(t): return fwd(t) - Y
    def loss(t): r = resid(t); return 0.5 * np.mean(r*r)
    return dict(P=P, N=N, theta0=theta0, resid=resid, loss=loss, Jv=Jv, JTu=JTu,
                grad=lambda t: JTu(t, resid(t)) / N, label=f"MLP H={H}")

# ──────────── MODEL B: single-head self-attention + MLP (the real question) ────
#   Q=XWq  K=XWk  V=XWv   S=QK'/sqrt(d)   A=softmax(S,rows)
#   C=AV   O=CWo   Hh=tanh(OW1+b1)   Y=HhW2+b2
#   softmax row Jacobian J_i = diag(A_i) - A_i A_i'  is SYMMETRIC => same formula
#   is used for the forward push and the pullback. That symmetry is what check [1]
#   is really testing.
def make_attn(d, h, seed, n_tok=None):
    rng = np.random.default_rng(seed)
    szs = [d*d, d*d, d*d, d*d, d*h, h, h*d, d]          # Wq Wk Wv Wo W1 b1 W2 b2
    P = sum(szs); off = np.cumsum([0] + szs)
    N = n_tok if n_tok else max(int(math.ceil(4*P/d)), 16)
    X = rng.normal(size=(N, d)) / math.sqrt(d)
    scale = 1.0 / math.sqrt(d)

    def unpack(t):
        g = [t[off[i]:off[i+1]] for i in range(8)]
        return (g[0].reshape(d,d), g[1].reshape(d,d), g[2].reshape(d,d), g[3].reshape(d,d),
                g[4].reshape(d,h), g[5], g[6].reshape(h,d), g[7])

    def pack(gWq,gWk,gWv,gWo,gW1,gb1,gW2,gb2):
        return np.concatenate([gWq.ravel(),gWk.ravel(),gWv.ravel(),gWo.ravel(),
                               gW1.ravel(),gb1.ravel(),gW2.ravel(),gb2.ravel()])

    def cache(t):
        Wq,Wk,Wv,Wo,W1,b1,W2,b2 = unpack(t)
        Q = X@Wq; K = X@Wk; V = X@Wv
        S = (Q@K.T)*scale
        S = S - S.max(axis=1, keepdims=True)
        E = np.exp(S); A = E/E.sum(axis=1, keepdims=True)
        C = A@V; O = C@Wo; Hp = O@W1 + b1; Hh = np.tanh(Hp); Y = Hh@W2 + b2
        return dict(Wq=Wq,Wk=Wk,Wv=Wv,Wo=Wo,W1=W1,b1=b1,W2=W2,b2=b2,
                    Q=Q,K=K,V=V,A=A,C=C,O=O,Hh=Hh,Y=Y)

    def fwd(t): return cache(t)["Y"].ravel()
    Y_star = fwd(rng.normal(size=P)*0.6)
    theta0 = rng.normal(size=P)*0.4

    def Jv(t, vec):
        c = cache(t); dWq,dWk,dWv,dWo,dW1,db1,dW2,db2 = unpack(vec)
        A, V, Cc, O, Hh = c["A"], c["V"], c["C"], c["O"], c["Hh"]
        dQ = X@dWq; dK = X@dWk; dV = X@dWv
        dS = (dQ@c["K"].T + c["Q"]@dK.T)*scale
        dA = A*(dS - (A*dS).sum(axis=1, keepdims=True))      # softmax pushforward
        dC = dA@V + A@dV
        dO = dC@c["Wo"] + Cc@dWo
        dHp = dO@c["W1"] + O@dW1 + db1
        dH = (1 - Hh*Hh)*dHp
        return (dH@c["W2"] + Hh@dW2 + db2).ravel()

    def JTu(t, u):
        c = cache(t); U = u.reshape(N, d)
        A, V, Cc, O, Hh = c["A"], c["V"], c["C"], c["O"], c["Hh"]
        gb2 = U.sum(axis=0); gW2 = Hh.T@U
        dH = U@c["W2"].T; dHp = dH*(1 - Hh*Hh)
        gb1 = dHp.sum(axis=0); gW1 = O.T@dHp
        dO = dHp@c["W1"].T
        gWo = Cc.T@dO
        dC = dO@c["Wo"].T
        gWv = X.T@(A.T@dC)
        dA = dC@V.T
        dS = A*(dA - (A*dA).sum(axis=1, keepdims=True))      # symmetric => same form
        gQ = (dS@c["K"])*scale; gK = (dS.T@c["Q"])*scale
        return pack(X.T@gQ, X.T@gK, gWv, gWo, gW1, gb1, gW2, gb2)

    def resid(t): return fwd(t) - Y_star
    def loss(t): r = resid(t); return 0.5*np.mean(r*r)
    NR = N*d
    return dict(P=P, N=NR, theta0=theta0, resid=resid, loss=loss, Jv=Jv, JTu=JTu,
                grad=lambda t: JTu(t, resid(t))/NR, label=f"ATTN d={d} h={h} N={N}")

# ───────────────────────────── the three validity checks ──────────────────────
def validate(pb, tag, rng_seed=0):
    rng = np.random.default_rng(rng_seed); P = pb["P"]
    t = pb["theta0"] + rng.normal(size=P)*0.1
    v = rng.normal(size=P); u = rng.normal(size=len(pb["resid"](t)))
    lhs = pb["Jv"](t, v) @ u; rhs = v @ pb["JTu"](t, u)
    adj = abs(lhs - rhs)/max(abs(lhs), abs(rhs), 1e-30)
    hh = 1e-6
    fd = (pb["resid"](t + hh*v) - pb["resid"](t - hh*v))/(2*hh)
    an = pb["Jv"](t, v)
    jv = np.linalg.norm(fd - an)/max(np.linalg.norm(fd), 1e-30)
    g_an = pb["grad"](t); g_fd = np.zeros(P)
    idx = rng.choice(P, size=min(P, 25), replace=False)
    for i in idx:
        e = np.zeros(P); e[i] = hh
        g_fd[i] = (pb["loss"](t+e) - pb["loss"](t-e))/(2*hh)
    gc = np.linalg.norm(g_an[idx] - g_fd[idx])/max(np.linalg.norm(g_fd[idx]), 1e-30)
    ok = adj < 1e-10 and jv < 1e-5 and gc < 1e-5
    print(f"  [{'PASS' if ok else 'FAIL'}] {tag:<22} adjoint={adj:.2e}  Jv-vs-FD={jv:.2e}  gradcheck={gc:.2e}",
          flush=True)
    return ok

def fit_exponent(Ps, Cs):
    lp = np.log(np.array(Ps, float)); lc = np.log(np.array(Cs, float))
    A = np.vstack([lp, np.ones_like(lp)]).T
    sol, *_ = np.linalg.lstsq(A, lc, rcond=None)
    pred = A @ sol
    ss_res = float(((lc - pred)**2).sum()); ss_tot = float(((lc - lc.mean())**2).sum())
    return float(sol[0]), (1 - ss_res/ss_tot if ss_tot > 0 else float("nan"))

def sweep(builder, grid, seeds, title, budget_s=None):
    print("\n" + "="*86, flush=True)
    print(title, flush=True); print("="*86, flush=True)
    print(f"{'P':>6} {'GN steps':>9} {'CG/solve':>9} {'CG/P':>7} {'seeds':>6} {'SGD?':>6} {'s':>7}", flush=True)
    print("-"*86, flush=True)
    Ps, Cs = [], []; t0 = time.time()
    for args in grid:
        if budget_s and time.time()-t0 > budget_s:
            print(f"  (time budget {budget_s}s reached — stopping sweep, reporting what is measured)", flush=True)
            break
        st_l, cg_l = [], []; sgd_any = False; w0 = time.time(); P = None
        for s in range(seeds):
            pb = builder(*args, seed=s); P = pb["P"]
            gs, cgt = run_gn(pb)
            if gs: st_l.append(gs); cg_l.append(cgt/gs)
            if s == 0 and sgd_converges(pb): sgd_any = True
        if cg_l:
            cga = st.mean(cg_l); Ps.append(P); Cs.append(cga)
            print(f"{P:>6} {st.mean(st_l):>9.1f} {cga:>9.1f} {cga/P:>7.3f} "
                  f"{len(cg_l):>3}/{seeds:<2} {str(sgd_any):>6} {time.time()-w0:>7.1f}", flush=True)
        else:
            print(f"{P:>6} {'no GN conv':>9} {'':>9} {'':>7} {'0':>3}/{seeds:<2} {str(sgd_any):>6} {time.time()-w0:>7.1f}", flush=True)
    if len(Ps) >= 3:
        e, r2 = fit_exponent(Ps, Cs)
        print("-"*86, flush=True)
        print(f"  FITTED EXPONENT: CG/solve ~ P^{e:.3f}   (log-log least squares, R2={r2:.3f}, {len(Ps)} points)", flush=True)
        print(f"  {'SUB-LINEAR — per-solve cost scales' if e < 1.0 else 'AT OR ABOVE LINEAR — advantage narrows to step-collapse'}", flush=True)
        return e, r2, Ps, Cs
    print("  (fewer than 3 points — NOT MEASURED, no exponent reported)", flush=True)
    return None, None, Ps, Cs

# ───────────────────────────────────── main ───────────────────────────────────
if __name__ == "__main__":
    print("="*86); print("TRANSFORMER-BLOCK EXPONENT — the open scaling question"); print("="*86)
    print("\nVALIDITY CHECKS (nothing is reported unless these pass)", flush=True)
    okA = validate(make_mlp(8, 0), "MLP (control model)")
    okB = validate(make_attn(4, 4, 0), "ATTENTION block")
    if not (okA and okB):
        print("\n⛔ A VALIDITY CHECK FAILED — the Jacobians are wrong, so any exponent "
              "from this harness is meaningless. NOT MEASURED."); sys.exit(1)

    eM, rM, *_ = sweep(make_mlp, [(H,) for H in [4,8,16,32,64,128,256]], 5,
                       "POSITIVE CONTROL — MLP, must reproduce the published ~P^0.34")
    if eM is None or not (0.15 < eM < 0.60):
        print(f"\n⛔ CONTROL DID NOT REPRODUCE (~0.34 expected, got {eM}). "
              f"Harness unvalidated ⇒ the attention number is NOT REPORTABLE."); sys.exit(1)
    print(f"\n  ⛑ control recovered the known exponent ({eM:.3f}); harness is validated.", flush=True)

    eA, rA, PsA, CsA = sweep(make_attn, [(d, d) for d in [2,3,4,6,8,10,12]], 3,
                             "THE QUESTION — single-head self-attention + MLP block",
                             budget_s=900)
    print("\n" + "="*86)
    print("VERDICT"); print("="*86)
    print(f"  MLP  (control, 5 seeds) : CG/solve ~ P^{eM:.3f}   R2={rM:.3f}")
    if eA is not None:
        print(f"  ATTENTION (3 seeds)     : CG/solve ~ P^{eA:.3f}   R2={rA:.3f}")
        print(f"  deep MLP (prior run)    : ~P^0.67  (3 hidden layers)")
        print()
        if eA < 1.0:
            print(f"  ⇒ SUB-LINEAR ON ATTENTION ({eA:.3f} < 1.0). The per-solve cost still scales;")
            print(f"    the step-collapse advantage is NOT eroded by attention at this range.")
        else:
            print(f"  ⇒ AT OR ABOVE LINEAR ({eA:.3f} >= 1.0). On attention the per-solve cost no longer")
            print(f"    scales sub-linearly — the advantage narrows to step-collapse alone.")
        print(f"\n  ⚠ BOUND: single head, tanh MLP, P range {min(PsA)}-{max(PsA)}, 3 seeds,")
        print(f"    realizable target, no LayerNorm / residual / multi-head / causal mask.")
        print(f"    This is the MECHANISM question, not a transformer-at-scale claim.")
    else:
        print("  ATTENTION: NOT MEASURED (insufficient converged points).")
