#!/usr/bin/env python3
# ============================================================================
# learn_sysid.py -- CAN THE COUPLING LAYER BE FITTED AT ALL? (system ID)
#
# Five earlier attempts were invalid. The fifth (learn_denoise_nodeaware.py) had
# a VALID node-aware objective -- C1 fired, 0.127 -- but failed C4: a model
# trained on SHUFFLED targets scored BETTER on true targets (390.09) than the
# model trained on real ones (469.90). Diagnosis: A FRAME ERROR, mine.
#   every coupling step applies the tick. corruption KC=2 -> frame C^2.
#   model DEPTH=3 -> prediction at frame C^5. target `clean` at frame C^0.
#   no weight setting can correct a frame offset -- the tick is not a parameter.
#   and with all signs 0 the model STILL ticks+seams, so it cannot express the
#   identity and could not compete with "do nothing" (42.13) even in principle.
#
# SO ASK THE PRIOR QUESTION. Target = ONE step of the SAME architecture with
# known reference weights. Frames match exactly by construction (both are one
# step from the same input). A global optimum of 0 EXISTS at W = W_ref, so:
#   - failure to reach ~0 is a fact about the OPTIMISER, not the objective
#   - and I can check the answer PARAMETER-WISE, not just by loss
# That is system identification, and it is the first thing that has to work.
#
# CONTROLS:
#   C1 permutation      -- shuffle node identity in the loss; MUST move
#   C2 untrained        -- random-init baseline, not a no-op
#   C3 held-out         -- disjoint train/test
#   C4 shuffled target  -- randomised targets MUST NOT fit
#   C5 param recovery   -- does learned W equal W_ref? (loss can be fooled; this cannot)
#   C6 decoupling       -- perturb node i, assert ONLY its tick-image changes
# ============================================================================
import os, sys
import numpy as np

A = os.path.join("..", "silicon", "coresident", "analysis")
PHI = (1 + 5 ** 0.5) / 2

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
assert len(UPD) == 60 and sorted({len(v) for v in XN.values()}) == [7]

NK = 7
PERM = np.array(C)
SEAM_MASK = np.zeros(120, dtype=bool); SEAM_MASK[sorted(SEAM)] = True
NBR = np.array([XN[i] for i in UPD])
EMAX = 3
FIB = {-1: 1, 0: 0, 1: 1, 2: 1, 3: 2, 4: 3, 5: 5, 6: 8}
ROW = {i: r for r, i in enumerate(UPD)}

def build_mats(sg, ex):
    Wa = np.zeros((120, 120)); Wb = np.zeros((120, 120))
    for r, i in enumerate(UPD):
        for k in range(NK):
            j = NBR[r, k]; e = int(ex[r, k]); s = int(sg[r, k])
            Wa[i, j] += s * FIB[e - 1]
            Wb[i, j] += s * FIB[e]
    return Wa, Wb

def step(a, b, Wa, Wb):
    mix = a @ Wa.T + b @ Wb.T
    b = b + mix
    b = np.where(SEAM_MASK, a - b, b)
    a2 = np.empty_like(a); b2 = np.empty_like(b)
    a2[:, PERM] = a; b2[:, PERM] = b
    return a2, b2

def run(a, b, Wa, Wb, depth):
    for _ in range(depth):
        a, b = step(a, b, Wa, Wb)
    return a, b

rng = np.random.default_rng(20261102)
N_TR, N_TE, DEPTH = 128, 128, 1

# ---- the reference system to be identified ----
sg_ref = rng.choice([-1, 1], size=(60, NK))
ex_ref = rng.integers(0, EMAX + 1, size=(60, NK))
Wa_ref, Wb_ref = build_mats(sg_ref, ex_ref)

def make(n):
    a0 = rng.integers(-8, 9, size=(n, 120)).astype(float)
    b0 = rng.integers(-8, 9, size=(n, 120)).astype(float)
    ta, tb = run(a0.copy(), b0.copy(), Wa_ref, Wb_ref, DEPTH)
    return (a0, b0), (ta, tb)

Xtr, Ytr = make(N_TR)
Xte, Yte = make(N_TE)

def rmse(pa, pb, ta, tb):
    return float(np.sqrt(np.mean((pa - ta) ** 2 + (pb - tb) ** 2)))

def loss(sg, ex, X, Y):
    Wa, Wb = build_mats(sg, ex)
    pa, pb = run(X[0].copy(), X[1].copy(), Wa, Wb, DEPTH)
    if not np.all(np.isfinite(pb)): return 1e18
    return rmse(pa, pb, Y[0], Y[1])

