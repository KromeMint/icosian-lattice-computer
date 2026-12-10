#!/usr/bin/env python3
"""Out-of-order causal matching of generic golden payloads, software model."""
from native_lag_v5 import *
from collections import Counter

class Inbox:
    def __init__(self, sources, seed, motion, w, window):
        assert 0 < 2*window < period(w)
        self.expected=seed; self.motion=motion; self.w=w; self.window=window
        self.pending={s:{} for s in sources}; self.stats=Counter()
    def put(self,s,tag,val):
        if age(self.expected,tag,self.motion,self.w,self.window) is None:
            status='stale' if age(tag,self.expected,self.motion,self.w,self.window) is not None else 'outside'
        elif tag in self.pending[s]:
            status='duplicate' if self.pending[s][tag]==val else 'conflict'
        else:
            self.pending[s][tag]=val; status='accepted'
            if tag!=self.expected:self.stats['early']+=1
        self.stats[status]+=1; return status
    def ready(self):return all(self.expected in p for p in self.pending.values())
    def take(self):
        assert self.ready()
        vals=[p.pop(self.expected) for p in self.pending.values()]
        self.expected=tick(self.expected,self.motion,1,self.w)
        return vals,self.expected

def controls():
    w=7; seed=(SEEDS[0],(1,0)); win=12; z=(Z,)*4; one=((2,0),Z,Z,Z)
    tags=[tick(seed,C,i,w) for i in range(16)]; b=Inbox((0,1),seed,C,w,win)
    assert b.put(0,tags[1],z)=='accepted' and not b.ready()
    assert b.put(0,tags[1],z)=='duplicate'
    assert b.put(0,tags[1],one)=='conflict'
    assert b.put(0,tags[13],z)=='outside'
    assert b.put(1,tags[1],z)=='accepted' and not b.ready()
    assert b.put(0,tags[0],z)=='accepted' and not b.ready()
    assert b.put(1,tags[0],z)=='accepted' and b.ready()
    assert b.take()==([z,z],tags[1]) and b.take()==([z,z],tags[2])
    assert b.put(1,tags[0],z)=='stale'
    alias=Inbox((0,),seed,C,w,win)
    assert tick(seed,C,period(w),w)==seed
    assert alias.put(0,tick(seed,C,period(w),w),z)=='accepted'
    rng=Random(6001); checked=peak=0
    for start in (0,29,30,period(w)-5):
        s=tick(seed,C,start,w); b=Inbox((0,1),s,C,w,win)
        packets=[(j,tick(s,C,i,w),z) for j in (0,1) for i in range(win+1)]*2
        rng.shuffle(packets); commits=0
        for j,tag,val in packets:
            assert b.put(j,tag,val) in ('accepted','duplicate','stale')
            peak=max(peak,sum(map(len,b.pending.values())))
            while b.ready():
                vals,out=b.take(); commits+=1
                assert vals==[z,z] and out==tick(s,C,commits,w)
            checked+=1
        assert commits==win+1 and not any(b.pending.values())
    print('controls',checked,'peak',peak,'conflict/outside/stale/wrap-alias controls passed')

def run(width,mode,steps=80,w=16):
    rng=Random(6077+width+mode); lanes=choose_lanes(True)
    clocks=[(x,(1,0)) for x,_,_,_ in lanes]; motion=[m for _,_,m,_ in lanes]
    seed=(SEEDS[0],(1,0)); limit=period(w)-1; win=64
    dep=((3,),(1,2),(1,),(3,0)); outgoing=[[d for d in range(4) if s in dep[d]] for s in range(4)]
    boxes=[Inbox(ss,seed,C,w,win) for ss in dep]; events=[]; seq=last=0
    z=(Z,)*4; P=z if mode==0 else tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4))
    qa=lambda a,b:tuple(add(x,y) for x,y in zip(a,b)); qn=lambda a:tuple(neg(x) for x in a)
    ref=[(z,z,z,z)]; a=b=z
    for _ in range(steps):
        a,b=qa(qa(a,b),P),qa(a,P); ref.append((a,b,qa(a,qn(b)),qa(a,b)))
    counts=[0]*4; last_arr={}; first_seen=set(); original_reorders=0; overtakes=transfers=maxlag=peak=skew=dups=0
    def send(s,d,val,tag,t,g):
        nonlocal seq,dups
        delay=rng.choice((1,15,30,1800,7200,rng.randrange(1,12001)))
        for delta in ([0,rng.randrange(1,12001)] if rng.randrange(3)==0 else [0]):
            if delta:dups+=1
            heappush(events,(t+delay+delta,seq,s,d,clocks[s],tag,val,t,g));seq+=1
    for s in range(4):
        for d in outgoing[s]:send(s,d,z,seed,0,0)
    while events:
        t,_,s,d,snap,tag,val,oracle_t,oracle_g=heappop(events)
        clocks=[tick(q,m,t-last,w) for q,m in zip(clocks,motion)]; last=t
        n=age(snap,clocks[s],motion[s],w,limit); assert n==t-oracle_t
        maxlag=max(maxlag,n); got=route_transfer(snap[0],clocks[d][0],val,rng); assert got==val
        link=(s,d); older=oracle_g<last_arr.get(link,-1); overtakes+=older
        if (link,oracle_g) not in first_seen:original_reorders+=older; first_seen.add((link,oracle_g))
        last_arr[link]=max(oracle_g,last_arr.get(link,-1))
        assert boxes[d].put(s,tag,got) in ('accepted','duplicate','stale'); transfers+=1
        peak=max(peak,sum(len(p) for box in boxes for p in box.pending.values()))
        while counts[d]<steps and boxes[d].ready():
            q,out=boxes[d].take()
            if d==0:res=qa(q[0],P)
            elif d==1:res=qa(qa(q[0],q[1]),P)
            elif d==2:res=q[0]
            else:res=qa(qa(q[0],q[1]),qa(P,P))
            counts[d]+=1; assert res==ref[counts[d]][d] and out==tick(seed,C,counts[d],w)
            skew=max(skew,max(counts)-min(counts))
            if counts[d]<steps:
                for dst in outgoing[d]:send(d,dst,res,out,t,counts[d])
    assert counts==[steps]*4 and not any(p for box in boxes for p in box.pending.values())
    st=sum((box.stats for box in boxes),Counter()); assert st['duplicate']+st['stale']==dups
    assert overtakes>0 and st['early']>0
    print('width',width,'zero',not mode,'deliveries',transfers,'commits',sum(counts),'out_of_order',overtakes,'first_arrival_reorders',original_reorders,'early',st['early'],'duplicates',st['duplicate'],'stale',st['stale'],'peak_pending',peak,'max_lag',maxlag,'skew',skew)

if __name__=='__main__':
    controls()
    for width in (16,127,521,2048):run(width,1)
    run(16,0)
