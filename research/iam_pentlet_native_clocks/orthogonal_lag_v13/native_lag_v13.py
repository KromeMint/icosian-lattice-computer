#!/usr/bin/env python3
"""Cumulative geometric head and occupancy reports; generic quaternion workload."""
from probe_v12 import Sender, Receiver, DEP, OUT, SEEDS, C, tick, period, ZERO, QA, read_seat, route, candidates
from random import Random
from collections import Counter
from heapq import heappush, heappop


def prefix(q, head, w):
    tags=[]
    while len(tags)<30 and q.owns(head):
        tags.append(head);head=tick(head,C,1,w)
    return tags,head


def release(q, base, head, w):
    tags,end=prefix(q,base,w)
    positions=tags+[end]
    if head not in positions:return base,False,0
    n=positions.index(head)
    for t in tags[:n]:assert q.ack(t)
    return head,True,n


def run(width,loss,mode,zero=False,steps=100,blackout=1200):
    rng=Random(13000+width+int(loss*100)+zero);w=8;start=period(w)-17
    rx=[Receiver(d,w,start) for d in range(4)]
    tx={(s,d):Sender(s,w,start) for s in range(4) for d in OUT[s]}
    base={k:tick((SEEDS[k[0]],(1,0)),C,start,w) for k in tx}
    inj=[ZERO if zero else tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4)) for d in range(4)]
    ref=[(ZERO,)*4]
    for _ in range(steps):
        p=ref[-1];ref.append(tuple(QA(QA(p[d],p[(d-1)%4]),inj[d]) for d in range(4)))
    counts=[0]*4;events=[];seq=now=0;stats=Counter();peak=0
    sent_at={k:[-100]*120 for k in tx}
    def ev(t,kind,s,d,tag,v=None):
        nonlocal seq
        seq+=1;heappush(events,(t,seq,kind,s,d,tag,v))
    def packet(kind,s,d,tag,v=None):
        stats[kind]+=1
        if kind in ('ack','report') and now<blackout:return
        if rng.random()<loss:return
        delay=rng.randint(1,8);ev(now+delay,kind,s,d,tag,v)
        if rng.randrange(4)==0:ev(now+delay+rng.randint(1,8),kind,s,d,tag,v)
    def send(s,d,tag):
        q=tx[s,d];assert q.owns(tag);v=q.pending[tag[0]]
        a=tag[0];b=read_seat(s,d,a);r=min(candidates([(a,b)],'bank')[0])
        assert route(a,b,r,v,'bank')==v
        packet('data',s,d,tag,v);sent_at[s,d][tag[0]]=now
    def issue(s,tag,v):
        for d in OUT[s]:tx[s,d].issue(tag,v);send(s,d,tag)
    for s in range(4):issue(s,tick((SEEDS[s],(1,0)),C,start,w),ZERO)
    ev(20,'poll',0,0,None)
    while events:
        now,_,kind,s,d,tag,v=heappop(events);assert now<100000
        q=tx.get((s,d));b=rx[d]
        if kind=='poll':
            for (u,e),z in tx.items():
                if not any(p is not None for p in z.pending):continue
                if mode!='seat':packet('query',u,e,base[u,e])
                else:
                    for t in z.ent:
                        if t is not None and z.owns(t):packet('query',u,e,t)
            if counts!=[steps]*4 or any(any(p is not None for p in z.pending) for z in tx.values()):ev(now+20,'poll',0,0,None)
        elif kind=='query':
            if mode!='seat':
                h=b.box.head(s);mask=0;t=h
                for j in range(30):
                    if b.box.slots[t[0]] is not None:mask|=1<<j
                    t=tick(t,C,1,w)
                packet('report',s,d,h,mask)
            elif b.last[tag[0]]==tag:packet('ack',s,d,tag)
            elif b.box.classify(s,tag)=='eligible' and b.box.slots[tag[0]] is None:packet('missing',s,d,tag)
        elif kind=='report':
            h,valid,n=release(q,base[s,d],tag,w)
            if valid:
                base[s,d]=h;stats['released']+=n
                tags,_=prefix(q,h,w)
                for j,t in enumerate(tags):
                    if not (v>>j)&1 and (mode!='guard' or now-sent_at[s,d][t[0]]>=40):send(s,d,t)
            else:stats['stale_report']+=1
        elif kind=='ack':stats['released']+=q.ack(tag)
        elif kind=='missing':
            if q.owns(tag):send(s,d,tag)
        else:
            status=b.receive(s,tag,v);assert status in ('accepted','duplicate','stale','ack_replay'),status
            stats['accepted']+=status=='accepted'
        for d,b in enumerate(rx):
            while counts[d]<steps and b.box.ready():
                out=tick(b.box.expected,C,1,w)
                if counts[d]+1<steps and not all(tx[d,e].free(out) for e in OUT[d]):break
                tags,vals,new=b.consume();assert new==out
                if mode=='seat':
                    for src,t in zip(DEP[d],tags):packet('ack',src,d,t)
                value=QA(QA(vals[0],vals[1]),inj[d]);counts[d]+=1
                assert value==ref[counts[d]][d]
                if counts[d]<steps:issue(d,out,value)
        peak=max(peak,max(sum(p is not None for p in z.pending) for z in tx.values()));assert peak<=30
    assert counts==[steps]*4 and all(not b.box.occupancy() for b in rx)
    assert stats['released']==stats['accepted']==8*steps
    assert all(not any(p is not None for p in z.pending) for z in tx.values())
    control=sum(stats[k] for k in ('query','report','ack','missing'))
    print(width,loss,zero,mode,'commits',sum(counts),'data',stats['data'],'control',control,'peak',peak,'ticks',now,dict(sorted(stats.items())),flush=True)


def controls():
    w=8;s=0;start=period(w)-17;q=Sender(s,w,start);b=tick((SEEDS[s],(1,0)),C,start,w)
    t=b
    for j in range(30):q.issue(t,ZERO);t=tick(t,C,1,w)
    assert release(q,b,tick(t,C,1,w),w)==(b,False,0)
    h,ok,n=release(q,b,t,w);assert (h,ok,n)==(t,True,30)
    assert release(q,h,b,w)==(h,False,0)
    assert release(q,h,h,w)==(h,True,0)
    assert tick(h,C,period(w),w)==h
    print('controls: full 30-credit release across wrap, future/stale rejection, duplicate head, full-period alias')

if __name__=='__main__':
    controls()
    for width,loss,zero in ((127,0,False),(521,.2,False),(2048,.35,False),(16,.35,True)):
        for mode in ('seat','head','guard'):run(width,loss,mode,zero)