print("=" * 76)
print("SYSTEM IDENTIFICATION -- recover known coupling weights from data")
print(f"  updated nodes {len(UPD)} · cross-degree {NK} · params {len(UPD)*NK} slots"
      f" · depth {DEPTH} · exponent range 0..{EMAX}")
print(f"  a global optimum of EXACTLY 0 exists at W = W_ref, by construction")

# ============ C6: DOES THE PARAMETER SPACE DECOUPLE PER NODE? ============
print("\n" + "=" * 76)
print("C6  DECOUPLING -- perturb one node's weights, see what moves")
sg_p, ex_p = sg_ref.copy(), ex_ref.copy()
tgt_node = UPD[17]
sg_p[ROW[tgt_node], :] *= -1
Wa_p, Wb_p = build_mats(sg_p, ex_p)
pa0, pb0 = run(Xte[0].copy(), Xte[1].copy(), Wa_ref, Wb_ref, DEPTH)
pa1, pb1 = run(Xte[0].copy(), Xte[1].copy(), Wa_p, Wb_p, DEPTH)
changed = np.where(np.any((pa0 != pa1) | (pb0 != pb1), axis=0))[0]
print(f"  perturbed node {tgt_node} (one of 60 updated); its tick-image is C[{tgt_node}]={C[tgt_node]}")
print(f"  output nodes changed: {len(changed)} -> {list(changed)}")
DECOUPLED = (len(changed) == 1 and changed[0] == C[tgt_node])
print(f"  ⇒ DECOUPLED: {DECOUPLED}")
if DECOUPLED:
    print("    ⇒ learning is 60 INDEPENDENT 7-slot problems, not one 420-dim problem.")

# ============ C1: NODE-AWARE? ============
print("\n" + "=" * 76)
print("C1  PERMUTATION CONTROL")
sg0 = rng.choice([-1, 0, 1], size=(60, NK)); ex0 = rng.integers(0, EMAX + 1, size=(60, NK))
Wa0, Wb0 = build_mats(sg0, ex0)
pa, pb = run(Xte[0].copy(), Xte[1].copy(), Wa0, Wb0, DEPTH)
L_plain = rmse(pa, pb, Yte[0], Yte[1])
shuf = rng.permutation(120)
L_shuf = rmse(pa[:, shuf], pb[:, shuf], Yte[0], Yte[1])
print(f"  as-is {L_plain:.6f} · shuffled {L_shuf:.6f} · |diff| {abs(L_plain-L_shuf):.10f}")
NODE_AWARE = abs(L_plain - L_shuf) > 1e-6
print(f"  ⇒ NODE-AWARE: {NODE_AWARE}")
if not NODE_AWARE:
    print("  ⛔ ABORT"); sys.exit(1)

# ============ BASELINES ============
print("\n" + "=" * 76)
print("BASELINES (test RMSE)")
L_untr = L_plain
print(f"  B1 untrained coupling (C2)      {L_untr:12.4f}")
ca = np.mean(Ytr[0] - Xtr[0], axis=0); cb = np.mean(Ytr[1] - Xtr[1], axis=0)
L_off = rmse(Xte[0] + ca, Xte[1] + cb, Yte[0], Yte[1])
print(f"  B2 per-node offset (120 params) {L_off:12.4f}")
L_zero = loss(np.zeros((60, NK), int), np.zeros((60, NK), int), Xte, Yte)
print(f"  B3 all-signs-zero (no mixing)   {L_zero:12.4f}")

# ============ TRAIN: exact per-node coordinate descent ============
def train(X, Y, sweeps, tag):
    """exploits C6: optimise each updated node's 7 slots against ITS OWN output."""
    sg = np.zeros((60, NK), dtype=int); ex = np.zeros((60, NK), dtype=int)
    for s in range(sweeps):
        for r in range(60):
            best = loss_node(sg, ex, X, Y, r)
            for k in range(NK):
                os_, oe = sg[r, k], ex[r, k]
                bs, be, bl = os_, oe, best
                for sgn in (-1, 0, 1):
                    for e in range(EMAX + 1):
                        sg[r, k], ex[r, k] = sgn, e
                        L = loss_node(sg, ex, X, Y, r)
                        if L < bl: bl, bs, be = L, sgn, e
                sg[r, k], ex[r, k] = bs, be
                best = bl
        tot = loss(sg, ex, X, Y)
        print(f"    {tag} sweep {s+1}  train RMSE {tot:.6f}")
    return sg, ex

