#!/usr/bin/env python3
# CO: it isn't the Q8, it's the INTERNAL permutation -- look at the PERTURBATIVE WAVE. Inject one cell,
# ADVANCE the state each tick, and track what the defect does in the forward frame (C) and the inverse
# frame (C^-1). Two counter-propagating waves from one injection; where they re-meet is the tiebreak.
NP=36; N=NP*120
Cdst=[int(x,16) for x in open("rom_tick.hex")]
SEAM=[0,13,32,55,57,58,61,62,64,87,106,119]
def offf(m): return 1 if m in SEAM else 0
F=[0]*N
for p in range(NP):
    for m in range(120): F[p*120+m]=((p+offf(m))%NP)*120+Cdst[m]
G=[0]*N
for i in range(N): G[F[i]]=i
def step(state,perm): return [state[perm[j]] for j in range(N)]

seed=list(range(N)); INJ=40
def run(perm,label):
    clean=list(seed); pert=list(seed); pert[INJ]=(pert[INJ]+1)%N
    pos=[]
    for t in range(0,31):
        d=[j for j in range(N) if pert[j]!=clean[j]]
        pos.append(d[0]%120 if d else None)
        clean=step(clean,perm); pert=step(pert,perm)
    return pos
fpos=run(F,"fwd"); ipos=run(G,"inv")
print("[perturbative wave] internal position of the 1-cell defect, per tick:")
print("  t   :", " ".join(f"{t:3d}" for t in range(16)))
print("  fwd :", " ".join(f"{(x if x is not None else -1):3d}" for x in fpos[:16]))
print("  inv :", " ".join(f"{(x if x is not None else -1):3d}" for x in ipos[:16]))
meet=[t for t in range(31) if fpos[t]==ipos[t]]
print(f"\n  forward & inverse defect at the SAME internal node at ticks: {meet}")
print(f"  (t=0 = injection; the next coincidence is the wave RE-CONVERGENCE = the tiebreak point)")
# how far the two waves separate, and the fold
sep=[ (fpos[t]-ipos[t])%120 for t in range(31) ]
print(f"  fwd-inv internal separation over t: {sep[:16]}")
print(f"  at fold t=15 the two waves are {'CO-LOCATED (refocus)' if fpos[15]==ipos[15] else f'apart: fwd@{fpos[15]} inv@{ipos[15]}'}")
