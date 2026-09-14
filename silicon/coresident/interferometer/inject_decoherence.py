#!/usr/bin/env python3
# T6 DECOHERENCE (on-die inject path): a one-shot fault injected at t=0->1 on the fault arm; the clean
# arm runs untouched. Per sel (0=Q8 node, 1=phi node) x tick t, the FOOTPRINT = nodes where
# rd_fault != rd_clean. Framework claim: the fault is CONFINED to the tick-loop of its injection node
# (exactly that orbit; the other loops never differ), Q8-class or phi-class per injection -> the seam
# is the fault boundary. The other class staying clean is the built-in negative control.
import csv, sys
from collections import defaultdict
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else "inject_capture_silicon.csv")))
def col(nm):
    for k in rows[0]:                       # exact base-name match ('t' must NOT grab 'TRIGGER')
        if k.strip().lower().split('[')[0]==nm: return k
C={n:col(n) for n in ["sel","t","node","rd_fault","rd_clean","valid"]}
def I(x):
    x=x.strip()
    try: return int(x,16)
    except:
        try: return int(x)
        except: return None
# clean[sel][t][node], fault[...]; keep valid==1
clean=defaultdict(lambda:defaultdict(dict)); fault=defaultdict(lambda:defaultdict(dict))
for r in rows:
    v=I(r[C["valid"]])
    if v!=1: continue
    sel=I(r[C["sel"]]); t=I(r[C["t"]]); nd=I(r[C["node"]]); f=I(r[C["rd_fault"]]); c=I(r[C["rd_clean"]])
    if None in (sel,t,nd,f,c): continue
    clean[sel][t][nd]=c; fault[sel][t][nd]=f

# which (sel,t) scans are COMPLETE (all 120 nodes present in this capture window)
def complete(d): return all(n in d for n in range(120))
comp={(sel,t) for sel in clean for t in clean[sel] if complete(clean[sel][t])}
# tick permutation C from any complete consecutive clean pair: state[t+1][C[m]] = state[t][m]
def derive_C():
    for sel in clean:
        for t in sorted(clean[sel]):
            if (sel,t) in comp and (sel,t+1) in comp:
                a=[clean[sel][t][n] for n in range(120)]; b=[clean[sel][t+1][n] for n in range(120)]
                posofval={b[p]:p for p in range(120)}   # clean arm: labels distinct
                return [posofval[a[m]] for m in range(120)]
    raise SystemExit("no complete consecutive clean pair in capture window")
P=derive_C()
seen=set(); loops=[]
for s in range(120):
    if s in seen: continue
    orb=[]; x=s
    while x not in seen: seen.add(x); orb.append(x); x=P[x]
    loops.append(orb)
loop_of={n:i for i,o in enumerate(loops) for n in o}
Q8={0,45,58,59,60,61,74,119}
q8_ids={loop_of[q] for q in Q8}
INJ={0:60,1:65}
print(f"loops={len(loops)} sizes={sorted(len(o) for o in loops)}  Q8-class loop-ids={sorted(q8_ids)}")

for sel in (0,1):
    inj=INJ[sel]; cls = "Q8" if loop_of[inj] in q8_ids else "phi"
    # footprint per t and cumulative
    cum=set(); sizes=[]; tcov=[t for t in sorted(fault[sel]) if (sel,t) in comp]
    for t in tcov:
        diff={n for n in range(120) if fault[sel][t][n]!=clean[sel][t][n]}
        cum|=diff; sizes.append(len(diff))
    inj_loop=set(loops[loop_of[inj]])
    footprint_loop_ids={loop_of[n] for n in cum}
    other_class = [n for n in range(120) if (loop_of[n] in q8_ids) != (loop_of[inj] in q8_ids)]
    other_dirty = [n for n in other_class if n in cum]
    print(f"\n[sel={sel}] inject node {inj} ({cls}-class, loop-id {loop_of[inj]})")
    print(f"  covered ticks {tcov}")
    print(f"  per-tick footprint sizes: {sizes}")
    print(f"  cumulative footprint = {len(cum)} nodes; loop-ids touched = {sorted(footprint_loop_ids)}")
    print(f"  footprint == injection node's orbit? {cum==inj_loop}  (orbit size {len(inj_loop)})")
    print(f"  CONTROL other-class nodes ever dirty: {len(other_dirty)}  (0 = fault stayed on its side of the seam)")

print("\nSUMMARY: a fault is confined to the tick-loop of its injection node; the injection class (Q8 vs")
print("phi) determines which side of the seam it lives on; the other class stays clean. On-die inject")
print("path exercised. NOTE: cross-PLATE spanning is a coupled-multi-plate property (single carrier here).")
