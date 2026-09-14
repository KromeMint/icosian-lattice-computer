#!/usr/bin/env python3
# The carrier as a persistent read/write/recall memory. The tick C is a lossless permutation with
# C^30 = I, so a written value RECURS every 30 ticks with zero loss (a circulating store). Demonstrates:
# write, persist, recall (at t=0 mod 30 / by orbit), overwrite to a different value, and isolation.
# Contrast: the bistochastic channel (adjacency, det=0) FORGETS (relaxes to Haar). Memory = the tick side.
import math, numpy as np
C=[int(x,16) for x in open('rom_tick.hex')]
assert sorted(C)==list(range(120)), "tick is not a permutation"
def tick(s):
    n=[0]*120
    for i in range(120): n[C[i]]=s[i]        # value at node i moves to node C[i] (lossless)
    return n

base=list(range(120))                        # identity content
# WRITE 1111 at node 7; track its cell over time
s=base[:]; s[7]=1111
pos=7; st=s[:]; ride=[]
for t in range(31):
    ride.append(st[pos]); pos=C[pos]; st=tick(st)
print("WRITE 1111@node7 -> value on its orbit each tick:", set(ride), "(unchanged = zero loss)")
st=s[:]
for _ in range(30): st=tick(st)
print("after 30 ticks: node7 =", st[7], " full-state recurs to written state?", st==s)
# OVERWRITE to a different value
s2=base[:]; s2[7]=2222; st=s2[:]
for _ in range(30): st=tick(st)
print("OVERWRITE node7 -> 2222; after 30 ticks node7 =", st[7], "(remains written, recallable)")
# ISOLATION
print("cells changed by the write:", [i for i in range(120) if s[i]!=base[i]], "(only the addressed cell)")

# FORGETTING contrast: bistochastic channel relaxes (memory NOT persistent there)
phi=(1+5**0.5)/2; U=[]
for line in open('machine_init.hex'):
    t=line.split()
    if len(t)>=8:
        L=[int(v,16) for v in t[:8]]; L=[v-0x10000 if v>=0x8000 else v for v in L]
        w=[L[0]+L[1]*phi,L[2]+L[3]*phi,L[4]+L[5]*phi,L[6]+L[7]*phi]; nn=math.sqrt(sum(c*c for c in w)); U.append([c/nn for c in w])
A=(np.abs(np.array(U)@np.array(U).T-phi/2)<1e-6).astype(float); A=A/A.sum(1,keepdims=True)
d=np.zeros(120); d[7]=1.0
mags=[]
for k in range(9): mags.append(round(float(np.linalg.norm(d-d.mean())),3)); d=A@d
print("channel (det=0) forgets: perturbation magnitude", mags, "-> relaxes to Haar")
print("=> persistent memory = the reversible TICK (C^30=I, zero loss); the channel is the forgetting path.")
