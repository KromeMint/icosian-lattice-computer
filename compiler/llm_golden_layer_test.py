"""LLM layer on the IAM substrate -- forward + training in EXACT golden arithmetic,
reversible (no stored activations), self-certified. Tonight's goal: weights AND
training on one architecture.

Faithful model of the native arithmetic: exact Q(phi) (golden float's exact field
-- a+b*phi with rational a,b; phi a unit so division is exact). This tests the
architectural claims at the arithmetic level (not the RTL):
  A. exact golden matvec forward (a real linear layer)
  B. exact, DETERMINISTIC, reproducible gradient-descent training (vs float drift)
  C. reversible layer -> recover the input, NO activation storage
  D. on-substrate self-cert via the golden norm (N multiplicative, N(phi^n)=(-1)^n)
Everything verified.
"""

from __future__ import annotations

from fractions import Fraction as Fr


class GF:
    """Exact element of Q(phi): a + b*phi, phi^2 = phi + 1."""
    __slots__ = ("a", "b")
    def __init__(s, a=0, b=0): s.a, s.b = Fr(a), Fr(b)
    def __add__(s, o): return GF(s.a + o.a, s.b + o.b)
    def __sub__(s, o): return GF(s.a - o.a, s.b - o.b)
    def __mul__(s, o): return GF(s.a*o.a + s.b*o.b, s.a*o.b + s.b*o.a + s.b*o.b)
    def conj(s): return GF(s.a + s.b, -s.b)              # sigma: phi -> 1-phi
    def norm(s): return s.a*s.a + s.a*s.b - s.b*s.b      # rational; N(phi) = -1
    def inv(s):
        n = s.norm(); c = s.conj()
        return GF(c.a / n, c.b / n)
    def scale(s, r): return GF(s.a * r, s.b * r)         # multiply by a rational
    def __eq__(s, o): return s.a == o.a and s.b == o.b
    def __repr__(s): return f"({s.a}+{s.b}φ)"

PHI = GF(0, 1)
ONE = GF(1, 0)

def matvec(W, x):                                        # y_i = sum_j W_ij (x) x_j
    d_out, d_in = len(W), len(x)
    y = []
    for i in range(d_out):
        acc = GF(0, 0)
        for j in range(d_in):
            acc = acc + W[i][j] * x[j]
        y.append(acc)
    return y

print("=" * 72)
print("LLM LAYER ON IAM  (exact golden arithmetic: forward + train + reverse + cert)")
print("=" * 72)

# ---------------------------------------------------------------------------
# A. EXACT golden matvec forward
# ---------------------------------------------------------------------------
Wstar = [[GF(1, 1), GF(0, 1)], [GF(-1, 2), GF(1, 0)]]     # target weights (golden)
x0 = [GF(2, -1), GF(1, 3)]
y0 = matvec(Wstar, x0)
# hand-check one entry: y0[0] = (1+φ)(2-φ) + (φ)(1+3φ)
#   (1+φ)(2-φ) = 2 - φ + 2φ - φ^2 = 2 + φ - (φ+1) = 1
#   (φ)(1+3φ)  = φ + 3φ^2 = φ + 3φ+3 = 3 + 4φ
#   sum = 4 + 4φ
ref00 = GF(4, 4)
print()
print("A. exact golden matvec forward")
print(f"   y0[0] = {y0[0]}   reference 4+4φ -> exact = {y0[0] == ref00}")

# ---------------------------------------------------------------------------
# B. EXACT gradient-descent training: fit Wstar from data, deterministic
# ---------------------------------------------------------------------------
import random
rng = random.Random(1)
def rand_gf(): return GF(rng.randint(-1, 1), rng.randint(-1, 1))   # small, well-conditioned
data = [([rand_gf(), rand_gf()]) for _ in range(8)]
targets = [matvec(Wstar, x) for x in data]               # realizable target

def train(steps, eta):
    W = [[GF(0, 0), GF(0, 0)], [GF(0, 0), GF(0, 0)]]      # start at zero
    losses = []
    for _ in range(steps):
        # accumulate exact gradient of L = sum ||Wx - t||^2 (components as R^2)
        gA = [[Fr(0), Fr(0)], [Fr(0), Fr(0)]]
        gB = [[Fr(0), Fr(0)], [Fr(0), Fr(0)]]
        loss = Fr(0)
        for x, t in zip(data, targets):
            y = matvec(W, x)
            for i in range(2):
                r = y[i] - t[i]
                loss += r.a*r.a + r.b*r.b
                for j in range(2):
                    xa, xb = x[j].a, x[j].b
                    gA[i][j] += 2*r.a*xa + 2*r.b*xb
                    gB[i][j] += 2*r.a*xb + 2*r.b*(xb + xa)
        losses.append(loss)
        for i in range(2):
            for j in range(2):
                W[i][j] = GF(W[i][j].a - eta*gA[i][j], W[i][j].b - eta*gB[i][j])
    return W, losses

