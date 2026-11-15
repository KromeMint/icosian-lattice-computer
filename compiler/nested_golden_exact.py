"""Nested memory in REAL Z[phi] -- replaces nested_minimal.py's stand-in arithmetic.

nested_minimal.py used  shell_map(v,s) = v ^ (s*0x9E3779B1)   -- 0x9E3779B1 is 2^32/phi, so
golden-DERIVED, but it is a XOR hash: it is reversible for ANY s and can never overflow, which
silently hid the real bound. Child relocation was an integer `+`.

Here both are framework arithmetic, integers only, no Fraction and no float:
  a value is (a,b) meaning a + b*phi in Z[phi].
  x phi      : (a,b) -> (b, a+b)        1 add        <- the radial/shell hop
  / phi      : (a,b) -> (b-a, a)        1 subtract   <- its exact inverse
  seam sigma.phi^2 : (a,b) -> (a, a-b)  1 subtract   <- golden_seam, an involution
A shell address s is multiplication by phi^s. Nesting composes shell maps, so the question
this file settles is whether the scale EXPONENTS ADD -- and therefore whether reach is really
(N * N_s * P)^d or is bounded by a budget on the sum.
"""
import os

ROM = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "silicon", "coresident", "interferometer")

def load_perm(name):
    with open(os.path.join(ROM, name)) as fh:
        v = [int(x, 16) for x in fh if x.strip()]
    assert sorted(v) == list(range(120)), f"{name} is not a permutation"
    return v

TICK = load_perm("rom_tick.hex")
N, PHASES = 120, 30
TP = [list(range(N))]
for _ in range(PHASES - 1):
    TP.append([TICK[i] for i in TP[-1]])
WHERE = [{node: j for j, node in enumerate(TP[p])} for p in range(PHASES)]  # O(1), not .index()

# ---- Z[phi], integers only -------------------------------------------------
def mul_phi(v):   a, b = v; return (b, a + b)
def div_phi(v):   a, b = v; return (b - a, a)
def seam(v):      a, b = v; return (a, a - b)
def phi_pow(v, s):
    for _ in range(s): v = mul_phi(v)
    return v
def phi_pow_inv(v, s):
    for _ in range(s): v = div_phi(v)
    return v

def fits(v, W):
    lim = 1 << (W - 1)
    return all(-lim <= c < lim for c in v)

def Ns(W):
    F = [0, 1]
    while F[-1] < (1 << (W - 1)): F.append(F[-1] + F[-2])
    return max(k for k in range(len(F)) if F[k] < (1 << (W - 1))) + 1

print("=" * 74)
print("NESTED MEMORY IN REAL Z[phi] -- integers only, no Fraction, no float")
print("=" * 74)

# ---- controls FIRST: is the arithmetic actually exact and reversible? ------
import random
rng = random.Random(5)
probe = [(rng.randrange(-50, 50), rng.randrange(-50, 50)) for _ in range(4000)]
rt = sum(1 for v in probe if phi_pow_inv(phi_pow(v, 7), 7) == v)
sm = sum(1 for v in probe if seam(seam(v)) == v)
print(f"  CONTROL  x phi^7 then / phi^7 round-trips exact : {rt}/{len(probe)}")
print(f"  CONTROL  seam is an involution (T^2 = I)        : {sm}/{len(probe)}")
bad = sum(1 for v in probe if mul_phi(v) == v)
print(f"  CONTROL  x phi is not the identity (should be ~0): {bad}/{len(probe)}")

# ---- the base layer: 120 words, each a Z[phi] pair -------------------------
base = [(rng.randrange(-1000, 1000), rng.randrange(-1000, 1000)) for _ in range(N)]
print(f"\n  physical words held = {N}  (one Z[phi] pair per node; the ONLY storage)")

def cell(node, s, p):
    return phi_pow(base[WHERE[p][node]], s)
def recover(node, s, p):
    return phi_pow_inv(cell(node, s, p), s)

# ---- where does the shell ladder actually stop, at each width? -------------
print(f"\n  {'W':>4} {'N_s (Fibonacci)':>16} {'max s all 120 words fit':>26}")
for W in (16, 32, 64):
    smax = -1
    for s in range(0, 200):
        if all(fits(phi_pow(b, s), W) for b in base): smax = s
        else: break
    print(f"  {W:>4} {Ns(W):>16} {smax:>26}")

# ---- recovery and isolation, inside and OUTSIDE the width bound ------------
W = 32
print(f"\n  at W={W} (N_s={Ns(W)}): recovery + isolation, sampled")
rng2 = random.Random(11)
for lo, hi, tag in ((0, 20, "s in [0,20)  well inside"), (Ns(W) - 2, Ns(W) + 8, f"s spanning N_s={Ns(W)}")):
    samp = list({(rng2.randrange(N), rng2.randrange(lo, hi), rng2.randrange(PHASES)) for _ in range(6000)})
    exact = sum(1 for (n, s, p) in samp if recover(n, s, p) == base[WHERE[p][n]])
    inW   = sum(1 for (n, s, p) in samp if fits(cell(n, s, p), W))
    print(f"    {tag:<26} cells {len(samp):>5}  recovered exact {exact}/{len(samp)}  fit in {W} bits {inW}/{len(samp)}")

# ---- isolation: perturb one base word ---------------------------------------
samp = list({(rng2.randrange(N), rng2.randrange(0, 20), rng2.randrange(PHASES)) for _ in range(6000)})
before = base[:]
base[7] = (base[7][0] ^ 0x3F, base[7][1] + 1)
touched = sum(1 for (n, s, p) in samp if WHERE[p][n] == 7)
intact  = sum(1 for (n, s, p) in samp if WHERE[p][n] != 7 and recover(n, s, p) == before[WHERE[p][n]])
base[:] = before
print(f"    isolation: perturb 1 word -> non-addressed cells intact {intact}/{len(samp)-touched}")

# ---- DO THE EXPONENTS ADD UNDER NESTING? ------------------------------------
print("\n" + "=" * 74)
print("NESTING: do the scale exponents ADD?")
print("=" * 74)
eq = 0; trials = 3000
for _ in range(trials):
    v = (rng2.randrange(-40, 40), rng2.randrange(-40, 40))
    s1 = rng2.randrange(0, 12); s2 = rng2.randrange(0, 12)
    if phi_pow(phi_pow(v, s1), s2) == phi_pow(v, s1 + s2): eq += 1
print(f"  phi^s2(phi^s1(v)) == phi^(s1+s2)(v) : {eq}/{trials}")
print(f"  CONTROL  phi^s2(phi^s1(v)) == phi^(s1*s2)(v) : "
      f"{sum(1 for _ in range(1) for v in [(3,5)] if phi_pow(phi_pow(v,2),3)==phi_pow(v,6))}/1  (2*3==2+3 is false, so this must differ)")
for W in (16, 32, 64):
    print(f"  W={W:>3}: depth-d cells need sum(s_i) < {Ns(W)}, so the SHELL budget is shared, not per-level")
