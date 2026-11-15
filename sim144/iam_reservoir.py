#!/usr/bin/env python3
"""
iam_reservoir.py -- the AI primitive the 216 engine ALREADY IS.

THE ARGUMENT, and it follows from what is measured rather than from preference:

  The tick is a PERMUTATION. A permutation matrix is ORTHOGONAL. So the engine's state
  update h -> P h is a norm-preserving linear recurrence, exactly the property
  state-space / recurrent models fight for (no vanishing or exploding gradient). And
  P^30 = I, so the memory horizon is EXACTLY 30 ticks -- a hard bound, not a decay.

  But A = P is FIXED BY GEOMETRY. It is not learnable. ⛔ That is a real expressivity
  limit and it must be stated first: this is not a trained SSM. It is a RESERVOIR --
  fixed recurrence, trained linear readout. Echo State Networks are precisely that, and
  they are a real published architecture, not a consolation prize.

WHAT THIS SCRIPT MEASURES, against controls, on the ACTUAL netlist permutation:
  1. norm preservation, exactly, vs a float dense recurrence         [the orthogonality claim]
  2. MEMORY CAPACITY -- how many past inputs a linear readout recovers [the reservoir metric]
  3. controls: random orthogonal, random Gaussian, and a DEAD identity recurrence
  4. the exact-periodicity consequence: capacity must collapse past lag 30

⛔ The dead control matters most: if an identity recurrence scores the same, the
   permutation is contributing nothing and the whole claim is vacuous.
"""
import re, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
NB, NPL, NNODE = 7, 6, 120

