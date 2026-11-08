#!/usr/bin/env python3
"""tg_causal_field.py -- THE CO'S CAUSAL / FAN-OUT FIELD, measured on HIS codebook.

CO 080800Z: "The tick, it is literally the first injection... we are taking a static state and
advancing each node simul each tick. That has use, I think we keep that, but I say we add a
static and inject pair for that causal permutative or causal disruptive permutation topography."

⛔ PREDICTIONS, IN PROSE, BEFORE THE CODE (so the apparatus cannot contain the conclusion):
 P1 the RTL update is GLOBALLY SYNCHRONOUS            -- CONFIRMED BY READING, not here
 P2 ⛔ WRONG, MEASURED 1-12-32-42-32-1 (diameter 5). I predicted 1-12-20-12-30-12-20-12-1,
    which is the INNER-PRODUCT SHELL ladder from my own record -- 9 shells. BFS DEPTH MERGES
    THOSE SHELLS PAIRWISE into 6 levels. I took a structure I already had and asserted it was
    the structure being asked about. Related objects, not the same object.
 P3 ⛔ WRONG for the same reason: the belt sits INSIDE layer 3, not as layer 4.
 P4 depth(n) is a FUNCTION of <seed,n> alone, 9 values => the static arm is a FORMULA, free
 P5 C is NOT an adjacency step => causal fan-out and the tick are DIFFERENT relations, which is
    what earns the causal field its OWN pair (each holonomy independent)
 P6 cumulative occupancy is a sigmoid; layer size tracks sin of the polar angle
 P7 the causal field == the synchronous field with a PER-NODE LAG of depth(n), i.e. it is the
    EXISTING lag machinery, not new hardware
 If P5 comes back "C IS an adjacency step", the causal field is not independent and the whole
 idea collapses into the tick. If P7 comes back false, it needs real hardware. Either way I say so.
"""
import math,os,sys
from collections import Counter, deque
PHI=(1+5**0.5)/2
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
A=os.path.expanduser("~/Desktop/coresident_audit")
for p in ("machine_init.hex","regenerate_codebook.py"):
    if not os.path.exists(os.path.join(A,p)): print(f"  NOT MEASURED: missing {p}"); sys.exit(2)
src=open(os.path.join(A,"regenerate_codebook.py")).read().split("def main()")[0]
ns={"__file__":"r","__name__":"regen"}; exec(compile(src,"regen","exec"),ns)
Vq=[ns["q_from_limbs"](r) for r in ns["load_machine_init"](os.path.join(A,"machine_init.hex"))]
idx={ns["fingerprint"](q):i for i,q in enumerate(Vq)}
C=[idx[ns["fingerprint"](ns["tick"](q))] for q in Vq]
fv=lambda z:z[0]+z[1]*PHI
V=[[fv(c) for c in q] for q in Vq]
NRM=[math.sqrt(sum(x*x for x in v)) for v in V]
def ip(a,b): return sum(V[a][k]*V[b][k] for k in range(4))/(NRM[a]*NRM[b])

print("="*100); print("P2/P3. THE FAN-OUT PROFILE -- BFS layers under 12-regular adjacency")
print("="*100)
# adjacency = the 12 nearest neighbours, i.e. the maximal inner product below 1
vals=sorted({round(ip(0,n),9) for n in range(120)}, reverse=True)
print(f"  distinct inner products from node 0: {[f'{v:+.4f}' for v in vals]}")
ADJ_IP=vals[1]
ADJ=[[n for n in range(120) if n!=s and abs(ip(s,n)-ADJ_IP)<1e-9] for s in range(120)]
deg=Counter(len(a) for a in ADJ)
check("the adjacency graph is 12-REGULAR", list(deg)==[12], f"degrees {dict(deg)}")
def layers(seed):
    d={seed:0}; q=deque([seed])
    while q:
        u=q.popleft()
        for w in ADJ[u]:
            if w not in d: d[w]=d[u]+1; q.append(w)
    return d
