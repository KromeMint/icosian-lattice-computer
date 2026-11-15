#!/usr/bin/env python3
# ============================================================================
# learn_denoise_nodeaware.py -- THE FIRST VALID TEST OF THE LEARNING CLAIM.
#
# Why this file exists: all four of my earlier learning tests were invalid.
#   1-2) objective `sum|z|` rewarded a constant median shift -- NOT IN the
#        coupling layer's hypothesis class (a coupling update is data-dependent
#        by construction), so the baseline won on an unreachable solution.
#     3) the "win" was against a NO-OP baseline.
#     4) the shape objective was EXACTLY permutation-invariant (L1 = 0.0 under a
#        node shuffle) -- blind to which node holds what, which is the carrier's
#        entire point.
#
# THE RULE THOSE THREE SHARE: check the loss can SEE the difference between the
# competitors before comparing them. That check is ~3 lines and catches all 3.
#
# TASK: graph denoising. clean -> (kc steps of the reference coupling) + integer
# noise -> corrupted. Model must recover clean. Node-aware by construction (the
# corruption is defined ON the adjacency graph). Not rigged: the corruption's
# exact inverse is the UN-coupling direction, which a forward-only learnable
# stack is not guaranteed to contain, so this is genuine approximation.
#
# CONTROLS (one per way I already failed):
#   C1 permutation   -- shuffle node identity in the loss; it MUST move.
#   C2 untrained     -- random-init layer, so "learned" isn't vs a no-op.
#   C3 held-out      -- disjoint train/test.
#   C4 shuffled tgt  -- train on randomized targets; model MUST FAIL.
# ============================================================================
import os, sys, random
import numpy as np

A = os.path.join("..", "silicon", "coresident", "analysis")
PHI = (1 + 5 ** 0.5) / 2

# ---------- carrier structure, derived exactly as train_depth.py does ----------
def gv(p): return p[0] + p[1] * PHI
verts = []
for line in open(os.path.join(A, "machine_init.hex")):
    t = line.split()
    if len(t) >= 8:
        L = [int(x, 16) for x in t[:8]]
        L = [x - 0x10000 if x >= 0x8000 else x for x in L]
        verts.append(L)
Q = [[(v[0], v[1]), (v[2], v[3]), (v[4], v[5]), (v[6], v[7])] for v in verts]
def ov(i, j): return round(sum(gv(Q[i][c]) * gv(Q[j][c]) for c in range(4)), 6)
nrm = ov(0, 0)
ADJ = {i: sorted(j for j in range(120) if j != i and abs(ov(i, j) - nrm * 0.809) < 1e-3)
       for i in range(120)}
C = [int(v, 16) for v in open(os.path.join("..", "silicon", "coresident",
                                           "interferometer", "rom_tick.hex")) if v.strip()]
seen, loops = [False] * 120, []
for s in range(120):
    if seen[s]: continue
    c = [s]; seen[s] = True; j = C[s]
    while j != s: c.append(j); seen[j] = True; j = C[j]
    loops.append(c)
PH = {n: p for cc in loops for p, n in enumerate(cc)}
SRC = {i for i in range(120) if PH[i] % 2 == 0}
UPD = [i for i in range(120) if i not in SRC]
SEAM = set([0, 13, 32, 55, 57, 58, 61, 62, 64, 87, 106, 119])
XN = {i: [j for j in ADJ[i] if j in SRC] for i in UPD}

assert len(UPD) == 60, len(UPD)
DEG = sorted({len(v) for v in XN.values()})
assert DEG == [7], DEG                      # cross-degree exactly 7, as measured
NK = 7
PERM = np.array(C)                           # tick: node i -> C[i]
SEAM_MASK = np.zeros(120, dtype=bool); SEAM_MASK[sorted(SEAM)] = True
UPD_IDX = np.array(UPD)
NBR = np.array([XN[i] for i in UPD])         # (60, 7)

# Fibonacci: phi^e acts on (a,b) as M=[[0,1],[1,1]]; first component of M^e (a,b)
# is F_{e-1}*a + F_e*b.  F_{-1}=1, F_0=0, F_1=1, ...
EMAX = 3                                     # capped: coefficients grow as Fibonacci
FIB = {-1: 1, 0: 0, 1: 1, 2: 1, 3: 2, 4: 3, 5: 5, 6: 8}

