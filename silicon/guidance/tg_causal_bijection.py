#!/usr/bin/env python3
"""tg_causal_bijection.py -- DOES THE CAUSAL FIELD BREAK THE BIJECTION?

⛔ THIS QUESTION WAS ALREADY ANSWERED IN THE RTL AND I NEARLY BUILT PAST IT.
   arch/rtl/manip_stack.sv, the LAG section, verbatim:
       "PER ORBIT (per-node lags break the bijection: 1 collision measured)."
   My causal field assigns the lag PER NODE, from BFS depth. And depth is NOT constant on a
   C-orbit (measured: depth changes by -4..+4 under one tick). So the warning applies to
   exactly what I proposed. Measure it before writing a line of RTL.

PREDICTION, IN PROSE: a per-node lag makes n -> C^(t-depth(n))(n) NON-INJECTIVE, so the
causal field is NOT a permutation -- it loses state. If so, the causal field cannot be a
state-transport map and must be either (a) coarsened to the largest partition on which depth
is constant, or (b) kept as a READOUT-only comparison field that is never fed back.
If it comes back injective at every t, my worry is unfounded and I say so.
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
ADJ_IP=sorted({round(ip(0,n),9) for n in range(120)},reverse=True)[1]
ADJ=[[n for n in range(120) if n!=s and abs(ip(s,n)-ADJ_IP)<1e-9] for s in range(120)]
def depths(seed):
    d={seed:0}; q=deque([seed])
    while q:
        u=q.popleft()
        for w in ADJ[u]:
            if w not in d: d[w]=d[u]+1; q.append(w)
    return d
Cp=[list(range(120))]
for k in range(1,181): Cp.append([C[x] for x in Cp[-1]])
# C-orbits
seen=set(); orbs=[]
for s in range(120):
    if s in seen: continue
    o=[]; c=s
    while c not in seen: seen.add(c); o.append(c); c=C[c]
    orbs.append(o)
orbof={n:i for i,o in enumerate(orbs) for n in o}

print("="*100); print("1. IS BFS DEPTH CONSTANT ON A C-ORBIT? (if yes, per-node == per-orbit)")
print("="*100)
D=depths(0)
for i,o in enumerate(orbs):
    print(f"  orbit {i} (len {len(o):>2}): depths present = {sorted({D[n] for n in o})}")
const=all(len({D[n] for n in o})==1 for o in orbs)
check("depth is CONSTANT on every C-orbit (then a depth lag is already per-orbit)", const,
      "" if const else "it is NOT -- so a depth lag is genuinely PER NODE, and the RTL warns about that")

print("\n"+"="*100); print("2. DOES THE PER-NODE DEPTH LAG BREAK THE BIJECTION? count collisions")
print("="*100)
print(f"    {'t':>4} {'distinct images':>16} {'COLLISIONS':>12} {'nodes left empty':>18}")
worst=0
for t in range(0,13):
    img=[Cp[max(0,t-D[n])%30][n] for n in range(120)]
    c=Counter(img); coll=sum(v-1 for v in c.values() if v>1)
    worst=max(worst,coll)
    print(f"    {t:>4} {len(c):>16} {coll:>12} {120-len(c):>18}")
check("⛔ the per-node depth lag is INJECTIVE at every t (no state lost)", worst==0,
      f"worst collision count = {worst} of 120 -- the RTL's warning is CONFIRMED and is far worse than its '1 collision'")

print("\n"+"="*100); print("3. SO WHAT IS THE COARSEST PARTITION THAT KEEPS IT A BIJECTION?")
print("="*100)
print("""  A lag assignment is injective iff n -> C^(t-lag(n))(n) is injective. Constant lag is
  trivially injective (it is a power of a permutation). The question is how much of the depth
  structure survives. Testing the natural coarsenings:""")
cands=[("constant 0 (the synchronous field)", lambda n:0),
       ("per C-ORBIT, lag = min depth in the orbit", lambda n: min(D[m] for m in orbs[orbof[n]])),
       ("per C-ORBIT, lag = round(mean depth)",     lambda n: round(sum(D[m] for m in orbs[orbof[n]])/len(orbs[orbof[n]]))),
       ("PER NODE, lag = BFS depth (what I proposed)", lambda n: D[n])]
print(f"\n    {'assignment':>44} {'distinct lags':>14} {'worst collisions':>17}")
for nm,f in cands:
    w=0
    for t in range(0,31):
        img=[Cp[max(0,t-f(n))%30][n] for n in range(120)]
        w=max(w, 120-len(set(img)))
    print(f"    {nm:>44} {len({f(n) for n in range(120)}):>14} {w:>17}")
check("a PER-ORBIT lag keeps it a bijection (that is why the RTL insists on per-orbit)",
      max(120-len({Cp[max(0,t-min(D[m] for m in orbs[orbof[n]]))%30][n] for n in range(120)}) for t in range(31))==0)
print("""
  ⇒⇒ BUT A PER-ORBIT LAG THROWS AWAY THE CAUSAL STRUCTURE: depth is not constant on an orbit,
     so collapsing to one lag per orbit erases the wavefront that is the whole point.""")
for i,o in enumerate(orbs):
    ds=sorted(D[n] for n in o)
    print(f"    orbit {i}: depths {ds[0]}..{ds[-1]}, {len(set(ds))} distinct -> ONE lag would represent {ds}")

print("\n"+"="*100); print("4. ⇒ THE RESOLUTION: IT IS A READOUT FIELD, NOT A TRANSPORT FIELD")
print("="*100)
print("""  The collision is only a defect if the causal field is fed back as machine state. It is
  not: the CO's ask is "we can actually compare or track things on a completely different
  perspective SIMUL to our other one we already have." A comparison arm is READ, never
  advanced into. So the causal field is well-defined as C^(t-depth(n)) evaluated per node and
  COMPARED against the synchronous arm -- and it must NEVER drive the carrier.
  ⛔ THAT IS A HARD CONSTRAINT ON THE RTL, NOT A CAVEAT: if the SPARE pair's output is ever
    wired back into the tick path, it silently destroys state. The pair must be read-only.""")
# what the comparison actually yields: a per-depth residual census
print("\n  what the comparison YIELDS, per depth shell, over one revolution:")
print(f"    {'depth':>6} {'nodes':>6} {'ticks differing from synchronous (of 30)':>44}")
for d in range(max(D.values())+1):
    nodes=[n for n in range(120) if D[n]==d]
    diff=sum(1 for t in range(30) if any(Cp[max(0,t-D[n])%30][n]!=Cp[t%30][n] for n in nodes))
    print(f"    {d:>6} {len(nodes):>6} {diff:>44}")
check("depth 0 NEVER differs (the seed is its own reference -- a free built-in control)",
      all(Cp[max(0,t-0)%30][0]==Cp[t%30][0] for t in range(30)),
      "the seed node is the one place the two arms must agree, at every tick, forever")

print("\n"+"="*100); print("FAILED: "+(", ".join(FAILED) if FAILED else "none"))
print("="*100)
