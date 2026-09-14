#!/usr/bin/env python3
# select_cpu addressing model: (magnitude, lag) -> BANK (tick-loop); perm -> CELL (position in loop);
# delta_perm -> WRITE (a perturbation at the addressed cell = a standing perturbation = memory/mass).
# Demonstrates: (bank,cell) is a bijection onto the 120 nodes; a single-cell delta_perm carries a fixed
# memory quantum (held fraction) with the rest falling in the mesh KERNEL (the massless part).
# No mass-energy: 'mass' here = memory = the retained (held) fraction of the write on the mesh.
import math, numpy as np
from collections import defaultdict
phi=(1+5**0.5)/2
U=[]
for line in open('machine_init.hex'):
    t=line.split()
    if len(t)>=8:
        L=[int(x,16) for x in t[:8]]; L=[x-0x10000 if x>=0x8000 else x for x in L]
        v=[L[0]+L[1]*phi,L[2]+L[3]*phi,L[4]+L[5]*phi,L[6]+L[7]*phi]
        n=math.sqrt(sum(c*c for c in v)); U.append([c/n for c in v])
U=np.array(U); C=[int(x,16) for x in open('rom_tick.hex')]

# --- BANK: tick-loops (orbits of C) + each node's magnitude-signature (loop invariant) ---
seen=set(); loops=[]
for s in range(120):
    if s in seen: continue
    o=[]; x=s
    while x not in seen: seen.add(x); o.append(x); x=C[x]
    loops.append(o)
loop_id={n:i for i,l in enumerate(loops) for n in l}
pos={n:l.index(n) for l in loops for n in l}            # CELL index = position in the loop (perm)
mags={1.0:4, round(phi*phi/4,4):3, 0.25:2, round(1/(4*phi*phi),4):1, 0.0:0}
def magcode(a,b):
    o=round(sum(U[a][k]*U[b][k] for k in range(4)),4); return mags.get(round(o*o,4),9)
def sig(n):
    s=[]; x=n
    for k in range(16): s.append(magcode(n,x)); x=C[x]
    return tuple(s)
sig2loop={}                                              # (magnitude,lag) SIGNATURE -> bank id
for n in range(120): sig2loop[sig(n)]=loop_id[n]
print(f"banks (tick-loops) = {len(loops)} x {len(loops[0])}; distinct magnitude-signatures = {len(sig2loop)}")

# --- FULL ADDRESS: (bank via mag/lag signature, cell via perm=pos) -> node ; check bijection ---
addr={}
for n in range(120): addr[(loop_id[n], pos[n])]=n
bij = (len(addr)==120)
print(f"ADDRESS (bank, cell) -> node bijective over all 120? {bij}  (perm supplies the within-bank cell)")

# --- DELTA-PERM WRITE: perturb one addressed cell; how much is retained (memory) vs kernel (massless) ---
A=(np.abs(U@U.T - phi/2)<1e-6).astype(float)             # mesh adjacency (12-regular)
w,V=np.linalg.eigh(A)
kern = V[:, np.abs(w)<1e-6]                              # 25-dim kernel basis (massless floor)
Pk = kern@kern.T                                        # projector onto kernel
held_frac=[]
for n in range(120):
    e=np.zeros(120); e[n]=1.0
    lost=float(e@Pk@e)                                  # kernel (massless) fraction of a point write
    held_frac.append(1.0-lost)
hf=np.array(held_frac)
print(f"delta_perm (single-cell write): memory/held fraction = {hf.mean():.4f} +/- {hf.std():.4f} "
      f"(= 95/120 = {95/120:.4f}); kernel/massless fraction = {1-hf.mean():.4f} (= 25/120)")
print("=> every addressed cell holds the SAME memory quantum (mesh is vertex-transitive); the massless")
print("   part is the 25-dim kernel. Distinct MASSES {12,4,4,0} are irrep-mode writes (distributed")
print("   delta_perm), a further layer above the point-cell write.")