# ---------------------------------------------------- the real permutation, from the RTL
src  = open(os.path.join(HERE, "scaled_perm_coupled_rd.sv")).read()
body = src[src.index("ns='0;"):src.index("always_ff @(posedge clk)")]
local, cross = [], []
for line in body.splitlines():
    m = re.search(r"ns\[\(\(\(p\+1\)%NP\)\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m: cross.append((int(m.group(2)), int(m.group(1)))); continue
    m = re.search(r"ns\[\(p\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m: local.append((int(m.group(2)), int(m.group(1))))
assert len(local) + len(cross) == 120

N = NPL * NNODE                      # one cell = 720 nodes
perm = [-1] * N
for pl in range(NPL):
    for s, d in local: perm[pl*NNODE+s] = pl*NNODE+d
    for s, d in cross: perm[pl*NNODE+s] = ((pl+1) % NPL)*NNODE+d
assert sorted(perm) == list(range(N))

P = np.zeros((N, N))
for i, j in enumerate(perm): P[j, i] = 1.0

print("=" * 78)
print("1. ORTHOGONALITY AND PERIOD -- the two properties the geometry hands us free")
print("=" * 78)
orth = np.abs(P @ P.T - np.eye(N)).max()
Pk = np.eye(N); order = None
for k in range(1, 61):
    Pk = P @ Pk
    if np.abs(Pk - np.eye(N)).max() < 1e-12: order = k; break
P15 = np.linalg.matrix_power(P, 15)
fold_free = not np.any(np.abs(np.diag(P15) - 1.0) < 1e-12)
print(f"  ||P P^T - I||_inf            {orth:.2e}   (orthogonal: exactly, it is a permutation)")
print(f"  order of P                   {order}        (want 30)")
print(f"  P^15 has no fixed point      {fold_free}      (the free involution / antipode)")
print(f"  singular values              min {np.linalg.svd(P, compute_uv=False).min():.6f} "
      f"max {np.linalg.svd(P, compute_uv=False).max():.6f}   (all 1 => perfectly conditioned)")

print()
print("=" * 78)
print("2. NORM DRIFT over 10,000 steps -- permutation vs a float dense recurrence")
print("=" * 78)
rng = np.random.default_rng(0)
h0 = rng.normal(size=N)
def drift(M, steps=10000):
    h = h0.copy(); n0 = np.linalg.norm(h)
    for _ in range(steps): h = M @ h
    return abs(np.linalg.norm(h) - n0) / n0
# a random orthogonal control and a scaled-Gaussian control
Q, _ = np.linalg.qr(rng.normal(size=(N, N)))
G = rng.normal(size=(N, N)) / np.sqrt(N)
G = G / np.abs(np.linalg.eigvals(G)).max() * 0.99      # spectral radius 0.99, the usual ESN choice
print(f"  engine permutation P         relative norm drift {drift(P):.3e}")
print(f"  random orthogonal Q          relative norm drift {drift(Q):.3e}")
print(f"  Gaussian, rho=0.99           relative norm drift {drift(G, 2000):.3e}  (2,000 steps)")

print()
print("=" * 78)
print("3. MEMORY CAPACITY -- how many past inputs a LINEAR readout recovers")
print("=" * 78)
print("  task: drive the reservoir with i.i.d. u_t, then for each lag k fit a linear")
print("        readout of h_t to predict u_{t-k}. MC_k = R^2. Total MC = sum_k MC_k.")
print("        This is the standard Jaeger memory-capacity measure.")

def memory_capacity(M, max_lag=45, T=12000, washout=300, seed=1, n_in=None, ridge=1e-6):
    """⛔ HELD-OUT R^2. The first version fitted and scored on the SAME samples, and with
    721 regressors that reads back ~1.000 at every lag -- overfitting, not memory. The
    Gaussian control's flat 1.000 out to lag 45 is what exposed it. Now: fit on the first
    half, score on the second, with a small ridge for conditioning."""
    r = np.random.default_rng(seed)
    u = r.uniform(-1, 1, size=T + max_lag + washout)
    win = r.normal(size=M.shape[0]) if n_in is None else n_in
    h = np.zeros(M.shape[0]); H = []
    for t in range(T + washout):
        h = M @ h + win * u[t]
        if t >= washout: H.append(h.copy())
    H = np.array(H)
    H = np.hstack([H, np.ones((len(H), 1))])
    half = len(H) // 2
    mcs = []
    for k in range(1, max_lag + 1):
        y = u[washout - k: washout - k + len(H)]
        Htr, ytr = H[:half], y[:half]
        Hte, yte = H[half:], y[half:]
        A = Htr.T @ Htr + ridge * np.eye(Htr.shape[1])
        sol = np.linalg.solve(A, Htr.T @ ytr)
        pred = Hte @ sol
        ss_res = ((yte - pred) ** 2).sum(); ss_tot = ((yte - yte.mean()) ** 2).sum()
        mcs.append(max(0.0, 1 - ss_res / ss_tot))
    return np.array(mcs)

win = np.random.default_rng(5).normal(size=N)
mc_P  = memory_capacity(P, n_in=win)
mc_Q  = memory_capacity(Q, n_in=win)
mc_G  = memory_capacity(G, n_in=win)
mc_I  = memory_capacity(np.eye(N), n_in=win)          # ⛔ DEAD CONTROL

print()
print(f"  {'lag':>4} {'engine P':>10} {'rand orth':>10} {'Gaussian':>10} {'IDENTITY':>10}")
for k in [1, 2, 5, 10, 15, 20, 25, 29, 30, 31, 35, 40, 45]:
    print(f"  {k:>4} {mc_P[k-1]:>10.3f} {mc_Q[k-1]:>10.3f} {mc_G[k-1]:>10.3f} {mc_I[k-1]:>10.3f}")
print()
print(f"  TOTAL MC (sum over lags 1..45)")
print(f"    engine permutation P   {mc_P.sum():8.2f}")
print(f"    random orthogonal Q    {mc_Q.sum():8.2f}")
print(f"    Gaussian rho=0.99      {mc_G.sum():8.2f}")
print(f"    IDENTITY (dead ctrl)   {mc_I.sum():8.2f}   <- if this matches P, the claim is vacuous")

print()
print("=" * 78)
print("4. DOES CAPACITY COLLAPSE PAST THE PERIOD? (the exact-horizon prediction)")
print("=" * 78)
pre  = mc_P[:30].mean()
post = mc_P[30:].mean()
print(f"  mean MC, lags  1..30   {pre:.3f}")
print(f"  mean MC, lags 31..45   {post:.3f}")
print(f"  ratio                  {post/pre if pre else float('nan'):.3f}")
print()
if post < 0.5 * pre:
    print("  ⇒ CONFIRMED: capacity falls off past lag 30. P^30 = I means the state at t")
    print("    equals the state at t-30, so lag-30+ information is ALIASED, not retained.")
    print("    The horizon is EXACT and it is the order of the tick.")
else:
    print("  ⇒ NOT CONFIRMED at this sample size. Do not claim an exact horizon.")

print()
print("=" * 78)
print("HONEST LIMITS -- read these before quoting anything above")
print("=" * 78)
print("""  1. A = P is FIXED BY GEOMETRY and NOT LEARNABLE. Only the input map and the readout
     can be trained. This is a reservoir / echo-state architecture, not a trained SSM.
  2. P is a PERMUTATION, so the reservoir is a set of disjoint delay lines (its cycles).
     That is a weak nonlinear mixer -- no nonlinearity at all, in fact. Real ESNs apply
     tanh. The engine has NO nonlinearity and NO multiplier.
  3. Memory horizon 30 is a HARD CEILING, not a decay. Tasks needing longer context
     cannot be served by one cell. 36 cells give 36 parallel horizon-30 reservoirs.
  4. This measures the ARITHMETIC-LEVEL behaviour in float on a CPU. It is NOT an RTL
     result and NOT a silicon result. The permutation is the real one; nothing else is.""")
