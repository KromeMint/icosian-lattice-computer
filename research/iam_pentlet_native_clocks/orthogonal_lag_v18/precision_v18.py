#!/usr/bin/env python3
"""Signed balanced limbs for exact golden coefficient arithmetic."""
from random import Random
from time import perf_counter
from native_lag_v9 import S,U,candidates
from native_lag_v2 import V,Z,dot,qcon
from native_lag_v4 import prod,canon,sig,conj

class Limbs:
    def __init__(self,w,cap=None):
        assert w>=2
        self.B=1<<w;self.H=self.B//2;self.cap=cap;self.peak=0
    def norm(self,terms):
        out=[];c=0
        for x in terms:
            c,d=divmod(x+c+self.H,self.B);out.append(d-self.H)
        while c:
            c,d=divmod(c+self.H,self.B);out.append(d-self.H)
        while out and not out[-1]:out.pop()
        if self.cap is not None and len(out)>self.cap:raise OverflowError('limb capacity')
        self.peak=max(self.peak,len(out));return tuple(out)
    def enc(self,n):return self.norm((n,)) # host conversion only
    def dec(self,a):
        n=0
        for d in reversed(a):n=n*self.B+d
        return n
    def lin(self,*terms):
        return self.norm(sum(k*a[i] for k,a in terms if i<len(a)) for i in range(max((len(a) for k,a in terms),default=0)))
    def half(self,a):
        out=[];r=0
        for x in reversed(a):
            d,r=divmod(r*self.B+x,2);out.append(d)
        if r:raise ValueError('nonintegral half')
        return self.norm(reversed(out))
    def pack(self,q):return tuple(tuple(self.enc(x) for x in p) for p in q)
    def unpack(self,q):return tuple(tuple(self.dec(x) for x in p) for p in q)
    def add(self,a,b):return tuple(tuple(self.lin((1,x),(1,y)) for x,y in zip(p,q)) for p,q in zip(a,b))
    def sigma(self,q):return tuple((self.lin((1,a),(1,b)),self.lin((-1,b))) for a,b in q)
    def left(self,g,q):
        table=(((0,1),(1,-1),(2,-1),(3,-1)),((1,1),(0,1),(3,1),(2,-1)),((2,1),(3,-1),(0,1),(1,1)),((3,1),(2,1),(1,-1),(0,1)))
        out=[]
        for row in table:
            ta=[];tb=[]
            for i,(j,s) in enumerate(row):
                a,b=g[i];x,y=q[j]
                ta.extend(((s*a,x),(s*b,y)))
                tb.extend(((s*b,x),(s*(a+b),y)))
            out.append((self.lin(*ta),self.lin(*tb)))
        return tuple(out)
    def transport(self,a,b,r,raw,mode):
        A,B=V[a],V[b];shadow=mode=='bank' and r>=120
        q=self.pack(raw);ref=canon(raw,1)
        if shadow:A,B,R=S[a],S[b],S[r-120];q=self.sigma(q);ref=sig(ref)
        else:R=U[r]
        assert dot(A,R)==dot(B,R)==Z
        # Check intermediate frames against the established dyadic oracle.
        for j,g in enumerate((A,qcon(A),R,qcon(R),B,qcon(B)),2):
            q=self.left(g,q);ref=prod(canon(g,1),ref)
            assert canon(self.unpack(q),j)==ref
        for _ in range(6):q=tuple(tuple(self.half(x) for x in p) for p in q)
        if shadow:q=self.sigma(q)
        return self.unpack(q)

def tests():
    rng=Random(18018);t=perf_counter();n=0
    for w in (2,3,4,8,16,28,32):
        m=Limbs(w)
        for a in range(-40,41):
            for b in range(-40,41):
                x,y=m.enc(a),m.enc(b)
                assert m.dec(m.lin((1,x),(1,y)))==a+b
                assert m.dec(m.lin((1,x),(-1,y)))==a-b;n+=2
            assert m.dec(m.half(m.enc(2*a)))==a
        z=Limbs(w,3);hi=(z.H-1)*sum(z.B**i for i in range(3));lo=-z.H*sum(z.B**i for i in range(3))
        for a,b in ((hi,1),(lo,-1)):
            old=z.enc(a);assert z.dec(old)==a
            try:z.lin((1,old),(1,z.enc(b)))
            except OverflowError:pass
            else:raise AssertionError('silent overflow')
            assert z.dec(old)==a
        print('limb',w,'capacity boundaries',lo,hi,'pass')
    print('signed add/sub checks',n,'overflow controls',14,flush=True)
    for w in (8,16,28,32):
        m=Limbs(w);commits=0
        for width,steps in ((16,200),(128,2000),(521,100),(2048,100),(4096,100)):
            inj=[tuple(tuple(rng.randrange(-(1<<width),1<<width) for k in range(2)) for j in range(4)) for i in range(4)]
            pi=[m.pack(q) for q in inj];ref=[(Z,)*4]*4;qs=[m.pack(q) for q in ref]
            for _ in range(steps):
                qs=[m.add(m.add(qs[i],qs[(i-1)%4]),pi[i]) for i in range(4)]
                ref=[tuple(tuple(ref[i][j][k]+ref[(i-1)%4][j][k]+inj[i][j][k] for k in range(2)) for j in range(4)) for i in range(4)]
                assert [m.unpack(q) for q in qs]==ref;commits+=4
        print('recurrence limb',w,'commits',commits,'peak limbs',m.peak,flush=True)
    for w in (8,16,28,32):
        m=Limbs(w);counts={'base':0,'direct':0,'bank':0}
        for width in (16,128,521,2048,4096):
            for mode in counts:
                for _ in range(12):
                    a,b=rng.randrange(120),rng.randrange(120);opts=candidates([(a,b)],mode)[0]
                    if mode=='bank':opts={r for r in opts if r>=120}
                    r=rng.choice(sorted(opts));raw=tuple(tuple(rng.randrange(-(1<<width),1<<width) for k in range(2)) for j in range(4))
                    assert m.transport(a,b,r,raw,mode)==raw;counts[mode]+=1
        print('transport limb',w,'checks',counts,'peak limbs',m.peak,flush=True)
    print('elapsed seconds',round(perf_counter()-t,3))
if __name__=='__main__':tests()
