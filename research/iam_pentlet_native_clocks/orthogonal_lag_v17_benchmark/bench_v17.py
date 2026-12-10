#!/usr/bin/env python3
"""V16 audit: paired per-link random streams, independent integer oracle, portal occupancy."""
import run_v16 as v
import phase_v15 as p
from portal_opt_v15 import optimize as old_opt
from pathlib import Path
from time import perf_counter
from itertools import product
from collections import Counter
from random import Random
import inspect

# Instrument a copy of the actual V16 harness, not its source file.
s=inspect.getsource(v.run).replace('bus=8):','bus=8,seed=0):')
s=s.replace('rng=Random(15000+width+int(loss*100)+zero);','rng=Random(seed); data_rng={k:Random(seed*1000+10*k[0]+k[1]) for k in links}; report_rng={k:Random(seed*1000+100+10*k[0]+k[1]) for k in links};')
s=s.replace('2*rng.getrandbits(width),-2*rng.getrandbits(width)','2*rng.randrange(-(1<<width),1<<width),2*rng.randrange(-(1<<width),1<<width)')
s=s.replace('p=ref[-1];ref.append(tuple(QA(QA(p[d],p[prev[d]]),inj[d]) for d in range(4)))','p=ref[-1];ref.append(tuple(tuple(tuple(p[d][j][k]+p[prev[d]][j][k]+inj[d][j][k] for k in range(2)) for j in range(4)) for d in range(4)))')
s=s.replace('q=tx[s,d];assert q.owns(tag);v=q.pending[tag[0]]','rng=data_rng[s,d];q=tx[s,d];assert q.owns(tag);v=q.pending[tag[0]]')
s=s.replace('k=s,d;p,q,h,f,a,b=PORT[k]','k=s,d;rng=report_rng[k];p,q,h,f,a,b=PORT[k]')
s=s.replace('now<100000','now<1000000')
s=s.replace("print(width,loss,zero,mode,'bus',bus,'commits',sum(counts),'peak',peak,'ticks',now,dict(sorted(stats.items())),flush=True)","return now,peak,dict(stats),max(abs(x).bit_length() for q in ref[-1] for pair in q for x in pair)")
exec(s,v.__dict__)


def buffer_census(ports,bus=8):
    # All combinations of downstream delay and optional delayed duplicate for two
    # consecutive launches. Egress happens at the first matching physical phase.
    cases=0;max_frames=0;max_copies=0;colliding=0;witness=None
    for key,(a,b,h,f,_,_) in ports.items():
        duration=v.ceil(v.FRAME/bus)+h; cadence=30*v.ceil(duration/30)
        for j,k,j2,k2 in product(range(1,9),range(9),range(1,9),range(9)):
            times=[(v.next_phase(a+duration+j,b),0)]
            if k:times.append((v.next_phase(a+duration+j+k,b),0))
            times.append((v.next_phase(a+cadence+duration+j2,b),1))
            if k2:times.append((v.next_phase(a+cadence+duration+j2+k2,b),1))
            for t in set(t for t,_ in times):
                ids=[i for t0,i in times if t0==t];max_copies=max(max_copies,len(ids));max_frames=max(max_frames,len(set(ids)))
                if len(set(ids))>1:
                    colliding+=1
                    if witness is None:witness=(key,j,k,j2,k2,t)
            cases+=1
    return cases,max_frames,max_copies,colliding,witness


def main():
    regs={'V14':((0,0,0,0),dict(p.PORT)),'V15':((0,0,0,0),old_opt(8)),'V16_latency':v.optimize(8,False),'V16_hops':v.optimize(8,True)}
    for name,(_,ports) in regs.items():print('BUFFER',name,buffer_census(ports),flush=True)
    for width,loss,steps,blackout,zero,seeds,names in [
        (128,.2,100,300,False,(11,22,33),tuple(regs)),
        (128,0,2000,1200,False,(44,),('V16_hops',)),
        (2048,.5,100,1200,False,(55,66,77),('V16_hops',)),
        (16,.35,100,1200,True,(88,),('V16_hops',)),
        (4096,0,100,300,False,(99,),('V16_hops',))]:
        for seed in seeds:
            for name in names:
                v.OFFSETS,ports=regs[name];v.PORT.clear();v.PORT.update(ports)
                t=perf_counter();ticks,peak,stats,bits=v.run(width,loss,'periodic',zero,steps,blackout,8,seed)
                print('BENCH',name,width,loss,steps,blackout,zero,seed,'ticks',ticks,'peak',peak,'data',stats['data'],'reports',stats['reports'],'busy',stats['fiber_ticks'],'released',stats['released'],'output_bits',bits,'wall_s',round(perf_counter()-t,4),flush=True)

if __name__=='__main__':main()
