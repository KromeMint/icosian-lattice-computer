#!/usr/bin/env python3
"""V15: phase-gated serialized readiness reports on historical H6 links."""
from service_v14 import *
from math import ceil

FRAME=53  # 7 seat + two 8-bit golden coefficients + 30 occupancy bits
PORT={}
for (s,d),(h,f,a,b) in best[1].items():
    p=next(i for i in range(30) if walk(SEEDS[d],C,i)==a)
    q=next(i for i in range(30) if walk(SEEDS[s],C,i)==b)
    PORT[s,d]=(p,q,h,f,a,b)

def next_phase(t,p):return t+(p-t)%30

def geometry():
    for (s,d),(p,q,h,f,a,b) in PORT.items():
        assert walk(a,H,h)==b
        # Ideal one-word handoff, without serialization or external delay.
        wait=(q-p-h)%30
        print('portal',s,d,'phases',p,q,'hops',h,'ideal_egress_wait',wait)
    # Check each registered portal against all 30 physical phases.
    for (s,d),(p,q,h,f,a,b) in PORT.items():
        for i in range(30):
            assert (walk(SEEDS[d],C,i)==a)==(i==p)
            assert (walk(SEEDS[s],C,i)==b)==(i==q)
    print('portal phase checks',8*30*2)

def run(width,loss,mode,zero=False,steps=40,blackout=300,bus=8):
    rng=Random(15000+width+int(loss*100)+zero);w=8;start=period(w)-17
    rx=[Receiver(d,w,start) for d in range(4)]
    tx={k:Sender(k[0],w,start) for k in links}
    base={k:tick((SEEDS[k[0]],(1,0)),C,start,w) for k in links}
    inj=[ZERO if zero else tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4)) for d in range(4)]
    ref=[(ZERO,)*4]
    for _ in range(steps):
        p=ref[-1];ref.append(tuple(QA(QA(p[d],p[prev[d]]),inj[d]) for d in range(4)))
    counts=[0]*4;events=[];seq=now=0;stats=Counter();peak=0
    sent_at={k:[-100]*120 for k in links}
    last_report={k:None for k in links};last_time={k:-120 for k in links}
    busy={k:0 for k in links}; duration=ceil(FRAME/bus)
    def ev(t,kind,s,d,tag=None,v=None):
        nonlocal seq
        seq+=1;heappush(events,(t,seq,kind,s,d,tag,v))
    def send(s,d,tag):
        q=tx[s,d];assert q.owns(tag);v=q.pending[tag[0]]
        a=tag[0];b=read_seat(s,d,a);r=min(candidates([(a,b)],'bank')[0]);assert route(a,b,r,v,'bank')==v
        stats['data']+=1;sent_at[s,d][a]=now
        if rng.random()<loss:return
        delay=rng.randint(1,8);ev(now+delay,'data',s,d,tag,v)
        if rng.randrange(4)==0:ev(now+delay+rng.randint(1,8),'data',s,d,tag,v)
    def issue(s,tag,v):
        for d in OUT[s]:tx[s,d].issue(tag,v);send(s,d,tag)
    def snapshot(s,d):
        b=rx[d];h=b.box.head(s);mask=0;t=h
        for j in range(30):
            if b.box.slots[t[0]] is not None:mask|=1<<j
            t=tick(t,C,1,w)
        return h,mask
    def report(s,d):
        k=s,d;p,q,h,f,a,b=PORT[k];assert now%30==p and walk(SEEDS[d],C,now%30)==a
        if now<busy[k]:stats['busy_skip']+=1;return
        snap=snapshot(s,d);dirty=snap!=last_report[k]
        if mode=='dirty' and not dirty and now-last_time[k]<120:stats['quiet_skip']+=1;return
        # One non-pipelined serialized frame per fiber, with distinct fibers.
        busy[k]=now+duration+h;last_report[k]=snap;last_time[k]=now
        stats['reports']+=1;stats['bits']+=FRAME;stats['fiber_ticks']+=duration+h
        stats['dirty_reports' if dirty else 'refresh_reports']+=1
        if now<blackout or rng.random()<loss:stats['report_drop']+=1;return
        arrival=busy[k]+rng.randint(1,8);delivery=next_phase(arrival,q)
        stats['egress_wait']+=delivery-arrival
        ev(delivery,'report',s,d,*snap)
        # Duplicates are delayed copies in the modeled downstream channel.
        if rng.randrange(4)==0:ev(next_phase(arrival+rng.randint(1,8),q),'report',s,d,*snap)
    for s in range(4):issue(s,tick((SEEDS[s],(1,0)),C,start,w),ZERO)
    for s,d in links:ev(PORT[s,d][0],'portal',s,d)
    while events:
        now,_,kind,s,d,tag,v=heappop(events);assert now<100000
        q=tx[s,d];b=rx[d]
        if kind=='portal':
            report(s,d)
            if counts!=[steps]*4 or any(any(p is not None for p in z.pending) for z in tx.values()):ev(now+30,'portal',s,d)
        elif kind=='report':
            assert now%30==PORT[s,d][1]
            h,valid,n=release(q,base[s,d],tag,w)
            if valid:
                base[s,d]=h;stats['released']+=n;tags,_=prefix(q,h,w)
                for j,t in enumerate(tags):
                    if not (v>>j)&1 and now-sent_at[s,d][t[0]]>=40:send(s,d,t)
            else:stats['stale_report']+=1
        else:
            status=b.receive(s,tag,v);assert status in ('accepted','duplicate','stale','ack_replay'),status
            stats['accepted']+=status=='accepted'
        for d,b in enumerate(rx):
            while counts[d]<steps and b.box.ready():
                out=tick(b.box.expected,C,1,w)
                if counts[d]+1<steps and not all(tx[d,e].free(out) for e in OUT[d]):break
                tags,vals,new=b.consume();assert new==out
                value=QA(QA(vals[0],vals[1]),inj[d]);counts[d]+=1;assert value==ref[counts[d]][d]
                if counts[d]<steps:issue(d,out,value)
        peak=max(peak,max(sum(p is not None for p in z.pending) for z in tx.values()));assert peak<=30
    assert counts==[steps]*4 and all(not b.box.occupancy() for b in rx)
    assert stats['released']==stats['accepted']==8*steps
    assert all(not any(p is not None for p in z.pending) for z in tx.values())
    print(width,loss,zero,mode,'bus',bus,'commits',sum(counts),'peak',peak,'ticks',now,dict(sorted(stats.items())),flush=True)

if __name__=='__main__':
    geometry()
    for width,loss,zero in ((127,0,False),(521,.2,False),(2048,.35,False),(16,.35,True)):
        for mode in ('periodic','dirty'):run(width,loss,mode,zero)
    for mode in ('periodic','dirty'):run(127,.2,mode,bus=1)