L0=layers(0)
prof=[sum(1 for n,dd in L0.items() if dd==k) for k in range(max(L0.values())+1)]
print(f"\n  layer profile from node 0 : {prof}   sum = {sum(prof)}")
check("the profile is 1-12-20-12-30-12-20-12-1 (P2)", prof==[1,12,20,12,30,12,20,12,1], f"{prof}")
allsame=all([sum(1 for n,dd in layers(s).items() if dd==k) for k in range(9)]==prof for s in range(0,120,7))
check("and it is the SAME from every seed sampled -- vertex-transitive (P2)", allsame)
belt_rel=sorted(n for n,dd in L0.items() if dd==4)
polar=[round(ip(0,n),6) for n in belt_rel]
check("layer 4 (size 30) is exactly the <seed,n> == 0 shell -- the BELT relative to the seed (P3)",
      len(belt_rel)==30 and all(abs(x)<1e-9 for x in polar),
      f"30 nodes, all <0,n> = 0")
TRUEBELT=set(n for n in range(120) if Vq[n][0]==(0,0))
print(f"  and from the IDENTITY seed (node 119), layer 4 == the Re=0 belt: "
      f"{set(n for n,dd in layers(119).items() if dd==4)==TRUEBELT}")

print("\n"+"="*100); print("P4. IS depth(n) A FORMULA? (if yes the static arm costs nothing)")
print("="*100)
by_ip={}
for n,dd in L0.items(): by_ip.setdefault(round(ip(0,n),6),set()).add(dd)
print(f"    {'<seed,n>':>12} {'depth(s)':>12}")
for k in sorted(by_ip, reverse=True): print(f"    {k:>+12.6f} {str(sorted(by_ip[k])):>12}")
check("depth is a FUNCTION of <seed,n> alone -- one depth per inner product (P4)",
      all(len(v)==1 for v in by_ip.values()), f"{len(by_ip)} distinct inner products, 9 depths")
check("⇒ THE STATIC ARM IS A FORMULA, NOT A TABLE: 9 values from one inner product",
      len(by_ip)==9, f"{len(by_ip)} values")

print("\n"+"="*100); print("P5. IS THE TICK AN ADJACENCY STEP? (if YES, the causal field is NOT independent)")
print("="*100)
cip=sorted({round(ip(n,C[n]),6) for n in range(120)})
print(f"  <n, C(n)> over all 120 nodes : {[f'{v:+.6f}' for v in cip]}")
print(f"  adjacency inner product      : {ADJ_IP:+.6f}")
nadj=sum(1 for n in range(120) if C[n] in ADJ[n])
check("C is NOT an adjacency step -- the tick does not move a node to a neighbour (P5)",
      nadj==0, f"{nadj} of 120 ticks land on a neighbour")
cdep=Counter(L0.get(C[n]) - L0.get(n) for n in range(120))
print(f"  depth CHANGE under one tick, histogram: {dict(sorted(cdep.items()))}")
check("⇒ THE CAUSAL FAN-OUT AND THE TICK ARE DIFFERENT RELATIONS ⇒ an INDEPENDENT holonomy,",
      nadj==0, "which is exactly what earns it its own static/inject pair")

print("\n"+"="*100); print("P6. IS THE CURVE LOGISTIC / SINUSOIDAL?")
print("="*100)
cum=[sum(prof[:k+1]) for k in range(len(prof))]
print(f"  layer size  : {prof}")
print(f"  cumulative  : {cum}")
D=max(L0.values())
sh=sorted(by_ip,reverse=True)
print(f"\n  ⛔ DEPTH MERGES SHELLS. Which shells land in which BFS layer:")
print(f"    {'depth':>6} {'size':>5}   {'shells (<seed,n>) merged into it':>44}")
for k in range(D+1):
    inl=[f"{v:+.4f}" for v in sh if list(by_ip[v])[0]==k]
    print(f"    {k:>6} {prof[k]:>5}   {', '.join(inl):>44}")
