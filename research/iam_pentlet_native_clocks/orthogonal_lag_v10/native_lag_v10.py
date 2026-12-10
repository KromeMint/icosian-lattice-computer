#!/usr/bin/env python3
"""Seat-credit ownership + V7 reservoir + V9 routing, staged software model."""
from native_lag_v7 import Seats, SEEDS, C, tick, period, ZERO, QA, qm, V, INV, Z
from native_lag_v9 import candidates, grants, prod, conj, sig, canon, S, U, dot
from random import Random
from collections import Counter
from heapq import heappush, heappop


def route(a,b,r,raw,mode):
    A,B=canon(V[a],1),canon(V[b],1);p=canon(raw,1)
    shadow=mode=='bank' and r>=120
    if shadow:
        A,B,p=sig(A),sig(B),sig(p);R=canon(S[r-120],1)
    else:R=canon(U[r],1)
    assert dot(A[0],R[0])==dot(B[0],R[0])==Z
    x=prod(A,p);y=prod(prod(R,conj(A)),x);z=prod(prod(B,conj(R)),y)
    out=prod(conj(B),z)
    if shadow:out=sig(out)
    assert out==canon(raw,1)
    q,d=out;assert d<=1
    return tuple((a<<(1-d),b<<(1-d)) for a,b in q)


class Plate:
    def __init__(self,start,w=8):
        self.w=w;self.box=Seats(0,range(4),w,29,start)
        self.state=['free']*120;self.tag=[None]*120;self.owner=[None]*120
        self.stats=Counter()
        for s in range(4):
            for j in range(30):
                tag=tick((SEEDS[s],(1,0)),C,start+j,w);i=tag[0]
                assert self.tag[i] is None
                self.tag[i]=tag;self.owner[i]=s
    def send(self,s,tag):
        i=tag[0]
        if self.owner[i]!=s or self.tag[i]!=tag or self.state[i]!='free':return False
        self.state[i]='flight';self.stats['send']+=1;return True
    def arrive(self,s,tag,raw):
        i=tag[0]
        if self.owner[i]!=s or self.tag[i]!=tag or self.state[i] not in ('flight','resident'):
            self.stats['rejected_data']+=1;return False
        st=self.box.batch([(s,tag,raw)])[0]
        if st=='conflict':self.stats['conflict']+=1;return False
        if self.state[i]=='flight':assert st=='accepted';self.state[i]='resident'
        else:assert st=='duplicate';self.stats['duplicate_data']+=1
        return True
    def consume(self):
        tags=[self.box.head(s) for s in range(4)]
        assert all(self.state[t[0]]=='resident' for t in tags)
        values,_=self.box.take()
        for t in tags:self.state[t[0]]='returning'
        return tags,values
    def returned(self,s,tag):
        i=tag[0]
        if self.owner[i]!=s or self.tag[i]!=tag or self.state[i]!='returning':
            self.stats['rejected_return']+=1;return False
        self.tag[i]=tick(tag,C,30,self.w);self.state[i]='free';return True
    def check(self):
        assert sum(Counter(self.state).values())==120
        assert all(Counter(self.state[i] for i in range(120) if self.owner[i]==s).total()==30 for s in range(4))
        for i,st in enumerate(self.state):
            assert (self.box.slots[i] is not None)==(st=='resident')
            assert self.tag[i][0]==i


def controls():
    b=Plate(0);t=b.box.head(0);v=((2,0),Z,Z,Z)
    assert b.send(0,t) and not b.send(0,t)
    assert b.arrive(0,t,ZERO) and b.arrive(0,t,ZERO)
    assert not b.arrive(0,t,v) and not b.box.ready()
    assert not b.returned(0,t);b.check()
    b=Plate(0);ts=[b.box.head(s) for s in range(4)]
    for s,t in enumerate(ts):assert b.send(s,t) and b.arrive(s,t,ZERO)
    tags,vals=b.consume();assert vals==[ZERO]*4
    t=tags[0];n=tick(t,C,30,b.w)
    assert not b.send(0,n) and not b.arrive(0,t,ZERO)
    assert b.returned(0,t) and not b.returned(0,t)
    assert b.send(0,n) and not b.returned(0,t) and not b.arrive(0,t,ZERO)
    assert not b.arrive(1,n,ZERO);b.check()
    assert tick(n,C,period(b.w),b.w)==n
    print('controls: conflict, missing input, duplicate credit, premature return, old cycle, wrong owner, full-period alias')