def loss_node(sg, ex, X, Y, r):
    """loss contributed by updated node UPD[r] alone -- valid because C6 holds."""
    i = UPD[r]; o = C[i]
    acc = np.zeros(X[0].shape[0])
    for k in range(NK):
        j = NBR[r, k]; e = int(ex[r, k]); s = int(sg[r, k])
        acc += s * (FIB[e - 1] * X[0][:, j] + FIB[e] * X[1][:, j])
    bi = X[1][:, i] + acc
    if SEAM_MASK[i]: bi = X[0][:, i] - bi
    return float(np.mean((bi - Y[1][:, o]) ** 2))

print("\n" + "=" * 76)
print("TRAIN -- per-node exact coordinate descent over (sign, exponent)")
SW = int(os.environ.get("SWEEPS", "3"))
sg_t, ex_t = train(Xtr, Ytr, SW, "real")
L_tr = loss(sg_t, ex_t, Xtr, Ytr); L_te = loss(sg_t, ex_t, Xte, Yte)
print(f"  trained   train {L_tr:.6f}   test {L_te:.6f}   (C3 held-out)")

# ============ C5: PARAMETER RECOVERY ============
print("\n" + "=" * 76)
print("C5  PARAMETER RECOVERY -- loss can be fooled, this cannot")
wa_t, wb_t = build_mats(sg_t, ex_t)
eff_t = np.stack([wa_t, wb_t]); eff_r = np.stack([Wa_ref, Wb_ref])
exact = int(np.sum(eff_t == eff_r)); tot = eff_t.size
slot_match = int(np.sum((sg_t == sg_ref) & (ex_t == ex_ref)))
print(f"  effective matrix entries identical : {exact}/{tot}  ({100*exact/tot:.4f}%)")
print(f"  (sign,exponent) slots identical    : {slot_match}/{60*NK}  ({100*slot_match/(60*NK):.2f}%)")
print(f"  max |W_learned - W_ref|            : {np.max(np.abs(eff_t-eff_r)):.4f}")
RECOVERED = np.array_equal(eff_t, eff_r)
print(f"  ⇒ EXACT RECOVERY of the effective operator: {RECOVERED}")

# ============ C4: SHUFFLED TARGETS ============
print("\n" + "=" * 76)
print("C4  SHUFFLED-TARGET CONTROL -- MUST NOT fit")
p = rng.permutation(N_TR)
Ysh = (Ytr[0][p], Ytr[1][p])
sg_s, ex_s = train(Xtr, Ysh, SW, "shuf")
L_s_tr = loss(sg_s, ex_s, Xtr, Ysh)
L_s_te = loss(sg_s, ex_s, Xte, Yte)
print(f"  shuffled  train(on shuffled) {L_s_tr:.4f}   test(on TRUE) {L_s_te:.4f}")

# ============ VERDICT ============
print("\n" + "=" * 76)
print("SCOREBOARD -- test RMSE, lower better")
for nm, v in sorted([("B1 untrained coupling", L_untr), ("B2 per-node offset", L_off),
                     ("B3 no mixing", L_zero), ("TRAINED coupling", L_te),
                     ("C4 shuffled-target", L_s_te)], key=lambda r: r[1]):
    print(f"  {v:14.6f}   {nm}")
print("\nCONTROLS")
print(f"  C1 node-aware objective            : {NODE_AWARE}")
print(f"  C2 trained beats untrained         : {L_te < L_untr}   ({L_untr:.4f} -> {L_te:.6f})")
print(f"  C3 held-out generalises            : {abs(L_te-L_tr) < max(1e-6, 0.05*max(L_tr,1e-9))}"
      f"   (train {L_tr:.6f} / test {L_te:.6f})")
print(f"  C4 shuffled targets did NOT fit    : {L_s_te > L_te}   ({L_s_te:.4f} vs {L_te:.6f})")
print(f"  C5 parameters recovered exactly    : {RECOVERED}")
print(f"  C6 per-node decoupling             : {DECOUPLED}")
valid = NODE_AWARE and DECOUPLED
ok = valid and (L_te < L_untr) and (L_s_te > L_te) and RECOVERED
print(f"\n⇒ VALID TEST: {valid}   ⇒ FITTING DEMONSTRATED: {ok}")
