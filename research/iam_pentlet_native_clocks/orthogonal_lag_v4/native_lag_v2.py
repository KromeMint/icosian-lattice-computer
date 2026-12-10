#!/usr/bin/env python3
"""Exact geometric development and bounded lag recovery, generic golden payloads.
Static multiplication/orthogonality relations only; no trajectory/epoch lookup in decoder.
The host still supplies a calibrated clock registration and generation barrier.
"""
from native_icosian_exact import *
from collections import Counter
from itertools import combinations
from random import Random
from time import perf_counter
from math import lcm
import csv
from pathlib import Path
V=vertices(); index={v:i for i,v in enumerate(V)}; E=index[(I,Z,Z,Z)]
T=[[index[qm(a,b)] for b in V] for a in V]; INV=[index[qcon(a)] for a in V]
ORD=[order(a) for a in V]; PURE=[index[q] for q in V if q[0]==Z]
N=[{j for j,b in enumerate(V) if dot(a,b)==Z} for a in V]
A=next(q for q in V if order(q)==5 and q[0]==(0,-1)); B=next(q for q in V if order(q)==6)
C=[index[qm(qm(A,q),B)] for q in V]; CI=[C.index(i) for i in range(120)]
ORB=orbits(range(120),lambda q:C[q]); assert sorted(map(len,ORB))==[30]*4
SEEDS=[ORB[i][(0,7,15,23)[i]] for i in range(4)]
REF=(116,117); assert REF[1] in N[REF[0]]

def gp(a,n):
    out=E
    while n:
        if n&1:out=T[out][a]
        a=T[a][a];n>>=1
    return out

def factors(x,channels):
    out=[]
    for channel in channels:
        a,p,*registration=channel
        if registration:
            # Lane 2 follows C^-1. Derive the counter-moving reference by
            # matching its seat against the registered seed; at most 30 steps.
            # This reference is a function of x, not an independent wheel.
            b=registration[0]
            for _ in range(30):
                if b==x:break
                b=CI[b];a=C[a]
            else:raise ValueError("unregistered lane")
        q=T[INV[a]][x]
        out.append(q if p==1 else T[q][q])
    return tuple(out)

def product_window(x,channels,motion,n):
    out=(E,)*len(channels)
    for _ in range(n):
        out=tuple(T[h][q] for h,q in zip(out,factors(x,channels)))
        x=motion[x]
    return x,out

def advance(state,channels,motion,n):
    """Group-valued jump, equivalent to n individual ticks. No history table."""
    x,*hs=state; k,r=divmod(n,30)
    if k:
        xx,m=product_window(x,channels,motion,30); assert xx==x
        hs=[T[h][gp(a,k)] for h,a in zip(hs,m)]
    x,f=product_window(x,channels,motion,r)
    return (x,*(T[h][q] for h,q in zip(hs,f)))

def period(seed,channels,motion):
    _,m=product_window(seed,channels,motion,30)
    return 30*lcm(*(ORD[x] for x in m))

def recover(sent,now,channels,motion,window):
    """Identify age modulo the exact registered period using only two snapshots."""
    x=sent[0]; r=0
    while x!=now[0] and r<30:x=motion[x];r+=1
    if r==30:return None
    base=advance(sent,channels,motion,r)
    _,mon=product_window(base[0],channels,motion,30)
    matches=[]
    for age in range(r,window,30):
        if base==now:matches.append(age)
        base=(base[0],*(T[h][m] for h,m in zip(base[1:],mon)))
    return matches[0] if len(matches)==1 else None

def route_transfer(src,dst,raw,rng):
    # Actual orthogonal two-hop frame transfer; no payload normalization.
    rel=T[INV[src]][dst]; rs=[r for r in PURE if dot(V[r],V[rel])==Z]
    r=rng.choice(rs); w=T[src][r]; s=T[INV[w]][dst]
    assert w in N[src]&N[dst] and T[r][s]==rel
    assert T[s][r]==INV[rel] and T[T[T[r][s]][INV[r]]][INV[s]]==T[rel][rel]
    enc=qm(V[src],raw); mid=qm(V[T[w][INV[src]]],enc)
    arr=qm(V[T[dst][INV[w]]],mid); got=qm(V[INV[dst]],arr)
    assert got==raw
    return got

def choose_lanes(dynamic=False):
    lanes=[]
    for i,seed in enumerate(SEEDS):
        motion=C if i<2 else CI
        pool=((REF[0],1),(REF[1],1),(REF[0],2),(REF[1],2))
        maxp=period(seed,pool,motion)
        ch=next(cs for n in range(1,5) for cs in combinations(pool,n) if period(seed,cs,motion)==maxp)
        if dynamic and i==2:
            opts=[(a,1,seed) for a in range(120) if period(seed,(*ch,(a,1,seed)),motion)==900]
            print("counter-moving reference candidates restoring lane 2 period",len(opts))
            ch=(*ch,opts[0]);maxp=period(seed,ch,motion)
        lanes.append((seed,ch,motion,maxp))
    return lanes

