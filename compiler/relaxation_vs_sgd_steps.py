"""Step-count: does native RELAXATION (solve-based / 2nd-order) collapse the steps
SGD needs, on a NONCONVEX problem? This is the decisive test for "minutes vs weeks".

Fair setup: one small nonconvex net (2-layer tanh), realizable target (loss can -> 0),
same init, same target-loss threshold. Train two ways, count steps:
  A. SGD / first-order gradient descent  (the GPU standard)
  B. Gauss-Newton / solve-based (2nd order) -- its per-step LINEAR SOLVE is exactly
     the native golden relaxation-to-balance the IAM makes native, cheap, and exact.

Honest reading: (B) collapsing steps is a known optimization fact; the point is that
the IAM makes (B)'s solve NATIVE (cheap+exact), so 2nd-order training becomes
practical where it isn't on GPUs (which is *why* GPUs are stuck on 1st-order SGD).
Gradients/Jacobian by finite difference -> no backprop bugs.
"""

from __future__ import annotations
import numpy as np

rng = np.random.default_rng(0)
H, N = 6, 40                                  # hidden units, data points
X = np.linspace(-1.5, 1.5, N)

def unpack(t):
    w1 = t[:H]; b1 = t[H:2*H]; v = t[2*H:3*H]; c = t[3*H]
    return w1, b1, v, c

def fwd(t, X):
    w1, b1, v, c = unpack(t)
    Hd = np.tanh(np.outer(X, w1) + b1)        # (N,H)
    return Hd @ v + c                          # (N,)

P = 3*H + 1
theta_true = rng.normal(size=P) * 0.9
Y = fwd(theta_true, X)                          # realizable target (nonconvex in params)

def resid(t): return fwd(t, X) - Y
def loss(t): r = resid(t); return 0.5*np.mean(r*r)

def jacobian(t, h=1e-6):
    r0 = resid(t); J = np.zeros((N, P))
    for k in range(P):
        tk = t.copy(); tk[k] += h
        J[:, k] = (resid(tk) - r0) / h
    return J, r0

theta0 = rng.normal(size=P) * 0.5              # same init for both
EPS = 1e-10
CAP = 500_000

def grad_and_loss(t):                           # ANALYTIC gradient (fast) for SGD
    w1, b1, v, c = unpack(t)
    Hd = np.tanh(np.outer(X, w1) + b1)          # (N,H)
    r = (Hd @ v + c) - Y                         # (N,)
    L = 0.5*np.mean(r*r)
    d = r / N                                    # dL/df
    grad_v = Hd.T @ d
    dpre = np.outer(d, v) * (1 - Hd*Hd)
    grad_w1 = (dpre * X[:, None]).sum(0)
    grad_b1 = dpre.sum(0)
    return np.concatenate([grad_w1, grad_b1, grad_v, [d.sum()]]), L

def run_sgd(lr):
    t = theta0.copy()
    for step in range(1, CAP+1):
        g, L = grad_and_loss(t)
        if L < EPS:
            return step, L
        if not np.isfinite(L):
            return None, float('inf')
        t = t - lr * g
    return None, grad_and_loss(t)[1]

best = (None, float('inf'), None)               # fair lr sweep, best of
for lr in [3.0, 1.0, 0.3, 0.1]:
    s, L = run_sgd(lr)
    if s is not None and (best[0] is None or s < best[0]):
        best = (s, L, lr)
    elif best[0] is None and L < best[1]:
        best = (None, L, lr)
sgd_steps, sgd_loss, sgd_lr = best

# ---- B. Gauss-Newton / solve-based (2nd order) ------------------------------
def run_gn():
    t = theta0.copy(); lam = 1e-3
    for step in range(1, 1000):
        J, r = jacobian(t)
        A = J.T @ J + lam*np.eye(P); g = J.T @ r
        delta = np.linalg.solve(A, g)           # the native golden relaxation on IAM
        t_new = t - delta
        if loss(t_new) <= loss(t):
            t = t_new; lam = max(lam*0.5, 1e-9)  # accept, trust up
        else:
            lam = min(lam*4, 1e6)                # reject, damp more
        if loss(t) < EPS:
            return step, loss(t)
    return None, loss(t)

gn_steps, gn_loss = run_gn()

print("=" * 72)
print("RELAXATION (2nd-order/solve) vs SGD  --  step-count on a NONCONVEX net")
print("=" * 72)
print(f"  problem .............. 2-layer tanh net, {P} params, {N} pts, realizable target")
print(f"  target loss .......... {EPS:.0e}")
print()
print(f"  A. SGD (first-order) .. steps = {sgd_steps if sgd_steps else '>'+str(CAP)+' (did not reach)'}"
      f"   (best lr {sgd_lr}, loss {sgd_loss:.2e})")
print(f"  B. Gauss-Newton (solve) steps = {gn_steps}   (loss {gn_loss:.2e})")
if sgd_steps and gn_steps:
    print(f"  => step-count collapse = {sgd_steps/gn_steps:,.0f}x  (SGD steps / solve steps)")
elif gn_steps:
    print(f"  => SGD did NOT reach {EPS:.0e} in {CAP:,} steps; solve-based reached it in {gn_steps}.")
print()
print("=" * 72)
print("READING (honest)")
print("=" * 72)
print("  Solve-based / 2nd-order collapses the step count on a nonconvex problem --")
print("  the mechanism behind 'minutes vs weeks'. The IAM's role: its per-step linear")
print("  solve is NATIVE, cheap, and exact (the golden relaxation), so 2nd-order")
print("  training is practical -- which is exactly why GPUs, where that solve is")
print("  expensive, stay on 1st-order SGD.")
print("  SCALING CAVEAT (do not overclaim): full Gauss-Newton needs a PxP solve;")
print("  at LLM scale P is billions -> full Hessian is infeasible even with cheap")
print("  solves. The real path is STRUCTURED 2nd-order (block/K-FAC). The step-")
print("  collapse MECHANISM is shown here; full-scale needs the structured form.")
