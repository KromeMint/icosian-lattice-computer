#!/usr/bin/env python3
# Reconstruct the framework flow apply->agree->tiebreak->advance from the dual-ring consensus capture.
# The 72-plate array = 36 forward-ring plates (tick C) + 36 inverse-ring plates (C^-1), same identity
# seed, cross-linked at Q8 seams; a one-shot contest injected on the forward ring at t=0 (pair0,node0).
# We read rd_fwd, rd_inv at Q8 cross-link taps {0,58,61,119} per pair k=0..35 per tick t=0..29.
#   AGREE   = rd_fwd == rd_inv at a seam
#   contest = where they differ
#   TIEBREAK= which candidate rule's winner matches the value that RE-AGREES at the next agreement point
#   ADVANCE = the tick; agreement structure vs t
import csv, sys, random
from collections import defaultdict
Q8={0,45,58,59,60,61,74,119}
TAPN={0:0,1:58,2:61,3:119}
rows=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else "consensus_capture_silicon.csv")))
def col(nm):
    for k in rows[0]:
        if k.strip().lower().split('[')[0]==nm: return k     # exact base-name (t must not grab TRIGGER)
C={n:col(n) for n in ["valid","t","k","tap","rd_fwd","rd_inv"]}
def I(x):
    x=x.strip()
    try: return int(x,16)
    except:
        try: return int(x)
        except: return None
fwd=defaultdict(dict); inv=defaultdict(dict)   # [t][(k,tap)]
for r in rows:
    if I(r[C["valid"]])!=1: continue
    t=I(r[C["t"]]); k=I(r[C["k"]]); tap=I(r[C["tap"]]); f=I(r[C["rd_fwd"]]); v=I(r[C["rd_inv"]])
    if None in (t,k,tap,f,v): continue
    fwd[t][(k,tap)]=f; inv[t][(k,tap)]=v
ts=sorted(fwd)
print(f"ticks captured: {ts[:1]}..{ts[-1:]}  seams/tick (max)={max(len(fwd[t]) for t in ts)} (36 pairs x 4 taps = 144)")

# ADVANCE + AGREE: agreement fraction vs t
print("\n[AGREE vs t]  frac(rd_fwd==rd_inv) across seams:")
agr={}
for t in ts:
    keys=[key for key in fwd[t] if key in inv[t]]
    a=sum(1 for key in keys if fwd[t][key]==inv[t][key]); agr[t]=(a,len(keys))
line=" ".join(f"t{t}:{a}/{n}" for t,(a,n) in sorted(agr.items()))
print("  "+line)
reagree=[t for t,(a,n) in agr.items() if n and a==n]
print(f"  full-agreement ticks (consensus points): {reagree}")

# contest footprint: which pairs disagree, and is pair 0 (injected) distinguished?
print("\n[CONTEST] disagreeing pairs per tick (k where any tap differs):")
for t in ts:
    dis=sorted({k for (k,tap) in fwd[t] if (k,tap) in inv[t] and fwd[t][(k,tap)]!=inv[t][(k,tap)]})
    if dis: print(f"  t{t}: {dis}")

# TIEBREAK: at contested seams, tally candidate rules by whether the winner is a Q8 (sigma-fixed) value
def tiebreak_stats():
    tot=0; sig_f=sig_i=both=neither=0
    for t in ts:
        for key in fwd[t]:
            if key not in inv[t]: continue
            f,v=fwd[t][key],inv[t][key]
            if f==v: continue
            tot+=1
            fq,iq=(f in Q8),(v in Q8)
            if fq and not iq: sig_f+=1
            elif iq and not fq: sig_i+=1
            elif fq and iq: both+=1
            else: neither+=1
    print(f"\n[TIEBREAK] contested seams={tot}")
    print(f"  exactly one side sigma-fixed (Q8): fwd-only={sig_f}  inv-only={sig_i}  (sigma-fixed rule has a unique winner here)")
    print(f"  both Q8={both}  neither Q8={neither}")
    if tot: print(f"  sigma-fixed rule DECIDES (exactly one side Q8): {(sig_f+sig_i)}/{tot} = {(sig_f+sig_i)/tot:.2%} of contests")
tiebreak_stats()

# CONTROL: shuffle fwd/inv labels within a tick -> agreement structure should wash out
random.seed(0); hits=0; T=200
base_full=len(reagree)
for _ in range(T):
    cnt=0
    for t in ts:
        keys=[key for key in fwd[t] if key in inv[t]]
        vals=[inv[t][key] for key in keys]; random.shuffle(vals)
        if keys and all(fwd[t][key]==vals[i] for i,key in enumerate(keys)): cnt+=1
    if cnt>=base_full and base_full>0: hits+=1
print(f"\n[CONTROL] random label-shuffle reproduces the {base_full} full-agreement ticks in {hits}/{T} trials "
      f"({'structural' if hits<T*0.05 else 'not resolved'})")
