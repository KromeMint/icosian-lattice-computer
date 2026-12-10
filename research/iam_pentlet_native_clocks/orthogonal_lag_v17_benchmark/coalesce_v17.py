#!/usr/bin/env python3
"""One report register per link, cumulative head/occupancy coalescence."""
from bench_v17 import v,s,perf_counter

s=s.replace('busy={k:0 for k in links};','hold={};busy={k:0 for k in links};')
s=s.replace('heappush(events,(t,seq,kind,s,d,tag,v))','heappush(events,(t,kind==\'flush\',seq,kind,s,d,tag,v))')
s=s.replace("ev(delivery,'report',s,d,*snap)","ev(arrival,'arrival',s,d,*snap)")
s=s.replace("ev(next_phase(arrival+rng.randint(1,8),q),'report',s,d,*snap)","ev(arrival+rng.randint(1,8),'arrival',s,d,*snap)")
s=s.replace('now,_,kind,s,d,tag,v=heappop(events);','now,_,_,kind,s,d,tag,v=heappop(events);')
s=s.replace("if kind=='portal':\n",'''if kind=='arrival':
            k=s,d;tags,end=prefix(q,base[k],w);positions=tags+[end]
            if tag not in positions:stats['invalid_arrival']+=1;continue
            if k not in hold:
                hold[k]=(tag,v);ev(next_phase(now,PORT[k][1]),'flush',s,d)
            else:
                old,mask=hold[k];assert old in positions
                if positions.index(tag)>positions.index(old):hold[k]=(tag,v)
                elif tag==old:hold[k]=(tag,mask|v)
                stats['coalesced']+=1
            stats['peak_hold']=max(stats['peak_hold'],len(hold));continue
        if kind=='flush':
            tag,v=hold.pop((s,d));kind='report';stats['egress_frames']+=1
        if kind=='portal':
''')
s=s.replace('assert counts==[steps]*4 and all(not b.box.occupancy() for b in rx)','assert not hold and counts==[steps]*4 and all(not b.box.occupancy() for b in rx)')
exec(s,v.__dict__)

if __name__=='__main__':
    v.OFFSETS,ports=v.optimize(8,True);v.PORT.clear();v.PORT.update(ports)
    for width,loss,steps,blackout,zero,seed in ((128,0,2000,1200,False,44),(128,.2,100,300,False,11),(128,.2,100,300,False,22),(128,.2,100,300,False,33),(2048,.5,100,1200,False,55),(2048,.5,100,1200,False,66),(2048,.5,100,1200,False,77),(16,.35,100,1200,True,88),(4096,0,100,300,False,99)):
        t=perf_counter();ticks,peak,stats,bits=v.run(width,loss,'periodic',zero,steps,blackout,8,seed)
        print('COALESCE',width,loss,steps,blackout,zero,seed,'ticks',ticks,'peak',peak,'data',stats['data'],'reports',stats['reports'],'busy',stats['fiber_ticks'],'released',stats['released'],'output_bits',bits,'merged',stats.get('coalesced',0),'egress',stats['egress_frames'],'invalid',stats.get('invalid_arrival',0),'peak_hold',stats['peak_hold'],'wall_s',round(perf_counter()-t,4),flush=True)
