#!/usr/bin/env python3
"""Endpoint-local seat credits and closed-loop golden recurrence. Software model."""
from native_lag_v7 import Seats, SEEDS, C, tick, period, ZERO, QA, QN, read_seat
from native_lag_v9 import candidates
from native_lag_v10 import route
from random import Random
from collections import Counter
from heapq import heappush, heappop

DEP=((3,),(1,2),(1,),(3,0))
OUT=tuple(tuple(d for d in range(4) if s in DEP[d]) for s in range(4))

class Sender:
    def __init__(self,s,w,start):
        self.w=w; self.ent=[None]*120; self.pending=[None]*120
        for j in range(30):
            tag=tick((SEEDS[s],(1,0)),C,start+j,w); self.ent[tag[0]]=tag
    def free(self,tag):
        i=tag[0]; return self.ent[i]==tag and self.pending[i] is None
    def issue(self,tag,value):
        assert self.free(tag); self.pending[tag[0]]=value
    def ack(self,tag):
        i=tag[0]
        if not self.owns(tag):return False
        self.pending[i]=None; self.ent[i]=tick(tag,C,30,self.w); return True
    def owns(self,tag):
        i=tag[0]; return self.ent[i]==tag and self.pending[i] is not None

class Receiver:
    def __init__(self,d,w,start):
        self.box=Seats(d,DEP[d],w,29,start); self.last=[None]*120
    def receive(self,s,tag,value):
        if s not in self.box.sources:return 'source'
        if self.last[tag[0]]==tag:return 'ack_replay'
        return self.box.batch([(s,tag,value)])[0]
    def consume(self):
        tags=[self.box.head(s) for s in self.box.sources]
        vals,new=self.box.take()
        for t in tags:self.last[t[0]]=t
        return tags,vals,new

def run(width,mode,loss,zero=False,steps=150,seed=11011,permanent=False):
    rng=Random(seed+width); w=8; start=period(w)-17
    rx=[Receiver(d,w,start) for d in range(4)]
    tx={(s,d):Sender(s,w,start) for s in range(4) for d in OUT[s]}
    P=ZERO if zero else tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4))
    ref=[(ZERO,)*4]; a=b=ZERO
    for _ in range(steps):
        a,b=QA(QA(a,b),P),QA(a,P);ref.append((a,b,QA(a,QN(b)),QA(a,b)))
    counts=[0]*4; events=[]; seq=0; now=0; stats=Counter(); peak_rx=peak_tx=0
    def event(t,kind,s,d,tag,val=None):
        nonlocal seq
        seq+=1;heappush(events,(t,seq,kind,s,d,tag,val))
    def packet(kind,s,d,tag,val=None):
        stats[kind+'_attempt']+=1
        if permanent and kind=='data' and (s,d)==(3,0):
            stats['data_drop']+=1;return
        if rng.random()<loss:
            stats[kind+'_drop']+=1;return
        delay=rng.randint(1,90)
        event(now+delay,kind,s,d,tag,val)
        if rng.randrange(4)==0:event(now+delay+rng.randint(1,90),kind,s,d,tag,val)
    def transmit(s,d,tag):
        q=tx[s,d];assert q.owns(tag);v=q.pending[tag[0]]
        a=tag[0];b=read_seat(s,d,a);opts=candidates([(a,b)],mode)[0]
        r=rng.choice(sorted(opts));out=route(a,b,r,v,mode);assert out==v
        stats['exact_route']+=1;stats['shadow_route']+=mode=='bank' and r>=120
        packet('data',s,d,tag,out);event(now+100,'retry',s,d,tag)
    def issue(s,tag,v):
        for d in OUT[s]:
            tx[s,d].issue(tag,v);transmit(s,d,tag)
    for s in range(4):issue(s,tick((SEEDS[s],(1,0)),C,start,w),ZERO)
    while events:
        now,_,kind,s,d,tag,val=heappop(events)
        if now>200000:break
        if kind=='retry':
            if tx[s,d].owns(tag):stats['retry']+=1;transmit(s,d,tag)
        elif kind=='ack':
            stats['ack_accept' if tx[s,d].ack(tag) else 'ack_stale']+=1
        else:
            status=rx[d].receive(s,tag,val);stats[status]+=1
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
                v=(QA(q[0],P) if d==0 else QA(QA(q[0],q[1]),P) if d==1 else q[0] if d==2 else QA(QA(q[0],q[1]),QA(P,P)))
                counts[d]+=1;assert v==ref[counts[d]][d];stats['commit']+=1
                if counts[d]<steps:issue(d,out,v)
        peak_rx=max(peak_rx,sum(r.box.occupancy() for r in rx))
        peak_tx=max(peak_tx,sum(sum(v is not None for v in q.pending) for q in tx.values()))
        if permanent and counts[1]==counts[2]==steps and now>5000:break
    if permanent:
        assert counts[0]==0 and counts[3]==1 and counts[1]==counts[2]==steps
        assert any(v is not None for v in tx[3,0].pending)
        print('permanent-loss control: affected component stalled, independent component completed',counts,flush=True);return
    assert counts==[steps]*4 and not any(r.box.occupancy() for r in rx)
    assert all(v is None for q in tx.values() for v in q.pending)
    assert stats['ack_accept']==6*steps and stats['accepted']==6*steps
    print(width,mode,'loss',loss,'zero',zero,'ticks',now,'peak_rx',peak_rx,'peak_tx',peak_tx,dict(sorted(stats.items())),flush=True)

if __name__=='__main__':
    for width,mode,loss,zero in ((16,'base',0,False),(127,'direct',.1,False),(521,'bank',.2,False),(2048,'bank',.35,False),(16,'bank',.35,True)):
        run(width,mode,loss,zero)
    run(16,'base',0,steps=10,permanent=True)
