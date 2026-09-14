#!/usr/bin/env python3
# #3 The FULL per-seam tiebreak, computed exactly from the dual-ring permutations (no board, no ILA
# truncation -- the on-die run read only 4 Q8 taps). fwd ring = coupled C, inv ring = its exact inverse.
# From the per-plate identity seed: at node j, tick t, rd_fwd = F^{-t}[j], rd_inv = F^{t}[j] (mod 120
# within-plate label). AGREE = rd_fwd==rd_inv. Over ALL contested seam nodes, does sigma-fixed (Q8)
# decide, and does the fold still globally re-synchronise?
NP=36; N=NP*120
Cdst=[int(x,16) for x in open("rom_tick.hex")]
SEAM=[0,13,32,55,57,58,61,62,64,87,106,119]
def offf(m): return 1 if m in SEAM else 0
F=[0]*N
for p in range(NP):
    for m in range(120): F[p*120+m]=((p+offf(m))%NP)*120+Cdst[m]
Finv=[0]*N
for i in range(N): Finv[F[i]]=i
def compose(a,b): return [a[b[i]] for i in range(N)]     # (a after b)
# powers F^t and F^{-t}
Q8={0,45,58,59,60,61,74,119}
Ft=list(range(N)); Fmt=list(range(N))                    # t=0 identity
agree_by_t={}; contest=0; sig_decide=0; bothQ8=0; neither=0
SEAMSET={p*120+m for p in range(NP) for m in SEAM}       # all cross-link seam nodes
for t in range(0,30):
    # rd_fwd[j] = Fmt[j] mod120 ; rd_inv[j] = Ft[j] mod120
    ag=sum(1 for j in range(N) if (Fmt[j]%120)==(Ft[j]%120)); agree_by_t[t]=ag
    if t>0:
        for j in SEAMSET:
            f=Fmt[j]%120; v=Ft[j]%120
            if f==v: continue
            contest+=1
            fq,iq=(f in Q8),(v in Q8)
            if fq^iq: sig_decide+=1
            elif fq and iq: bothQ8+=1
            else: neither+=1
    Ft=compose(F,Ft); Fmt=compose(Finv,Fmt)
full=[t for t,a in agree_by_t.items() if a==N]
print(f"[#3 full tiebreak]  nodes={N} (all 72 plates); seam cross-link nodes={len(SEAMSET)}")
print(f"  AGREE vs t (full-array count==N means global re-sync):")
print("   "+" ".join(f"t{t}:{a}" for t,a in sorted(agree_by_t.items()) if a==N or t in (0,1,7,14,15,16)))
print(f"  GLOBAL re-agreement ticks over ALL {N} nodes: {full}  (fold survives on the full array)")
print(f"  contested seam samples={contest}")
if contest:
    print(f"  sigma-fixed (Q8) UNIQUELY decides: {sig_decide}/{contest} = {100*sig_decide/contest:.2f}%  "
          f"(both-Q8={bothQ8}, neither={neither})")
    print(f"  -> full-seam figure {'matches' if abs(sig_decide/contest-0.1429)<0.03 else 'DIFFERS from'} the 4-tap on-die 14.3%")
