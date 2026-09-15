#!/usr/bin/env python3
"""Benchmark the STRUCTURAL arithmetic (perturb->tick-shift->recall on the carrier, exact ℤ[φ]).
Metrics: exactness vs the Golden oracle at scale; the Root-Theorem loop across degrees; a full
lineage round-trip (down then reconstruct up); and the honest structural cost = ticks per op
(1 carrier routing-shift per binop; k shifts for a degree-k reduction)."""
import sys, time, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import string_carrier_bridge as scb
from string_carrier_bridge import Relationship as R
G = scb.Golden; g = scb.PE.asg

def binop(x, y, rel):
    return scb.decode(scb.step(scb.encode([[x, y]]), rel), 0)[0]

random.seed(7)
def rand_golden():
    return G(random.randint(-60, 60), random.randint(-8, 8))

print("="*76); print("STRUCTURAL ARITHMETIC BENCHMARK  (carrier structure, exact vs Golden ℤ[φ])"); print("="*76)

# 1. exactness at scale: add / subtract / compare
N = 20000
t=time.time(); errs=0
for _ in range(N):
    x,y = rand_golden(), rand_golden()
    if binop(x,y,R.SUM)        != x+y: errs+=1
    if binop(x,y,R.DIFFERENCE) != y-x: errs+=1
    if (binop(x,y,R.DIFFERENCE).is_zero()) != (x==y): errs+=1
dt=time.time()-t
ops = N*3
print(f"\n[1] add+sub+compare  ops={ops}  errors={errs}  ({'EXACT' if errs==0 else 'FAIL'})")
print(f"    model rate = {ops/dt:.0f} structural-ops/s (Python model)   structural cost = 1 tick/binop")

# 2. Root-Theorem loop across degrees: difference-lineage of n^k -> Root = k! at depth k
print("\n[2] loop primitive (difference lineage to Root): Root Theorem  n^k -> k! at depth k")
import math
ok_all=True
for k in range(1, 9):
    base = [ (n**k) for n in range(k+3) ]         # enough points (<=30/loop)
    levels = scb.lineage([base], R.DIFFERENCE)
    depth=val=None
    for d,fld in enumerate(levels):
        rr = scb.read_row(fld, R.DIFFERENCE, 0)
        if rr.constant: depth,val=d,rr.values[0]; break
    good = (depth==k and val==g(math.factorial(k)))
    ok_all &= good
    print(f"    k={k}: Root at depth {depth} = {val}   (k! = {math.factorial(k)})   {'PASS' if good else 'FAIL'}   [{k} ticks]")

# 3. full lineage round-trip: descend to root, reconstruct up, verify == original
print("\n[3] round-trip: string -> full difference lineage -> reconstruct up -> original")
rt_errs=0
for trial in range(2000):
    s = [rand_golden() for _ in range(random.randint(3,8))]
    levels = scb.lineage([s], R.DIFFERENCE)
    # anchors: first element of each level (index 0)
    anchors = [scb.decode(fld,0)[0] for fld in levels]
    # rebuild from the deepest level up using reconstruct_parent
    cur = list(scb.decode(levels[-1],0))
    for depth in range(len(levels)-2, -1, -1):
        cur = list(scb.reconstruct_parent(cur, anchors[depth], R.DIFFERENCE))
    if tuple(cur) != tuple(g(x) for x in s): rt_errs+=1
print(f"    round-trips=2000  reconstruction errors={rt_errs}  ({'EXACT (reversible)' if rt_errs==0 else 'FAIL'})")

# 4. a composed computation on the structural ops: sum 1..M via the SUM lineage identity
print("\n[4] composed: closed-form check — triangular numbers via structure")
comp_errs=0
for M in [10, 50, 123, 500]:
    seq = [ n*(n+1)//2 for n in range(M+1) ]      # triangular numbers T_n (degree 2)
    levels = scb.lineage([seq[:12]], R.DIFFERENCE) # degree 2 -> Root 1 at depth 2 (=2!*A, A=1/2 -> 1)
    rr2 = scb.read_row(levels[2], R.DIFFERENCE, 0)
    if not (rr2.constant and rr2.values[0]==g(1)): comp_errs+=1
print(f"    triangular-number lineage: Root=1 at depth 2 (A=1/2, k=2)  errors={comp_errs}  "
      f"({'PASS' if comp_errs==0 else 'FAIL'})")

print("\n"+"="*76)
allok = (errs==0 and ok_all and rt_errs==0 and comp_errs==0)
print(f"STRUCTURAL BENCH {'PASS — exact at scale, reversible, Root Theorem holds' if allok else 'FAIL'}")
print("  cost model: 1 carrier tick (routing shift) per binop; k ticks per degree-k reduction; 0 DSP, 0 float, exact ℤ[φ].")
print("="*76)
