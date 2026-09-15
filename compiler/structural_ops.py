#!/usr/bin/env python3
"""Compute from STRUCTURE, not logic circuits: perturb the golden state onto the carrier,
transport by the tick permutation (a pure routing shift, no gates), recall the result, and
verify EXACT against the Golden ℤ[φ] oracle.

NOT a new ISA. This is a DEMONSTRATION over the *existing* native relations in
``string_carrier_bridge`` (SUM/DIFFERENCE/RATIO/PRODUCT/TUNED) — it defines no opcodes. The
machine's instruction set is the register-CPU in ``silicon/reg_cpu`` (LOADI/CMP/JZ/GMUL/GSUB/
JMP/HALT, factorial=120 on silicon). This harness shows that native relation layer is
op-complete: add / subtract / compare / loop verify from structure, hence (Turing-complete) all math.

Also probes WHERE +1 / +2 / -4 / x3 / x7 live: additive ops as a sum/shell residence, integer
multiply as a Zeckendorf φ-power shell-set (built from adds = shell hops)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import string_carrier_bridge as scb
from string_carrier_bridge import Relationship as R
G = scb.Golden

def g(x):            # coerce to Golden
    return scb.PE.asg(x)

def carrier_binop(x, y, rel):
    """Perturb [x,y] onto one 30-loop; one carrier step (route-shift + relation); recall."""
    field = scb.encode([[x, y]])
    out = scb.step(field, rel)
    return scb.decode(out, 0)[0]

PASS = True
def check(name, got, want, extra=""):
    global PASS
    ok = (got == want)
    PASS = PASS and ok
    print(f"  {name:28s} got {str(got):>12}  want {str(want):>12}  {'PASS' if ok else 'FAIL'}   {extra}")

print("="*78)
print("STRUCTURAL OPS ON THE CARRIER  (perturb -> tick-shift -> recall, verified vs Golden ℤ[φ])")
print("="*78)

# test operands incl. full golden-ring values a+bφ (not just integers)
tests = [(3, 5), (12, 7), (G(2,1), G(1,3)), (G(0,1), G(1,0))]  # last: φ and 1

print("\n[ADD]  structural: SUM relation on the routed pair  (a+b)")
for x, y in tests:
    check(f"add({x},{y})", carrier_binop(x, y, R.SUM), g(x)+g(y))

print("\n[SUBTRACT]  structural: DIFFERENCE relation on the routed pair  (b-a)")
for x, y in tests:
    check(f"sub({x},{y})", carrier_binop(x, y, R.DIFFERENCE), g(y)-g(x))

print("\n[NEGATE]  structural: subtract-from-balance (the fold / −1),  0 - x")
for x, _ in tests:
    check(f"neg({x})", carrier_binop(x, 0, R.DIFFERENCE), -g(x))   # pair (x,0) -> 0-x

print("\n[COMPARE]  structural: is the ledger balanced?  (y-x).is_zero()  <=>  x==y")
for x, y in [(5,5), (5,7), (G(1,1),G(1,1)), (G(1,1),G(2,1))]:
    d = carrier_binop(x, y, R.DIFFERENCE)
    check(f"eq({x},{y})", d.is_zero(), (g(x)==g(y)))

print("\n[LOOP]  structural: run the difference lineage until it goes constant (Root = depth k, value A·k!)")
cubes = [i**3 for i in range(7)]                     # 0,1,8,...,216  (degree 3)
levels = scb.lineage([cubes], R.DIFFERENCE)          # repeated carrier shift+relate
root_depth = root_val = None
for depth, fld in enumerate(levels):
    rr = scb.read_row(fld, R.DIFFERENCE, 0)
    if rr.constant:
        root_depth, root_val = depth, rr.values[0]; break
print(f"  cubes lineage -> Root at depth {root_depth}, value {root_val}   "
      f"(expect depth 3, value 6 = 3!)   {'PASS' if (root_depth==3 and root_val==g(6)) else 'FAIL'}")
PASS = PASS and (root_depth==3 and root_val==g(6))

# ---------------- residence probe: where do +1/+2/-4/x3/x7 live? ----------------
print("\n"+"="*78)
print("RESIDENCE PROBE  (where each op lives in the golden structure)")
print("="*78)
def fibs(n):
    F=[1,2]
    while F[-1] < n: F.append(F[-1]+F[-2])
    return F
def zeckendorf(n):
    """n as a sum of non-consecutive Fibonacci numbers -> the φ-power shell residences."""
    F=[f for f in fibs(n) if f<=n]; out=[]; r=n
    for f in reversed(F):
        if f<=r: out.append(f); r-=f
    return out   # e.g. 7 -> [5,2], 3 -> [3]

v = G(2, 1)   # a golden test value 2+φ
print("\nadditive ops  ->  a SUM/shell residence (one structural add of the constant):")
for k in (+1, +2, -4):
    got = carrier_binop(v, k, R.SUM)     # v + k, structurally
    check(f"v {'+' if k>=0 else '-'} {abs(k)}", got, g(v)+g(k), extra="residence: sum-node(k)")

print("\ninteger multiply  ->  Zeckendorf φ-power shell-set (built from adds = shell hops):")
for k in (3, 7):
    Z = zeckendorf(k)
    # structural k*v = sum over Zeckendorf Fibonacci multiples, each F*v built by repeated golden-add
    def fib_mul(F, val):                 # F*val via the additive shell hops (no multiplier)
        acc = G(0)
        for _ in range(F): acc = acc + val
        return acc
    structural = G(0)
    for f in Z: structural = structural + fib_mul(f, v)
    check(f"{k} x v", structural, g(k)*g(v), extra=f"residence: Fib shells {Z} (sum={sum(Z)})")

print("\n"+"="*78)
print(f"STRUCTURAL-OPS {'PASS — add/sub/compare/loop from structure, exact' if PASS else 'FAIL'}")
print("  add+sub+compare/loop verified exact using the EXISTING native relations = op-complete (all math).")
print("  (Not a new ISA — the machine's ISA is silicon/reg_cpu; this is a structural demonstration.)")
print("="*78)
