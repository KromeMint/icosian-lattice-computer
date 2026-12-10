#!/usr/bin/env python3
"""Finite orthogonal-neighborhood digit pool; transactional multicast model."""
from service_v14 import C,SEEDS,DEP,OUT,prev,tick,period,read_seat,route,candidates
from native_lag_v7 import V,INV,qm,relay,ZERO
from native_lag_v2 import N
from precision_v18 import Limbs
from random import Random
from collections import Counter

class Pool:
    def __init__(self,plates,w=28):
        self.cells=[None]*(120*plates);self.active=1;self.w=w;self.used=self.peak=0
        self.order=[(x,)+tuple(sorted(N[x])) for x in range(120)]
    def reserve(self,x,blocks,owners):
        free=[120*p+y for p in range(self.active) for y in self.order[x] if self.cells[120*p+y] is None]
        if len(free)<sum(blocks):return None
        ids=[];j=0
        for n,o in zip(blocks,owners):
            b=tuple(free[j:j+n]);j+=n;ids.append(b)
            for i in b:self.cells[i]=(o,None)
        self.used+=j;self.peak=max(self.peak,self.used);return ids
    def write(self,b,o,digits):
        assert len(b)==len(digits)
        for i,d in zip(b,digits):assert self.cells[i]==(o,None) and len(d)==8 and all(-(1<<(self.w-1))<=x<(1<<(self.w-1)) for x in d)
        for i,d in zip(b,digits):self.cells[i]=(o,d)
    def read(self,b,o):
        assert all(self.cells[i][0]==o and self.cells[i][1] is not None for i in b)
        return tuple(self.cells[i][1] for i in b)
    def free(self,b,o):
        assert all(self.cells[i][0]==o for i in b)
        for i in b:self.cells[i]=None
        self.used-=len(b)
    def check(self):assert self.used==sum(c is not None for c in self.cells) and self.used<=120*self.active

def pack(m,q):
    a=[m.enc(x) for pair in q for x in pair];n=max(1,max(map(len,a)))
    return tuple(tuple(x[j] if j<len(x) else 0 for x in a) for j in range(n))
def unpack(m,a):
    x=[m.dec(tuple(row[k] for row in a)) for k in range(8)]
    return tuple(zip(x[::2],x[1::2]))

def run(width,loss,steps,seed,plates,grant_at=0,blackout=300,deny=False,zero=False):
    rng=Random(seed);m=Limbs(28);p=Pool(plates);w=8;start=period(w)-17
    inj=[ZERO if zero else tuple(tuple(2*rng.randrange(-(1<<width),1<<width) for _ in range(2)) for _ in range(4)) for _ in range(4)]
    ref=[(ZERO,)*4]
    for _ in range(steps):
        a=ref[-1];ref.append(tuple(tuple(tuple(a[d][j][k]+a[prev[d]][j][k]+inj[d][j][k] for k in range(2)) for j in range(4)) for d in range(4)))
    records=[None]*120;counts=[0]*4;heads=[tick((SEEDS[d],(1,0)),C,start,w) for d in range(4)];st=Counter()
    def issue(s,tag,q):
        x=tag[0];assert records[x] is None
        raw=pack(m,q);frame=pack(m,qm(V[x],q));owners=[(s,tag,k) for k in range(3)]
        b=p.reserve(x,(len(raw),len(frame),len(frame)),owners)
        if b is None:return False
        p.write(b[0],owners[0],raw);records[x]=[s,tag,b,owners,[0,0]]
        st['issued']+=1;st['raw_slices']+=len(raw);return True
    for s in range(4):assert issue(s,heads[s],ZERO)
    for now in range(1,100001):
        for x,r in enumerate(records):
            if r is None:continue
            s,tag,b,o,state=r
            for k,d in enumerate(OUT[s]):
                if state[k]==0 and rng.random()<.35:
                    st['data_attempt']+=1
                    if rng.random()<loss:continue
                    raw=unpack(m,p.read(b[0],o[0]));y=read_seat(s,d,x);rr=min(candidates([(x,y)],'base')[0]);assert route(x,y,rr,raw,'base')==raw
                    p.write(b[k+1],o[k+1],pack(m,qm(V[x],raw)));state[k]=1;st['arrived']+=1
                elif state[k]==2 and now>=blackout and rng.random()<.35:
                    st['ack_attempt']+=1
                    if rng.random()<loss:continue
                    state[k]=3;st['ack']+=1
            if state==[3,3]:p.free(b[0],o[0]);records[x]=None;st['reclaimed']+=1
        order=list(range(4));rng.shuffle(order);blocked=False
        for d in order:
            if counts[d]>=steps:continue
            h=heads[d];inputs=[];rs=[]
            for s in DEP[d]:
                x=read_seat(d,s,h[0]);r=records[x];k=OUT[s].index(d)
                if r is None or r[1]!=(x,h[1]) or r[4][k]!=1:break
                frame=unpack(m,p.read(r[2][k+1],r[3][k+1]));inputs.append(qm(V[INV[h[0]]],relay(x,h[0],frame)));rs.append((r,k))
            if len(inputs)!=2:continue
            nxt=tick(h,C,1,w);value=m.unpack(m.add(m.add(m.pack(inputs[0]),m.pack(inputs[1])),m.pack(inj[d])))
            if counts[d]+1<steps:
                if records[nxt[0]] is not None:st['credit_stall']+=1;continue
                before=p.used
                if not issue(d,nxt,value):
                    assert p.used==before and heads[d]==h and all(r[4][k]==1 for r,k in rs)
                    st['pool_stall']+=1;blocked=True;continue
            for r,k in rs:p.free(r[2][k+1],r[3][k+1]);r[4][k]=2
            counts[d]+=1;heads[d]=nxt;assert value==ref[counts[d]][d];st['commit']+=1
        if blocked and now>=grant_at and p.active<plates and not deny:p.active+=1;st['plate_grant']+=1
        p.check()
        if counts==[steps]*4 and not any(records):
            assert p.used==0 and st['ack']==st['arrived']==8*steps and st['reclaimed']==4*steps;break
        if deny and now>=600:break
    else:raise AssertionError(('timeout',counts,p.active,p.used,st))
    if deny:assert sum(counts)==0 and st['ack']==0 and st['pool_stall']>0
    print('case',width,loss,steps,seed,'deny',deny,'zero',zero,'ticks',now,'commits',sum(counts),'active',p.active,'peak_cells',p.peak,'resident_end',p.used,dict(sorted(st.items())),flush=True)

def controls():
    p=Pool(2,8);a=0;o=('control',0);b=p.reserve(a,(31,),[o])[0];p.write(b,o,[(0,)*8]*31)
    before=p.cells.copy();assert p.reserve(a,(1,),[o]) is None and p.cells==before and p.used==31
    p.active=2;c=p.reserve(a,(31,),[('control',1)])[0];p.free(c,('control',1));p.free(b,o);p.check();assert not p.used
    print('controls: local exhaustion with 89 other free cells; atomic reservation and reclamation passed')

if __name__=='__main__':
    controls()
    for args in [(16,0,100,201,4,0,300),(128,.2,100,202,12,300,600),(521,.35,80,203,30,500,600),(2048,.5,40,204,50,300,600),(16,.35,100,205,2,0,300,False,True),(4096,0,10,206,1,0,300,True)]:run(*args)
