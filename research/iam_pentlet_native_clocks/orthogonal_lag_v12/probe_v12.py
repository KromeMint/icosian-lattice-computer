#!/usr/bin/env python3
"""Compare full-payload retries with small seat-status queries."""
from native_lag_v11 import Sender, Seats, SEEDS, C, tick, period, ZERO, QA, read_seat, route, candidates
from random import Random
from collections import Counter
from heapq import heappush, heappop

DEP=tuple((d,(d-1)%4) for d in range(4))
OUT=tuple((s,(s+1)%4) for s in range(4))

class Receiver:
    def __init__(self,d,w,start):
        self.box=Seats(d,DEP[d],w,29,start); self.last=[None]*120
    def receive(self,s,tag,v):
        if s not in self.box.sources:return 'source'
        if self.last[tag[0]]==tag:return 'ack_replay'
        return self.box.batch([(s,tag,v)])[0]
    def consume(self):
        tags=[self.box.head(s) for s in self.box.sources]
        vals,new=self.box.take()
        for t in tags:self.last[t[0]]=t
        return tags,vals,new

def run(width,loss,blackout,zero=False,steps=100,probe=True):
    rng=Random(12000+width+int(loss*100)+zero);w=8;start=period(w)-17
    rx=[Receiver(d,w,start) for d in range(4)]
    tx={(s,d):Sender(s,w,start) for s in range(4) for d in OUT[s]}
    inj=[ZERO if zero else tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4)) for d in range(4)]
    ref=[(ZERO,)*4]
    for _ in range(steps):
        p=ref[-1];ref.append(tuple(QA(QA(p[d],p[(d-1)%4]),inj[d]) for d in range(4)))
    counts=[0]*4;events=[];seq=now=0;stats=Counter();peak=0;pre=None
    def event(t,kind,s,d,tag,v=None):
        nonlocal seq
        seq+=1;heappush(events,(t,seq,kind,s,d,tag,v))
    def packet(kind,s,d,tag,v=None):
        stats[kind+'_attempt']+=1
        if kind=='ack' and now<blackout:
            stats['blackout_drop']+=1;return
        if rng.random()<loss:stats[kind+'_drop']+=1;return
        delay=rng.randint(1,8);event(now+delay,kind,s,d,tag,v)
        if rng.randrange(4)==0:event(now+delay+rng.randint(1,8),kind,s,d,tag,v)
    def send(s,d,tag):
        q=tx[s,d];assert q.owns(tag);v=q.pending[tag[0]]
        a=tag[0];b=read_seat(s,d,a);r=rng.choice(sorted(candidates([(a,b)],'bank')[0]))
        assert route(a,b,r,v,'bank')==v;stats['route']+=1
        packet('data',s,d,tag,v)
        if not probe:event(now+20,'retry',s,d,tag)
    def issue(s,tag,v):
        for d in OUT[s]:
            tx[s,d].issue(tag,v);send(s,d,tag)
            if probe:event(now+20,'retry',s,d,tag)
    for s in range(4):issue(s,tick((SEEDS[s],(1,0)),C,start,w),ZERO)
    while events:
        now,_,kind,s,d,tag,v=heappop(events);assert now<100000
        if blackout and now>=blackout and pre is None:pre=counts.copy()
        if kind=='retry':
            if tx[s,d].owns(tag):
                stats['retry']+=1
                if probe:
                    packet('query',s,d,tag);event(now+20,'retry',s,d,tag)
                else:send(s,d,tag)
        elif kind=='ack':stats['ack_accept' if tx[s,d].ack(tag) else 'ack_stale']+=1
        elif kind=='query':
            b=rx[d];i=tag[0]
            if b.last[i]==tag:packet('ack',s,d,tag)
            elif b.box.classify(s,tag)=='eligible' and b.box.slots[i] is None and not b.box.poison[i]:packet('missing',s,d,tag)
            else:stats['query_no_payload_needed']+=1
        elif kind=='missing':
            if tx[s,d].owns(tag):send(s,d,tag)
        else:
            status=rx[d].receive(s,tag,v);stats[status]+=1
            if status=='ack_replay':packet('ack',s,d,tag)
            else:assert status in ('accepted','duplicate','stale'),status
        order=list(range(4));rng.shuffle(order)
        for d in order:
            box=rx[d].box
            while counts[d]<steps and box.ready():
                out=tick(box.expected,C,1,w)
                if counts[d]+1<steps and not all(tx[d,e].free(out) for e in OUT[d]):
                    stats['blocked']+=1;break
                tags,q,new=rx[d].consume();assert new==out
                for src,t in zip(DEP[d],tags):packet('ack',src,d,t)
                v=QA(QA(q[0],q[1]),inj[d]);counts[d]+=1
                assert v==ref[counts[d]][d];stats['commit']+=1
                if counts[d]<steps:issue(d,out,v)
        for link,q in tx.items():
            n=sum(v is not None for v in q.pending);assert n<=30;peak=max(peak,n)
    assert counts==[steps]*4 and not any(r.box.occupancy() for r in rx)
    assert all(v is None for q in tx.values() for v in q.pending)
    assert stats['ack_accept']==stats['accepted']==8*steps
    if blackout:assert pre is not None and all(k<=29 for k in pre)
    print(width,loss,blackout,zero,'pre',pre,'peak',peak,'ticks',now,dict(sorted(stats.items())),flush=True)

if __name__=='__main__':
    for width,loss,zero in ((127,0,False),(521,.2,False),(2048,.35,False),(16,.35,True)):
        run(width,loss,1200,zero,probe=True)
