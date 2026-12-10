#!/usr/bin/env python3
"""Fixed orthogonal-seat causal storage for generic golden payloads; software only."""
from native_lag_v6 import *

ZERO=(Z,)*4
QA=lambda a,b:tuple(add(x,y) for x,y in zip(a,b))
QN=lambda a:tuple(neg(x) for x in a)

# Each source has a distinct signed C orbit. Map an expected destination
# phase to a source read seat by applying the same clock to both seeds.
def read_seat(dst,src,seat):
    x,y=SEEDS[dst],SEEDS[src]
    for _ in range(30):
        if x==seat:return y
        x,y=C[x],C[y]
    raise ValueError('unregistered receiver')

def relay(src,dst,framed):
    # Framed value stays in the carrier representation through both hops.
    w=min(N[src]&N[dst])
    assert w in N[src] and dst in N[w]
    return qm(V[T[dst][INV[w]]],qm(V[T[w][INV[src]]],framed))

class Seats:
    def __init__(self,dst,sources,w=16,window=29,start=0):
        assert 0<=window<30 and period(w)>256
        self.dst=dst;self.sources=tuple(sources);self.w=w;self.window=window
        self.expected=tick((SEEDS[dst],(1,0)),C,start,w)
        self.slots=[None]*120 # physical seat model; no payload tags or dictionaries
        self.poison=[False]*120;self.stats=Counter()
    def head(self,s):return read_seat(self.dst,s,self.expected[0]),self.expected[1]
    def classify(self,s,tag):
        if s not in self.sources:return 'source'
        e=self.head(s)
        # The signed seat identifies a unique offset within a single orbit.
        x=e[0];r=0
        while x!=tag[0] and r<30:x=C[x];r+=1
        if r<30 and r<=self.window and tick(e,C,r,self.w)==tag:return 'eligible'
        if age(tag,e,C,self.w,128) is not None:return 'stale'
        if age(e,tag,C,self.w,128) is not None:return 'backpressure'
        return 'outside'
    def batch(self,packets):
        # All admissions use the pre-commit state. Same-seat disagreements
        # poison that seat, rather than depending on the order of writes.
        status=[];writes=[]
        for s,tag,raw in packets:
            st=self.classify(s,tag);status.append(st)
            if st=='eligible':
                pos=tag[0];v=qm(V[pos],raw);writes.append((pos,v,len(status)-1))
        for pos in range(120):
            group=[(v,i) for p,v,i in writes if p==pos]
            if not group:continue
            first=self.slots[pos] if self.slots[pos] is not None else group[0][0]
            if self.poison[pos] or any(v!=first for v,i in group):
                self.poison[pos]=True
                for _,i in group:status[i]='conflict'
            else:
                occupied=self.slots[pos] is not None;self.slots[pos]=first
                for _,i in group:
                    status[i]='duplicate' if occupied else 'accepted';occupied=True
        self.stats.update(status);return status
    def ready(self):
        return all(self.slots[self.head(s)[0]] is not None and not self.poison[self.head(s)[0]] for s in self.sources)
    def take(self):
        assert self.ready();out=[];dst=self.expected[0]
        for s in self.sources:
            pos=self.head(s)[0];framed=self.slots[pos]
            out.append(qm(V[INV[dst]],relay(pos,dst,framed)))
            self.slots[pos]=None;self.poison[pos]=False
        self.expected=tick(self.expected,C,1,self.w)
        return out,self.expected
    def occupancy(self):return sum(x is not None or p for x,p in zip(self.slots,self.poison))

def controls():
    w=8;P=period(w);checks=0;peak=0;rng=Random(7001)
    # All 120 physical seats partition into four disjoint signed clock orbits.
    for dst in range(4):
        for k in range(30):
            p=tick((SEEDS[dst],(1,0)),C,k,w)[0]
            assert len({read_seat(dst,s,p) for s in range(4)})==4
            for s in range(4):assert read_seat(dst,s,p)==tick((SEEDS[s],(1,0)),C,k,w)[0]
            checks+=1
    # Four-way simultaneous writes and full occupancy, including period wrap.
    for start in (0,14,29,P-7):
        box=Seats(0,range(4),w,29,start);packets=[]
        for j in range(30):
            for s in range(4):
                tag=tick((SEEDS[s],(1,0)),C,start+j,w)
                raw=((2*(1+j),2*s),Z,Z,Z);packets.append((s,tag,raw))
        rng.shuffle(packets)
        for j in range(0,120,4):assert box.batch(packets[j:j+4])==['accepted']*4
        assert box.occupancy()==120;peak=max(peak,box.occupancy())
        for j in range(30):
            assert box.ready();vals,_=box.take()
            assert vals==[((2*(1+j),2*s),Z,Z,Z) for s in range(4)];checks+=4
        assert not box.occupancy() and not box.ready()
    # Missing input prevents firing; replay is an external recovery action.
    box=Seats(0,(1,2),w,3);a=box.head(1);b=box.head(2)
    assert box.batch([(1,a,ZERO)])==['accepted'] and not box.ready()
    assert box.batch([(1,a,ZERO)])==['duplicate'] and not box.ready()
    assert box.batch([(2,b,ZERO)])==['accepted'] and box.ready()
    assert box.take()[0]==[ZERO,ZERO];assert not box.ready()
    # Same-seat conflict quarantines both values, independent of write order.
    one=((2,0),Z,Z,Z)
    for vals in ((ZERO,one),(one,ZERO)):
        box=Seats(0,(1,),w,3);tag=box.head(1)
        assert box.batch([(1,tag,v) for v in vals])==['conflict']*2
        assert not box.ready() and box.occupancy()==1
        assert box.batch([(1,tag,ZERO)])==['conflict'] and not box.ready()
    box=Seats(0,(1,),w,3);tag=box.head(1)
    assert box.batch([(1,tick(tag,C,4,w),ZERO)])==['backpressure']
    assert box.batch([(1,tick(tag,C,30,w),ZERO)])==['backpressure'] # same seat, wrong cycle
    assert box.batch([(2,tag,ZERO)])==['source']
    assert box.batch([(1,(tag[0],(0,0)),ZERO)])==['outside']
    assert tick(tag,C,P,w)==tag # finite alias is intentionally not solved
    print('controls mapping_and_read_checks',checks,'peak_full_plate',peak,'missing/replay/conflict/backpressure/same-seat/alias passed')