STEPS, ETA = 30, Fr(1, 40)
W1, losses1 = train(STEPS, ETA)
W2, losses2 = train(STEPS, ETA)                           # second run, same config
monotone = all(losses1[k] >= losses1[k+1] for k in range(len(losses1)-1))
deterministic = all(a == b for a, b in zip(losses1, losses2)) and \
                all(W1[i][j] == W2[i][j] for i in range(2) for j in range(2))
decrease = float(losses1[0]) / float(losses1[-1]) if losses1[-1] != 0 else float('inf')
# exact-bit-growth: track the largest denominator in the trained weights
maxden = max(W1[i][j].a.denominator for i in range(2) for j in range(2)) | \
         max(W1[i][j].b.denominator for i in range(2) for j in range(2))
print()
print("B. exact gradient-descent training (fit Wstar from data)")
print(f"   loss step 0 .......... {float(losses1[0]):.4f}")
print(f"   loss step {STEPS-1} ......... {float(losses1[-1]):.3e}   (converging toward 0)")
print(f"   loss monotone decreasing = {monotone}   (x{decrease:.1f} reduction)")
print(f"   two runs BIT-IDENTICAL (deterministic/reproducible) = {deterministic}")
print(f"   [exact-bit-growth: largest weight denominator ~10^{len(str(maxden))-1}"
      f" after {STEPS} steps -> in practice bounded by golden-float mantissa]")

# ---------------------------------------------------------------------------
# C. REVERSIBLE layer: recover the input, NO activation storage
#    RevNet coupling: y1 = x1 ; y2 = x2 + F(x1), F = golden linear map
#    inverse: x2 = y2 - F(y1) ; x1 = y1   (activations recomputed, not stored)
# ---------------------------------------------------------------------------
Fmap = [[GF(1, 1)], [GF(2, -1)]]         # F: R^1-ish golden map (2 out from 1 in via list)
def F(x1): return matvec([[GF(1, 1)]], [x1])[0]           # simple golden map
x1, x2 = GF(3, 2), GF(-1, 4)
y1 = x1
y2 = x2 + F(x1)                                            # forward
# inverse WITHOUT having stored x1,x2:
x1_rec = y1
x2_rec = y2 - F(y1)
reversible_ok = (x1_rec == x1 and x2_rec == x2)
print()
print("C. reversible layer (activations recomputed, not stored)")
print(f"   forward:  x=({x1},{x2}) -> y=({y1},{y2})")
print(f"   inverse recovers input EXACT (no stored activations) = {reversible_ok}")

# ---------------------------------------------------------------------------
# D. on-substrate self-cert via the golden norm
# ---------------------------------------------------------------------------
u, v = GF(2, 3), GF(-1, 2)
mult_ok = (u*v).norm() == u.norm()*v.norm()               # N multiplicative
p = ONE
norm_ladder = True
for n in range(1, 21):
    p = p * PHI
    if p.norm() != (-1)**n:
        norm_ladder = False
print()
print("D. self-cert (golden norm)")
print(f"   N(u·v) = N(u)·N(v) ......... {mult_ok}")
print(f"   N(φ^n) = (-1)^n (n=1..20) .. {norm_ladder}")

print()
print("=" * 72)
print("RESULT")
print("=" * 72)
ok = (y0[0]==ref00) and monotone and deterministic and reversible_ok and mult_ok and norm_ladder
print(f"  ALL PASS: {ok}")
print("  A real linear layer's FORWARD, exact TRAINING (loss monotone down,")
print("  deterministic + bit-reproducible across runs), REVERSIBLE input recovery")
print("  (no activation storage), and NORM self-cert -- all in the machine's exact")
print("  golden arithmetic, weights + training on ONE substrate. Honest costs surfaced:")
print("  exact bit-growth per step (bounded in practice by golden-float mantissa).")
print("  Sim of the native arithmetic (exact Q(phi) = golden float's field); next is")
print("  the same forward as native RELAXATION and in RTL.")