def run(width,mode,seam,zero=False):
    rng=Random(10100+width+seam+zero);w=8;start=period(w)-17;count=150
    b=Plate(start,w);ports=list(range(120));rng.shuffle(ports)
    nexttag=[b.box.head(s) for s in range(4)];issued=[0]*4;events=[];seq=0;now=0;commits=0
    base=[tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4)) for s in range(4)]
    def value(s,g):return ZERO if zero else tuple((a*(g+1),c*(g+1)) for a,c in base[s])
    def event(t,kind,s,tag,v):
        nonlocal seq
        seq+=1;heappush(events,(t,seq,kind,s,tag,v))
    batches=peak=overflow=blocked=ungranted=0
    while commits<count or events:
        now+=1;assert now<50000
        while events and events[0][0]<=now:
            _,_,kind,s,tag,v=heappop(events)
            if kind=='data':b.arrive(s,tag,v)
            else:b.returned(s,tag)
        while b.box.ready():
            tags,vals=b.consume();assert vals==[value(s,commits) for s in range(4)]
            commits+=1
            for s,t in enumerate(tags):
                delay=rng.randint(1,35);event(now+delay,'return',s,t,None)
                if rng.randrange(3)==0:event(now+delay+rng.randint(1,100),'return',s,t,None)
        requests=[]
        for s in range(4):
            tag=nexttag[s]
            for g in range(issued[s],min(count,issued[s]+30)):
                i=tag[0]
                if b.state[i]!='free' or b.tag[i]!=tag:blocked+=1;break
                requests.append((s,tag,g));tag=tick(tag,C,1,w)
        if requests:
            pairs=[(ports[t[0]],t[0]) for s,t,g in requests]
            g=grants(pairs,candidates(pairs,mode),now);chosen={};used=0
            for i,r in g.items():
                if mode=='bank' and r>=120:
                    if used==seam:continue
                    used+=1
                chosen[i]=r
            # Only a contiguous source prefix may issue. No held relay after batch.
            for i,(s,tag,k) in enumerate(requests):
                if i not in chosen or k!=issued[s]:continue
                r=chosen[i];assert b.send(s,tag)
                raw=value(s,k);out=route(*pairs[i],r,raw,mode);assert out==raw
                delay=rng.randint(1,45);event(now+delay,'data',s,tag,out)
                if rng.randrange(3)==0:event(now+delay+rng.randint(1,100),'data',s,tag,out)
                issued[s]+=1;nexttag[s]=tick(tag,C,1,w)
                overflow+=mode=='bank' and r>=120
            ungranted+=len(requests)-len(chosen);batches+=1
        b.check();peak=max(peak,b.box.occupancy())
    assert commits==count and issued==[count]*4 and b.state==['free']*120
    print(width,mode,seam,'zero',zero,'commits',commits,'transfers',b.stats['send'],'overflow',overflow,'peak',peak,'blocked',blocked,'ungranted',ungranted,'batches',batches,'ticks',now,'duplicate_data',b.stats['duplicate_data'],'rejected_data',b.stats['rejected_data'],'rejected_return',b.stats['rejected_return'])


def full_plate():
    # One fixed full-load permutation deliberately excludes original relay 0.
    from native_lag_v7 import N
    near=sorted(N[0]);far=sorted(set(range(120))-N[0]);ports=list(range(120))
    for a,b in zip(near,far):ports[a]=b;ports[b]=a
    for seam in (0,1,4,8,120):
        b=Plate(0);pending=list(range(120));rounds=overflow=0;first=0
        while pending:
            pairs=[(ports[i],i) for i in pending];g=grants(pairs,candidates(pairs,'bank'),rounds)
            chosen={};used=0
            for j,r in g.items():
                if r>=120:
                    if used>=seam:continue
                    used+=1
                chosen[j]=r
            assert chosen
            if not rounds:first=len(chosen)
            for j,r in chosen.items():
                i=pending[j];tag=b.tag[i];src=b.owner[i];raw=((2*(i+1),-2*i),Z,Z,Z)
                assert b.send(src,tag) and b.arrive(src,tag,route(*pairs[j],r,raw,'bank'))
            pending=[i for j,i in enumerate(pending) if j not in chosen]
            overflow+=used;rounds+=1;b.check()
        assert b.box.occupancy()==120
        for k in range(30):
            tags,values=b.consume()
            assert values==[((2*(t[0]+1),-2*t[0]),Z,Z,Z) for t in tags]
            for src,t in enumerate(tags):assert b.returned(src,t)
        b.check();assert b.state==['free']*120
        print('full_plate seam',seam,'first_batch',first,'batches',rounds,'overflow',overflow,'exact',120)


if __name__=='__main__':
    controls();full_plate()
    for width,mode,seam,zero in [(16,'base',0,False),(127,'direct',0,False),(521,'bank',1,False),(2048,'bank',8,False),(16,'bank',0,True)]:run(width,mode,seam,zero)
