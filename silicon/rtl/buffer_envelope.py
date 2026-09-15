#!/usr/bin/env python3
# Buffer-envelope search for enumeration-via-dynamic-memory (mirrors sieve_enum_core.sv exactly).
# Sweeps recall-lag L, drain-width W, and window; reports the min shell DEPTH needed (=peak per-spoke
# occupancy), peak enqueue->recall latency, losslessness, and whether occupancy is window-independent.
# Semantics per tick match the RTL: pop-before-push; drain enabled once tick>=L (RUN) and through DRAIN.
from collections import deque

SEEDS = [31,7,11,13,17,19,23,29]

def survivor_stream(nmax):
    n=list(SEEDS); c7=[x%7 for x in n]; c11=[x%11 for x in n]; c13=[x%13 for x in n]
    while any(x<nmax for x in n):
        surv=[]
        for g in range(8):
            if n[g]<nmax:
                strike=(c7[g]==0 and n[g]!=7) or (c11[g]==0 and n[g]!=11) or (c13[g]==0 and n[g]!=13)
                if not strike: surv.append((g, n[g]-2))
        yield surv
        for g in range(8):
            if n[g]<nmax:
                n[g]+=30
                c7[g]=(c7[g]-5) if c7[g]>=5 else c7[g]+2
                c11[g]=(c11[g]-3) if c11[g]>=3 else c11[g]+8
                c13[g]=(c13[g]-9) if c13[g]>=9 else c13[g]+4

def simulate(nmax, L, W, DEPTH=10**9):
    fifo=[deque() for _ in range(8)]           # each entry = enqueue tick
    gen_cnt=3; drained=3; chk_gen=2; chk_drn=2 # seed 2,3,5
    per_spoke_max=0; total_max=0; lat_max=0; drops=0
    rr=0
    stream=list(survivor_stream(nmax)); ngen=len(stream)
    tick=0; gi=0
    # run through generation, then drain-only until empty
    while gi<ngen or any(fifo):
        drain_en = (tick>=L) or (gi>=ngen)     # RUN after L, or DRAIN phase
        # ---- drain (pop-before-push), up to W pops, round-robin over non-empty spokes ----
        if drain_en:
            popped=0; scanned=0
            g=rr
            while popped<W and scanned<8:
                if fifo[g]:
                    etk=fifo[g].popleft(); drained+=1
                    lat=tick-etk
                    if lat>lat_max: lat_max=lat
                    popped+=1
                g=(g+1)%8; scanned+=1
            rr=(rr+1)%8
        # ---- enqueue this tick's survivors ----
        if gi<ngen:
            for (g,idx) in stream[gi]:
                gen_cnt+=1; chk_gen^=idx
                if len(fifo[g])<DEPTH:
                    fifo[g].append(tick)
                    chk_drn^=idx        # will be recalled -> counts toward drained checksum in RTL; here track set
                else:
                    drops+=1
            gi+=1
        # ---- occupancy after this tick ----
        ps=max((len(f) for f in fifo), default=0)
        tot=sum(len(f) for f in fifo)
        if ps>per_spoke_max: per_spoke_max=ps
        if tot>total_max: total_max=tot
        tick+=1
    lossless = (drained==gen_cnt) and (drops==0)
    return dict(gen=gen_cnt, drained=drained, drops=drops,
                depth_min=per_spoke_max, total_max=total_max, lat_max=lat_max,
                ticks=tick, lossless=lossless)

if __name__=="__main__":
    print("gen rate (survivors/tick) avg = 1661/288 = %.3f  (spokes=8)\n" % (1661/288))
    print("=== A) DEPTH & latency vs recall-lag L  (W=8 matched drain), two windows ===")
    print(f"{'L':>4} {'win':>8} {'depth_min':>9} {'lat_max':>8} {'lossless':>8}")
    for L in [0,15,30,60,120]:
        for nmax in [8642, 300002]:
            r=simulate(nmax,L,8)
            print(f"{L:>4} {nmax:>8} {r['depth_min']:>9} {r['lat_max']:>8} {str(r['lossless']):>8}")
    print("\n=== B) sustained-drain floor: vary drain-width W (L=30), does occupancy stay bounded? ===")
    print(f"{'W':>3} {'win8642_depth':>13} {'win300k_depth':>13} {'grows?':>7} {'lossless300k':>12}")
    for W in [8,7,6,5,4,2,1]:
        a=simulate(8642,30,W); b=simulate(300002,30,W)
        grows = b['depth_min'] > a['depth_min']+2
        print(f"{W:>3} {a['depth_min']:>13} {b['depth_min']:>13} {str(grows):>7} {str(b['lossless']):>12}")
    print("\n=== C) far-window window-independence (W=8, L=30) ===")
    prev=None
    for nmax in [8642,30002,300002,3000002]:
        r=simulate(nmax,30,8)
        print(f"win={nmax:>8}  depth_min={r['depth_min']}  lat_max={r['lat_max']}  drained={r['drained']}  lossless={r['lossless']}")
