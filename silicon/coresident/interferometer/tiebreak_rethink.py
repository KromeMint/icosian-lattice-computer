#!/usr/bin/env python3
# #3 RETHOUGHT. I asked "what value wins the tiebreak" and tested only Q8-membership (24%). Wrong frame.
# The two rings are fwd = C^-t and inv = C^t from the same seed, so at every node the two labels are
# related by the EXACT group element C^2t. So the "contest" is not a free tie needing a rule -- it is
# group-DETERMINED, and it trivialises (C^2t -> I) exactly at the fold. Test that, in-plate and at seams.
NP=36; N=NP*120
Cdst=[int(x,16) for x in open("rom_tick.hex")]           # base tick C on labels 0..119: C[m]=Cdst[m]
SEAM=[0,13,32,55,57,58,61,62,64,87,106,119]
def offf(m): return 1 if m in SEAM else 0
F=[0]*N
for p in range(NP):
    for m in range(120): F[p*120+m]=((p+offf(m))%NP)*120+Cdst[m]
Finv=[0]*N
for i in range(N): Finv[F[i]]=i
def comp(a,b): return [a[b[i]] for i in range(N)]
# base-C powers on labels 0..119
def cpow(k):
    r=list(range(120))
    for _ in range(k): r=[Cdst[r[i]] for i in range(120)]   # r = C^k as a map label->label
    return r
Ck={k:cpow(k) for k in range(0,31)}
SEAMSET={p*120+m for p in range(NP) for m in SEAM}
Ft=list(range(N)); Fmt=list(range(N))
tot_ns=det_ns=0; tot_sm=det_sm=0
seam_break_by_t={}
for t in range(0,30):
    fwd=[Fmt[j]%120 for j in range(N)]      # fwd label = C^-t seed
    inv=[Ft[j]%120 for j in range(N)]       # inv label = C^t seed
    c2t=Ck[(2*t)%30]
    brk=0
    for j in range(N):
        determined = (inv[j]==c2t[fwd[j]])   # inv == C^2t(fwd) ?
        if j in SEAMSET:
            tot_sm+=1; det_sm+=determined
            if not determined: brk+=1
        else:
            tot_ns+=1; det_ns+=determined
    seam_break_by_t[t]=brk
    Ft=comp(F,Ft); Fmt=comp(Finv,Fmt)
print(f"[#3 rethink] is inv-label == C^2t(fwd-label)?  (group-determined, no free rule)")
print(f"  NON-seam nodes: {det_ns}/{tot_ns} = {100*det_ns/tot_ns:.2f}%  -> the contest is the GROUP element C^2t")
print(f"  SEAM  nodes:    {det_sm}/{tot_sm} = {100*det_sm/tot_sm:.2f}%  (where the ring coupling breaks C^2t)")
print(f"  seam-breaks per tick: {[seam_break_by_t[t] for t in range(30)]}")
print(f"  breaks at fold t=15: {seam_break_by_t[15]} (0 = the fold reconciles even the seams)")
# so: apply|agree->tiebreak|advance == the two frames differ by C^2t; ADVANCE to the fold trivialises it
# to I (global re-sync). The only genuine residue is the ring-seam coupling, and it too closes at t=15.
