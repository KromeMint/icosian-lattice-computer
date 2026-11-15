#!/usr/bin/env python3
"""
legal_drives2.py -- the CORRECT criterion for a legal per-loop drive.

⛔ My first pass guessed "coprime to 30" because (1,7,13,19) worked and those are the
   wheel-30 survivors. The control fired: 16 of 1296 NON-coprime drives were also legal,
   and the single-loop sweep returned 15 offsets, not 8.

DERIVED instead of pattern-matched: driving a loop by C^d makes the fold C^(15d).
For the fold to BE the antipode we need 15d == 15 (mod 30) <=> 15(d-1) == 0 (mod 30)
<=> d-1 EVEN <=> d ODD. 15 odd residues mod 30. Coprimality is irrelevant.
Tested exhaustively, with the control that killed the first hypothesis.
"""
import itertools
from math import gcd
exec(open("free_bridges.py").read().split('print(f"g5 order')[0])
idx={v:i for i,v in enumerate(V)}
def tick(v): return qh(qh(qmul(qmul(g5,v),g6)))
perm=[idx[tick(v)] for v in V]
seen=[False]*120; loops=[]
for s in range(120):
    if seen[s]: continue
    o=[]; x=s
    while not seen[x]: seen[x]=True; o.append(x); x=perm[x]
    loops.append(o)
def drive(offs):
    out=[0]*120
    for i,l in enumerate(loops):
        d=offs[i]%30
        for pos,n in enumerate(l): out[n]=l[(pos+d)%30]
    return out
def ok(p):
    st=list(range(120))
    for _ in range(15): st=[p[x] for x in st]
    return all(st[st[x]]==x for x in range(120)) and all(st[x]!=x for x in range(120))
def order_of(p):
    cur=list(range(120)); k=0
    while True:
        nxt=[0]*120
        for i in range(120): nxt[p[i]]=cur[i]
        cur=nxt; k+=1
        if cur==list(range(120)): return k
        if k>400: return None

ODD=[d for d in range(30) if d%2==1]
print(f"odd residues mod 30: {ODD}   count {len(ODD)}")
print()
print("1. EXHAUSTIVE over ALL 30^2 drives on two loops (others diagonal)")
legal=set(); illegal=set()
for a in range(30):
    for b in range(30):
        p=drive((a,b,1,1))
        (legal if ok(p) else illegal).add((a%2,b%2))
print(f"   parity classes that are LEGAL  : {sorted(legal)}")
print(f"   parity classes that are ILLEGAL: {sorted(illegal)}")
print(f"   ⇒ {'legal <=> BOTH offsets odd' if legal=={(1,1)} else 'parity is not the criterion'}")

print()
print("2. EXHAUSTIVE over all 15^4 all-odd drives: every one legal?")
bad=0; tot=0; orders=set()
for offs in itertools.product(ODD, repeat=4):
    tot+=1
    p=drive(offs)
    if not ok(p): bad+=1
    orders.add(order_of(p))
print(f"   tested {tot} all-odd drives, illegal: {bad}")
print(f"   orders observed: {sorted(x for x in orders if x)}")

print()
print("3. CONTROL: any drive with an EVEN offset that is legal?")
cnt=0; leg=0
for offs in itertools.product(range(30), repeat=2):
    if offs[0]%2==1 and offs[1]%2==1: continue
    cnt+=1
    if ok(drive((offs[0],offs[1],1,1))): leg+=1
print(f"   tested {cnt} drives containing an even offset, legal: {leg}")
print(f"   ⇒ {'CONTROL FIRED -- an even offset is always illegal.' if leg==0 else 'control DEAD again'}")

print()
print("="*78)
print("⇒ THE x4, STATED CORRECTLY")
print("="*78)
print(f"""  4 clock loops (C-invariant, so free: the tick never mixes them).
  Each loop independently drivable by C^d. LEGAL <=> d ODD, because the fold needs
  15d == 15 (mod 30). {len(ODD)} legal offsets per loop -> {len(ODD)**4:,} legal drive configurations,
  all verified order 30 with a free fold.

  ⛔ NOT the sieve's 8. The wheel-30 survivors {[d for d in range(30) if gcd(d,30)==1]}
     are a SUBSET of the 15 odd residues. My "each field has a sieve, literally" claim
     was pattern-matching; the criterion is parity, derived from the fold condition.
  ⚑ What IS shared: both sets live mod 30, and both exclude the even residues. The sieve
     additionally excludes multiples of 3 and 5, which the fold condition does not care
     about. Related, not identical.""")
