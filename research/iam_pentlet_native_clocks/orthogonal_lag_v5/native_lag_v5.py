#!/usr/bin/env python3
"""Bounded radial lag model and continuously running FIFO-linked lanes.
Run beside v4 dependencies. No crypto workloads, no physical RTL claims.
"""
from native_lag_v4 import *
from collections import deque
from heapq import heappush, heappop

# Native phi multiplication in Z[phi]/2**w.  These are residue pairs,
# not a lossless representation of the v4 mixed quaternion.
def gm(a,b,w):
    mask=(1<<w)-1
    return tuple(x&mask for x in mul(a,b))
def power(a,n,w):
    z=(1,0)
    while n:
        if n&1:z=gm(z,a,w)
        n//=2
        if n:a=gm(a,a,w)
    return z
def step(a,w):return a[1],(a[0]+a[1])&((1<<w)-1)
def period(w):
    assert w>=2
    return 15*(1<<(w-1))

def move(x,m,n):
    for _ in range(n%30):x=m[x]
    return x

def tick(st,m,n,w):
    return move(st[0],m,n),gm(st[1],power((0,1),n,w),w)

def age(sent,now,m,w,limit):
    # The physical link must guarantee 0 <= age <= limit < period(w).
    # First resolve signed seat; candidate ages differ by 30 ticks.
    assert 0<=limit<period(w)
    x,u=sent;y,v=now
    r=0
    while x!=y and r<30:x=m[x];r+=1
    if r==30 or r>limit:return None
    # Divide only by an invertible radial state (all valid seeds are units).
    norm=(u[0]*u[0]+u[0]*u[1]-u[1]*u[1])%(1<<w)
    if not norm&1:return None
    # Avoid general inversion: the transported unit has norm +/-1.
    if norm not in (1,(1<<w)-1):return None
    iv=((u[0]+u[1])*norm%(1<<w),-u[1]*norm%(1<<w))
    h=gm(gm(iv,v,w),power((-1,1),r,w),w)
    # phi^30 has order 2**(w-2); lift cycle count a bit at a time,
    # by testing the exact two possible children in the next residue ring.
    k=0
    for j in range(2,w):
        b=1<<(j-2); mask=(1<<(j+1))-1
        target=tuple(a&mask for a in h)
        base=power((0,1),30,j+1)
        matches=[i for i in (k,k+b) if power(base,i,j+1)==target]
        if len(matches)!=1:return None
        k=matches[0]
    n=30*k+r
    return n if n<=limit and tick(sent,m,n,w)==now else None

def verify():
    rng=Random(5001); lanes=choose_lanes(True); count=rejects=aliases=periods=0
    for w in range(2,17):
        P=period(w)
        assert power((0,1),P,w)==(1,0)
        assert power((0,1),P//2,w)!=(1,0)
        # exact order of phi and joint period, including the factor 5 from seat
        assert power((0,1),3*(1<<(w-1)),w)==(1,0)
        assert power((0,1),1<<(w-1),w)!=(1,0)
        periods+=1
        for seed,ch,m,p in lanes:
            start=(seed,(1,0))
            for _ in range(35):
                s=tick(start,m,rng.randrange(P),w)
                n=rng.randrange(P);e=tick(s,m,n,w)
                assert age(s,e,m,w,P-1)==n;count+=1
                assert tick(s,m,n+P,w)==e;aliases+=1
                if n:
                    assert age(s,e,m,w,n-1) is None;rejects+=1
    # Exhaustive forward evolution at a small width; independent iterative oracle.
    exhaustive=0
    for seed,ch,m,p in lanes:
        w=7;P=period(w);s=(seed,(1,0));e=s;seen=set()
        for n in range(P):
            assert e not in seen;seen.add(e)
            assert age(s,e,m,w,P-1)==n;exhaustive+=1
            e=(m[e[0]],step(e[1],w))
        assert e==s
    print('period widths',periods,'random lag checks',count,'limit rejects',rejects,'deliberate wrap aliases',aliases,'exhaustive states',exhaustive,flush=True)

# FIFO link model: arrival order per edge preserved by link admission.
# No global generation barrier; simulated wall time only drives clocks/link events.
# Counts below are test-harness stopping conditions and oracle instrumentation.
def async_run(width,seed=508,steps=40,w=16):
    rng=Random(seed+width);lanes=choose_lanes(True)
    initial=[(x,(1,0)) for x,_,_,_ in lanes];motion=[m for _,_,m,_ in lanes]
    clocks=initial.copy();last=0;limit=period(w)-1
    dep=((3,),(1,2),(1,),(3,0))
    outgoing=[[d for d in range(4) if s in dep[d]] for s in range(4)]
    fifo={(s,d):deque() for d,ss in enumerate(dep) for s in ss}
    latest={k:-1 for k in fifo};events=[];seq=0
    z=(Z,)*4
    P=tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4))
    qa=lambda a,b:tuple(add(x,y) for x,y in zip(a,b))
    qn=lambda a:tuple(neg(x) for x in a)
    # Fixed injection P: no external per-generation injection schedule.
    counts=[0]*4;ref=[(z,z,z,z)];a=b=z
    for _ in range(steps):
        a,b=qa(qa(a,b),P),qa(a,P);ref.append((a,b,qa(a,qn(b)),qa(a,b)))
    transfers=checks=0;maxlag=0;skew=0
    def send(src,dst,val,t):
        nonlocal seq
        # Host schedules delay only. Physical link is FIFO, so a later send
        # cannot overtake an earlier message on the same directed edge.
        link=(src,dst);delay=rng.choice((1,15,30,1800,7200, rng.randrange(1,12001)))
        at=max(t+delay,latest[link]+1);latest[link]=at
        heappush(events,(at,seq,src,dst,clocks[src],val,t));seq+=1
    for s in range(4):
        for d in outgoing[s]:send(s,d,z,0)
    while events:
        t,_,s,d,snap,val,oracle_sent=heappop(events)
        clocks=[tick(q,m,t-last,w) for q,m in zip(clocks,motion)];last=t
        n=age(snap,clocks[s],motion[s],w,limit)
        assert n==t-oracle_sent
        maxlag=max(maxlag,n)
        v=route_transfer(snap[0],clocks[d][0],val,rng);assert v==val
        fifo[s,d].append(v);transfers+=1
        # Only the receiving lane's local readiness is considered.
        while counts[d]<steps and all(fifo[src,d] for src in dep[d]):
            q=[fifo[src,d].popleft() for src in dep[d]]
            if d==0:res=qa(q[0],P)
            elif d==1:res=qa(qa(q[0],q[1]),P)
            elif d==2:res=q[0]
            else:res=qa(qa(q[0],q[1]),qa(P,P))
            counts[d]+=1;assert res==ref[counts[d]][d];checks+=1
            skew=max(skew,max(counts)-min(counts))
            if counts[d]<steps:
                for dst in outgoing[d]:send(d,dst,res,t)
    assert counts==[steps]*4
    print('width',width,'transfers',transfers,'lane checks',checks,'maxlag',maxlag,'max generation skew',skew,'completion tick',last,flush=True)

if __name__=='__main__':
    verify()
    for width in (16,127,521,2048):async_run(width)