# ---------- the layer, vectorised ----------
def build_mats(sg, ex):
    """sg (60,7) in {-1,0,1}; ex (60,7) in 0..EMAX  ->  Wa, Wb (120,120)."""
    Wa = np.zeros((120, 120)); Wb = np.zeros((120, 120))
    for r, i in enumerate(UPD):
        for k in range(NK):
            j = NBR[r, k]; e = int(ex[r, k]); s = int(sg[r, k])
            Wa[i, j] += s * FIB[e - 1]
            Wb[i, j] += s * FIB[e]
    return Wa, Wb

def fwd_real(a, b, mats, depth):
    for d in range(depth):
        Wa, Wb = mats[d % len(mats)]
        mix = a @ Wa.T + b @ Wb.T             # zero on SRC rows by construction
        b = b + mix
        # seam is an involution: (a,b) -> (a, a-b) on the 12 seam nodes
        bb = np.where(SEAM_MASK, a - b, b)
        b = bb
        # tick
        a2 = np.empty_like(a); b2 = np.empty_like(b)
        a2[:, PERM] = a; b2[:, PERM] = b
        a, b = a2, b2
    return a, b

# ---------- the task ----------
rng = np.random.default_rng(20261102)
N_TR, N_TE, KC, DEPTH = 96, 96, 2, 3

sg_ref = np.ones((60, NK), dtype=int)
ex_ref = np.ones((60, NK), dtype=int)
REF = [build_mats(sg_ref, ex_ref)]

def make(n):
    a0 = rng.integers(-8, 9, size=(n, 120)).astype(float)
    b0 = rng.integers(-8, 9, size=(n, 120)).astype(float)
    ca, cb = fwd_real(a0.copy(), b0.copy(), REF, KC)
    ca = ca + rng.integers(-1, 2, size=(n, 120))
    cb = cb + rng.integers(-1, 2, size=(n, 120))
    return (ca, cb), (a0, b0)

(Xtr_a, Xtr_b), (Ytr_a, Ytr_b) = make(N_TR)
(Xte_a, Xte_b), (Yte_a, Yte_b) = make(N_TE)

def rmse(pa, pb, ta, tb):
    return float(np.sqrt(np.mean((pa - ta) ** 2 + (pb - tb) ** 2)))

def loss(sg, ex, X, Y, depth=DEPTH):
    mats = [build_mats(sg, ex)]
    pa, pb = fwd_real(X[0].copy(), X[1].copy(), mats, depth)
    if not np.all(np.isfinite(pa)) or np.max(np.abs(pb)) > 1e12:
        return 1e18
    return rmse(pa, pb, Y[0], Y[1])

print("=" * 74)
print("CARRIER STRUCTURE")
print(f"  updated nodes {len(UPD)} · cross-degree {DEG[0]} · seam {len(SEAM)} · tick loops {len(loops)}")
print(f"  params = {len(UPD)}x{NK} sign + exponent = {len(UPD)*NK} slots")

# ================== C1: IS THE LOSS NODE-AWARE? ==================
print("\n" + "=" * 74)
print("C1  PERMUTATION CONTROL -- the check that caught test 4")
sg0 = rng.choice([-1, 0, 1], size=(60, NK)); ex0 = rng.integers(0, EMAX + 1, size=(60, NK))
mats0 = [build_mats(sg0, ex0)]
pa, pb = fwd_real(Xte_a.copy(), Xte_b.copy(), mats0, DEPTH)
L_plain = rmse(pa, pb, Yte_a, Yte_b)
shuf = rng.permutation(120)
L_shuf = rmse(pa[:, shuf], pb[:, shuf], Yte_a, Yte_b)
print(f"  loss, node order as-is   : {L_plain:.6f}")
print(f"  loss, nodes SHUFFLED     : {L_shuf:.6f}")
print(f"  |difference|             : {abs(L_plain-L_shuf):.10f}")
NODE_AWARE = abs(L_plain - L_shuf) > 1e-6
print(f"  ⇒ NODE-AWARE: {NODE_AWARE}   (test 4's objective scored 0.0000000000 here)")
if not NODE_AWARE:
    print("  ⛔ ABORT: objective is blind to node identity. Nothing below would mean anything.")
    sys.exit(1)

