#!/usr/bin/env python3
"""Exact temporal lift experiments; no cryptographic workloads. Standard library."""
from native_lag_v3 import *
from math import gcd
from functools import reduce
# Raw ring quaternions with common dyadic denominator, no unit normalization.
def canon(v,d=0):
    while d and all(not (x&1) for p in v for x in p):
        v=tuple((a//2,b//2) for a,b in v);d-=1
    return v,d
def prod(a,b):
    (w,x,y,z),d=a;(W,X,Y,VV),e=b
    return canon((sub(sub(sub(mul(w,W),mul(x,X)),mul(y,Y)),mul(z,VV)),add(add(sub(mul(w,X),mul(z,Y)),mul(x,W)),mul(y,VV)),sub(add(add(mul(w,Y),mul(z,X)),mul(y,W)),mul(x,VV)),add(add(sub(mul(w,VV),mul(y,X)),mul(x,Y)),mul(z,W))),d+e)
def sig(a):return tuple((x+y,-y) for x,y in a[0]),a[1]
def conj(a):return qcon(a[0]),a[1]
ONE=(((1,0),Z,Z,Z),0)
def seat(i):return canon(V[i],1)
def powq(q,n):
    out=ONE
    while n:
        if n&1:out=prod(out,q)
        n//=2
        if n:q=prod(q,q)
    return out
def trace(q):
    v,d=q; a,b=v[0]
    if d==0:return (2*a,2*b),0
    d-=1
    while d and not(a&1 or b&1):a//=2;b//=2;d-=1
    return (a,b),d
# If trace has positive denominator depth, this equals -v_2(trace).
def depth(q):return trace(q)[1]
def scale(x,n):
    f=(0,1) if n>=0 else (-1,1); n=abs(n);g=(1,0)
    while n:
        if n&1:g=mul(g,f)
        n//=2
        if n:f=mul(f,f)
    return tuple(mul(p,g) for p in x)
def sigma(x):return tuple((a+b,-b) for a,b in x)
def lifted_shadow(x):return scale(sigma(x),2)
def decode_radial(m,s,other,t):
    # Valid only when these are the same invariant mantissa and scale is not reset.
    if m!=other or not any(p!=Z for p in m):return None
    return t-s

def radial():
    rng=Random(49);checks=cancel=0
    for width in (16,127,521,2048):
        for _ in range(64):
            m=tuple((rng.getrandbits(width),-rng.getrandbits(width)) for j in range(4))
            s=rng.randrange(-40,40); lag=rng.choice((0,15,30,900,1800,3600,7200,rng.randrange(100000)))
            assert decode_radial(m,s,m,s+lag)==lag
            assert lifted_shadow(lifted_shadow(m))==m
            assert lifted_shadow(sigma(m))==scale(m,2)
            assert sigma(lifted_shadow(m))==scale(m,-2)
            if lag<=7200:
                a=scale(m,s); b=scale(a,lag)
                assert b==scale(m,s+lag) and scale(b,-lag)==a
                # Product with conjugate preserves quadratic norm up to sign.
                assert mul(scale(a,lag)[0],sigma(scale(a,lag))[0])==tuple((-1)**lag*z for z in mul(a[0],sigma(a)[0]))
                cancel+=1
            checks+=1
    z=(Z,)*4; assert decode_radial(z,0,z,1800) is None
    m=((1,0),Z,Z,Z); assert decode_radial(m,0,scale(m,1),1800) is None
    # Noncanonical representation gives exactly the same value with different exponent.
    assert scale(m,1800)==scale(scale(m,1),1799)
    # Modular finite-width lift periods; determine exactly by iteration at small widths.
    for w in range(1,13):
        mod=1<<w;a,b=1,0; k=0
        while True:
            a,b=b,(a+b)%mod;k+=1
            if (a,b)==(1,0):break
        assert k==3*(1<<(w-1))
    print('radial compact checks',checks,'materialized and conjugate checks',cancel,'zero/reset/noncanonical controls passed; modular periods w=1..12 verified',flush=True)

def factors_mixed(x,seed,ch,mot,opt,kind):
    # Registered first orthogonal leg r; compare original and golden-conjugate plate.
    r=seat(route_factor(x,seed,mot,opt));q=seat(T[INV[opt[0]]][x])
    return (prod(r,sig(r)),prod(q,sig(q)),prod(r,sig(q)),prod(q,sig(r)))[kind]
def mixed_window(x,c,n,kind):
    seed,ch,mot,opt=c;h=ONE
    for _ in range(n):h=prod(h,factors_mixed(x,*c,kind));x=mot[x]
    return x,h

def mixed():
    rng=Random(1801);opts=((116,4,15,0),(116,1,18,0),(116,10,14,0),(116,7,9,1));lanes=choose_lanes(True)
    for i,((seed,ch,mot,_),opt) in enumerate(zip(lanes,opts)):
        c=(seed,ch,mot,opt);ds=[]
        for kind in range(4):
            _,m=mixed_window(seed,c,30,kind);assert prod(m,conj(m))==ONE
            ds.append(depth(m))
        print('lane',i,'mixed cycle trace denominator depths',ds,flush=True)
        valid=[k for k,d in enumerate(ds) if d>0]
        if not valid:continue
        kind=valid[0];checks=0
        # Test age recovery from two accumulated snapshots, no trajectory table.
        for j in range(30):
            x=seed
            for _ in range(j):x=mot[x]
            _,mon=mixed_window(x,c,30,kind);d=depth(mon);assert d==ds[kind]
            for k in (0,1,2,3,30,60,61,120):
                r=rng.randrange(30);y,f=mixed_window(x,c,r,kind)
                before=powq(mon,rng.randrange(3));after=prod(prod(before,powq(mon,k)),f)
                # Phase residue known from registered vertex; remove partial factor on right.
                relative=prod(prod(conj(before),after),conj(f));assert relative==powq(mon,k)
                v=depth(relative)
                if v==0:assert relative==ONE;recovered=0
                else:assert v%d==0;recovered=v//d
                assert 30*recovered+r==30*k+r;checks+=1
        _,mon=mixed_window(seed,c,30,kind);power=powq(mon,240);assert depth(power)==240*ds[kind]
        print('lane',i,'kind',kind,'age checks',checks,'7200-tick trace denominator depth',depth(power),'max numerator limb bits',max(abs(z).bit_length() for pair in power[0] for z in pair),flush=True)
if __name__=='__main__':radial();mixed()

def age_mixed(sent,now,c,kind=0):
    x,h=sent;y,g=now;phase=x;r=0
    while phase!=y and r<30:phase=c[2][phase];r+=1
    if r==30:return None
    _,f=mixed_window(x,c,r,kind);_,mon=mixed_window(x,c,30,kind)
    relative=prod(prod(conj(h),g),conj(f));d=depth(mon);v=depth(relative)
    if not d or v%d:return None
    k=v//d
    # Valuation is not a complete integrity check: compare full quaternion.
    if powq(mon,k)!=relative:return None
    return 30*k+r

def mixed_jump(st,c,n,kind=0):
    x,h=st;k,r=divmod(n,30);_,m=mixed_window(x,c,30,kind);y,f=mixed_window(x,c,r,kind)
    return y,prod(prod(h,powq(m,k)),f)

def integration():
    rng=Random(1048);opts=((116,4,15,0),(116,1,18,0),(116,10,14,0),(116,7,9,1));lanes=choose_lanes(True)
    cfg=[(s,ch,m,o) for (s,ch,m,p),o in zip(lanes,opts)]
    transfers=checks=rejects=direct=0;maxlag=0
    for c in cfg:
        st=(c[0],ONE);z=st
        for n in range(91):
            assert mixed_jump(st,c,n)==z;direct+=1
            z=(c[2][z[0]],prod(z[1],factors_mixed(z[0],*c,0)))
    for width in (16,127,521,2048):
        P=tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4));zero=(Z,)*4
        vals=[zero]*4;a=b=zero;qa=lambda a,b:tuple(add(x,y) for x,y in zip(a,b));qn=lambda a:tuple(neg(x) for x in a)
        deps=((3,),(1,2),(1,),(3,0))
        for gen in range(24):
            received=[{} for _ in range(4)];inj=P if gen>=4 and rng.randrange(2) else zero
            for dst,srcs in enumerate(deps):
                for src in srcs:
                    c=cfg[src];start=rng.randrange(90);lag=rng.choice((0,15,30,1799,1800,3600,7200,rng.randrange(10000)))
                    s=mixed_jump((c[0],ONE),c,start);e=mixed_jump(s,c,lag)
                    assert age_mixed(s,e,c)==lag
                    # A distinct, wrong group sign is not accepted, even if denominator depth matches.
                    wrong=(e[0],(tuple(neg(p) for p in e[1][0]),e[1][1]));assert age_mixed(s,wrong,c) is None;rejects+=1
                    dest=mixed_jump((cfg[dst][0],ONE),cfg[dst],start+lag)
                    received[dst][src]=route_transfer(s[0],dest[0],vals[src],rng)
                    transfers+=1;maxlag=max(maxlag,lag)
            vals=[qa(received[0][3],inj),qa(qa(received[1][1],received[1][2]),inj),received[2][1],qa(qa(received[3][3],received[3][0]),qa(inj,inj))]
            a,b=qa(qa(a,b),inj),qa(a,inj);assert vals==[a,b,qa(a,qn(b)),qa(a,b)];checks+=4
    print('integration transfers',transfers,'recurrence checks',checks,'wrong sign rejected',rejects,'direct step comparisons',direct,'max lag',maxlag,flush=True)

if __name__=='__main__':integration()