def run(width,zero=False,steps=80,window=7):
    rng=Random(7007+width+zero);w=16
    dep=((3,),(1,2),(1,),(3,0));outgoing=[[d for d in range(4) if s in dep[d]] for s in range(4)]
    boxes=[Seats(d,ss,w,window) for d,ss in enumerate(dep)]
    clocks=[(s,(1,0)) for s in SEEDS];motion=[C,C,CI,CI]
    tags=[(s,(1,0)) for s in SEEDS];counts=[0]*4;events=[];seq=last=0
    P=ZERO if zero else tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4))
    ref=[(ZERO,)*4];a=b=ZERO
    for _ in range(steps):
        a,b=QA(QA(a,b),P),QA(a,P);ref.append((a,b,QA(a,QN(b)),QA(a,b)))
    deliveries=commits=retries=peak=maxlag=skew=0;batchmax=0
    def send(s,d,val,t):
        nonlocal seq
        for extra in ([0, rng.randint(1,6000)] if rng.randrange(3)==0 else [0]):
            delay=rng.choice((1,15,30,1800,9000,rng.randint(1,12000)))+extra
            heappush(events,(t+delay,seq,s,d,clocks[s],tags[s],val,t));seq+=1
    for s in range(4):
        for d in outgoing[s]:send(s,d,ZERO,0)
    while events:
        t=events[0][0];clocks=[tick(q,m,t-last,w) for q,m in zip(clocks,motion)];last=t
        arrivals=[[] for _ in range(4)]
        while events and events[0][0]==t:
            ev=heappop(events);_,_,s,d,snap,tag,val,origin=ev
            n=age(snap,clocks[s],motion[s],w,period(w)-1);assert n==t-origin;maxlag=max(maxlag,n)
            # Store at the logical destination seat, not an address computed from a generation counter.
            raw=qm(V[INV[tag[0]]],relay(snap[0],tag[0],qm(V[snap[0]],val)));assert raw==val
            arrivals[d].append((s,tag,raw,ev));deliveries+=1
        for d,group in enumerate(arrivals):
            if not group:continue
            batchmax=max(batchmax,len(group));st=boxes[d].batch([p[:3] for p in group])
            for status,(_,_,_,ev) in zip(st,group):
                if status=='backpressure':
                    seq+=1;heappush(events,(t+2000,seq,*ev[2:]));retries+=1
                else:assert status in ('accepted','duplicate','stale'),status
        peak=max(peak,sum(b.occupancy() for b in boxes))
        for d,box in enumerate(boxes):
            while counts[d]<steps and box.ready():
                q,out=box.take()
                res=(QA(q[0],P) if d==0 else QA(QA(q[0],q[1]),P) if d==1 else q[0] if d==2 else QA(QA(q[0],q[1]),QA(P,P)))
                counts[d]+=1;commits+=1;tags[d]=out
                assert res==ref[counts[d]][d] and out==tick((SEEDS[d],(1,0)),C,counts[d],w)
                skew=max(skew,max(counts)-min(counts))
                if counts[d]<steps:
                    for dst in outgoing[d]:send(d,dst,res,t)
    assert counts==[steps]*4 and not any(b.occupancy() for b in boxes)
    st=sum((b.stats for b in boxes),Counter())
    print('width',width,'zero',zero,'window',window,'delivery_attempts',deliveries,'commits',commits,'retry',retries,'duplicate',st['duplicate'],'stale',st['stale'],'peak',peak,'maxlag',maxlag,'skew',skew,'batchmax',batchmax)

if __name__=='__main__':
    controls()
    for width in (16,127,521,2048):run(width,window=1)
    run(16,True,window=1)
    run(127,window=0)