def historical():
    rows=list(csv.DictReader(open(Path(__file__).with_name('clock_1080.csv'))))
    assert len(rows)==1080 and [int(r['tick']) for r in rows]==list(range(1080))
    keys=[('vertex0_with_H3_carry',),('vertex0_with_H3_carry','mirror_vertex0_in_conjugate_frame'),('vertex0_with_H3_carry','phi_coefficient_a','phi_coefficient_b'),('vertex0_with_H3_carry','H90_sign','H90_value'),('vertex0_with_H3_carry','H180_binary_sign','H180_value')]
    for ks in keys:
        print('historical distinct', '+'.join(ks),len({tuple(r[k] for k in ks) for r in rows}))

def census():
    for p in (1,2):
        M=[[period(b,((a,p),),C)//30 for a in range(120)] for b in range(120)]
        print('all references order',p,dict(sorted(Counter(o for row in M for o in row).items())))
        hist=Counter(30*lcm(M[b][a],M[b][c]) for b in range(120) for a in range(120) for c in N[a] if a<c)
        print('orthogonal reference pairs joint period',p,dict(sorted(hist.items())))

def stress(lanes):
    rng=Random(1080900); checks=aliases=0
    for i,(seed,ch,mot,p) in enumerate(lanes):
        st=(seed,*(E for _ in ch)); current=st; seen=set()
        for k in range(p):
            assert current not in seen;seen.add(current)
            assert current==advance(st,ch,mot,k)
            assert recover(st,current,ch,mot,p)==k
            current=advance(current,ch,mot,1);checks+=1
        assert current==st
        for _ in range(1000):
            s=advance(st,ch,mot,rng.randrange(p)); lag=rng.randrange(p)
            end=advance(s,ch,mot,lag)
            assert recover(s,end,ch,mot,p)==lag
            assert advance(s,ch,mot,lag+p)==end; aliases+=1;checks+=1
        print('lane',i,'seed',seed,'channels',ch,'period',p,'exhaustive phases',p,'random starts',1000)
    print('state/lag checks',checks,'whole-period alias controls',aliases)

def integration(lanes):
    rng=Random(91530); periods=[l[3] for l in lanes]; assert periods in ([900,900,300,900],[900]*4)
    snaps=[(s,*(E for _ in ch)) for s,ch,m,p in lanes]
    def step_all(dt):
        for i,(_,ch,mot,_) in enumerate(lanes):snaps[i]=advance(snaps[i],ch,mot,dt)
    def age(i,s,e):
        _,ch,m,p=lanes[i];return recover(s,e,ch,m,p)
    deps=((3,),(1,2),(1,),(3,0)); msgs=checks=helper=aliases=routechecks=maxlag=0
    for width in (16,127,521,2048):
        # Full quaternion golden payload, eight integer limbs; even doubled coordinates.
        P=tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4))
        zero=(Z,)*4
        qa=lambda a,b:tuple(add(x,y) for x,y in zip(a,b))
        qn=lambda a:tuple(neg(x) for x in a)
        state=[zero]*4; a=b=zero
        for gen in range(120):
            inj=P if rng.randrange(2) else zero
            sent=snaps.copy(); events=[]
            for dst,srcs in enumerate(deps):
                for src in srcs:events.append((rng.randrange(900),dst,src))
            received=[{} for _ in range(4)]; elapsed=0
            for lag,dst,src in sorted(events):
                step_all(lag-elapsed);elapsed=lag
                local=age(src,sent[src],snaps[src]); assert local==lag%periods[src]
                if src==2 and periods[src]==300:
                    h=age(0,sent[0],snaps[0]);assert h is not None and h%periods[src]==local
                    recovered=h;helper+=1;aliases+=lag>=periods[src]
                else:recovered=local
                assert recovered==lag;maxlag=max(maxlag,lag)
                received[dst][src]=route_transfer(sent[src][0],snaps[dst][0],state[src],rng)
                msgs+=1;routechecks+=1
            vals=[qa(received[0][3],inj),qa(qa(received[1][1],received[1][2]),inj),received[2][1],qa(qa(received[3][3],received[3][0]),qa(inj,inj))]
            a,b=qa(qa(a,b),inj),qa(a,inj)
            assert vals==[a,b,qa(a,qn(b)),qa(a,b)]
            state=vals;step_all(1);checks+=4
        print('generic quaternion recurrence',width,'input bits; output limb bits',max(abs(x).bit_length() for q in state for pair in q for x in pair))
    print('messages',msgs,'route checks',routechecks,'lane checks',checks,'helper observations',helper,'local wrap ambiguities resolved',aliases,'max lag',maxlag)
    # Exhaustively test joint co-sampled observation of lane 2 and lane 0.
    for n in range(900):
        s2,c2,m2,p2=lanes[2];s0,c0,m0,p0=lanes[0]
        b2=(s2,*(E for _ in c2));b0=(s0,*(E for _ in c0))
        x2=advance(b2,c2,m2,n);x0=advance(b0,c0,m0,n)
        h=recover(b0,x0,c0,m0,p0);l=recover(b2,x2,c2,m2,p2)
        assert h==n and l==n%p2
    print('joint lane 2 + lane 0 lag phases 900/900; shared 900-tick alias remains')

if __name__=='__main__':
    t=perf_counter(); historical();census(); lanes=choose_lanes();stress(lanes);integration(lanes)
    print("--- counter-moving reference extension ---"); lanes=choose_lanes(dynamic=True);stress(lanes);integration(lanes)
    print('wall seconds',round(perf_counter()-t,3))