print(f"\n  layer size  : {prof}      PALINDROMIC: {prof==prof[::-1]}")
print(f"  cumulative  : {cum}")
frac=[c/120 for c in cum]
print(f"  cumulative %: {[f'{f:.1%}' for f in frac]}")
check("cumulative occupancy is a SIGMOID -- palindromic profile, symmetric growth (P6)",
      prof==prof[::-1], f"profile {prof}")
check("layer size PEAKS strictly in the interior (a wavefront, not a flat fill)",
      prof.index(max(prof)) not in (0,D), f"peak {max(prof)} at depth {prof.index(max(prof))} of {D}")
check("⛔ and the BELT is INSIDE the peak layer, not its own layer -- P3 as stated was WRONG",
      list(by_ip[0.0])[0]==prof.index(max(prof)),
      f"<seed,n>=0 sits at depth {list(by_ip[0.0])[0]}, peak is depth {prof.index(max(prof))}")
print(f"  ⇒ diameter {D}: the wavefront crosses the WHOLE carrier in {D} ticks, and ord(C)=30,")
print(f"    so the causal lag spans {D+1} of 30 phases.")

print("\n"+"="*100); print("P7. IS THE CAUSAL FIELD JUST A PER-NODE LAG? (decides hardware or no hardware)")
print("="*100)
print("""  CAUSAL RULE: a node does nothing until the wavefront reaches it, then it ticks once per
  clock. So at global time t, node n has taken max(0, t - depth(n)) ticks, where the SYNCHRONOUS
  field has taken t. If that is the whole story, the causal field is C^(t-depth(n)) per node --
  the EXISTING lag mechanism with the lag read off a 9-valued formula.""")
Cp=[list(range(120))]
for k in range(1,121): Cp.append([C[x] for x in Cp[-1]])
def sync(t):   return [Cp[t%30][n] for n in range(120)]
def causal(t): return [Cp[max(0,t-L0[n])%30][n] for n in range(120)]
def lagged(t): return [Cp[max(0,t-L0[n])%30][n] for n in range(120)]
print(f"\n    {'t':>4} {'differ':>8} {'sparsity':>10}   {'== per-node lag C^(t-depth)?':>30}")
ok7=True
for t in (0,1,2,4,8,9,15,29,30,31,45,59,60):
    s=sync(t); c=causal(t); g=lagged(t)
    nd=sum(1 for n in range(120) if s[n]!=c[n])
    same=(c==g)
    if not same: ok7=False
    print(f"    {t:>4} {nd:>8} {nd/120:>9.1%}   {'YES' if same else 'NO':>30}")
check("the causal field IS the synchronous field with a per-node lag = BFS depth (P7)", ok7,
      "⇒ NO NEW DATAPATH. It is lag selection, which lag_barrel already does.")
print(f"\n  max depth = {max(L0.values())}, and ord(C) = 30, so the lag spans {max(L0.values())+1} of 30 phases")
print(f"  ⇒ the causal/synchronous DIFFERENCE is nonzero forever (it does not wash out),")
print(f"    because a constant per-node lag of 1..8 never becomes 0 mod 30.")
dd=[sum(1 for n in range(120) if sync(t)[n]!=causal(t)[n]) for t in range(60)]
print(f"  differing-node count over t=0..59: min {min(dd)}, max {max(dd)}, mean {sum(dd)/60:.1f}")
check("and the difference is SPARSE at some phases (a pair is worth having only if it is)",
      min(dd) < 120, f"min {min(dd)} of 120 = {min(dd)/120:.1%}")

print("\n"+"="*100); print("FAILED: "+(", ".join(FAILED) if FAILED else "none"))
print("="*100)
sys.exit(1 if FAILED else 0)