# ================== BASELINES ==================
print("\n" + "=" * 74)
print("BASELINES")
L_ident = rmse(Xte_a, Xte_b, Yte_a, Yte_b)
print(f"  B0 identity (do nothing)          test RMSE {L_ident:.4f}")
L_untr = L_plain
print(f"  B1 untrained coupling (C2)        test RMSE {L_untr:.4f}")

# per-node additive offset: pred = X + c_i, c_i from the TRAIN mean residual.
ca_off = np.mean(Ytr_a - Xtr_a, axis=0); cb_off = np.mean(Ytr_b - Xtr_b, axis=0)
L_off = rmse(Xte_a + ca_off, Xte_b + cb_off, Yte_a, Yte_b)
print(f"  B2 per-node offset (120 params)   test RMSE {L_off:.4f}   <- the model that won before")

# ================== TRAIN ==================
def train(sg, ex, X, Y, steps, tag):
    best = loss(sg, ex, X, Y)
    sg, ex = sg.copy(), ex.copy()
    for t in range(steps):
        r = int(rng.integers(0, 60)); k = int(rng.integers(0, NK))
        os_, oe = sg[r, k], ex[r, k]
        bl, bs, be = best, os_, oe
        for s in (-1, 0, 1):
            for e in range(EMAX + 1):
                if s == os_ and e == oe: continue
                sg[r, k], ex[r, k] = s, e
                L = loss(sg, ex, X, Y)
                if L < bl: bl, bs, be = L, s, e
        sg[r, k], ex[r, k] = bs, be
        best = bl
        if (t + 1) % 40 == 0:
            print(f"    {tag} step {t+1:4d}  train RMSE {best:.4f}")
    return sg, ex, best

print("\n" + "=" * 74)
print("TRAIN -- coordinate descent over (sign, exponent), the hardware's own parameter space")
STEPS = int(os.environ.get("STEPS", "200"))
sg_t, ex_t, Ltr = train(sg0.copy(), ex0.copy(), (Xtr_a, Xtr_b), (Ytr_a, Ytr_b), STEPS, "real")
L_tr_final = Ltr
L_te_final = loss(sg_t, ex_t, (Xte_a, Xte_b), (Yte_a, Yte_b))
print(f"  trained coupling   train RMSE {L_tr_final:.4f}   test RMSE {L_te_final:.4f}  (C3 held-out)")

# ================== C4: SHUFFLED-TARGET CONTROL ==================
print("\n" + "=" * 74)
print("C4  SHUFFLED-TARGET CONTROL -- the model MUST FAIL to fit randomised targets")
p = rng.permutation(N_TR)
Ysh = (Ytr_a[p], Ytr_b[p])
sg_s, ex_s, Ltr_s = train(sg0.copy(), ex0.copy(), (Xtr_a, Xtr_b), Ysh, STEPS, "shuf")
pte = rng.permutation(N_TE)
L_te_s = loss(sg_s, ex_s, (Xte_a, Xte_b), (Yte_a, Yte_b))
print(f"  shuffled-target    train RMSE {Ltr_s:.4f}   test RMSE (on TRUE targets) {L_te_s:.4f}")

# ================== VERDICT ==================
print("\n" + "=" * 74)
print("SCOREBOARD -- test RMSE, lower is better")
rows = [("B0 identity / do nothing", L_ident), ("B1 untrained coupling", L_untr),
        ("B2 per-node offset", L_off), ("TRAINED coupling", L_te_final),
        ("C4 shuffled-target coupling", L_te_s)]
for nm, v in sorted(rows, key=lambda r: r[1]):
    print(f"  {v:14.4f}   {nm}")
print("\nCONTROLS")
print(f"  C1 loss is node-aware                 : {NODE_AWARE}")
print(f"  C2 trained beats UNTRAINED            : {L_te_final < L_untr}  ({L_untr:.4f} -> {L_te_final:.4f})")
print(f"  C3 held-out, train/test disjoint      : True  (train {L_tr_final:.4f} / test {L_te_final:.4f})")
print(f"  C4 shuffled targets did NOT generalise: {L_te_s > L_te_final}  ({L_te_s:.4f} vs {L_te_final:.4f})")
print(f"  vs per-node offset                    : {'COUPLING WINS' if L_te_final < L_off else 'OFFSET WINS'}")
ok = NODE_AWARE and (L_te_final < L_untr) and (L_te_s > L_te_final)
print(f"\n⇒ VALID TEST: {NODE_AWARE}    ⇒ LEARNING DEMONSTRATED: {ok}")
