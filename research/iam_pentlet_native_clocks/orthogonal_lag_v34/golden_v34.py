#!/usr/bin/env python3
"""Golden-conjugate closure, mixed monodromy and chart-aware spinor memory."""
from lift_v33 import T,INV,E,V,Pool,seat,prod,conj,digits,undigits,scale
from native_lag_v4 import sig,trace,depth,powq,ONE
from service_v14 import G,H
from collections import Counter
from random import Random
from math import log2

Q=[seat(i) for i in range(120)];S=list(map(sig,Q));shared=sorted(set(Q)&set(S))

def census():
    assert len(shared)==24 and len(set(Q+S))==216
    assert all(sig(q)==q for q in shared)
    assert all(sig(prod(Q[i],Q[j]))==S[T[i][j]] for i in range(120) for j in range(120))
    assert all(prod(a,b) in shared for a in shared for b in shared)
    hist=Counter();finite=Counter();outside=0;union=set(Q+S);products=Counter()
    for a in Q:
        for b in S:
            z=prod(a,b);products[z]+=1;d=depth(z);hist[d]+=1;outside+=z not in union
            assert prod(z,conj(z))==ONE
            if d==0:
                order=next((n for n in (1,2,3,4,5,6,10,12) if powq(z,n)==ONE),None)
                finite[order]+=1
    assert len(products)==600 and set(products.values())=={24}
    assert all((depth(z)==0)==(z in union) for z in products)
    print('CENSUS shared',len(shared),'union',len(union),'trace_depth',sorted(hist.items()),'integral_orders',dict(finite),'outside_union',outside,'distinct_products',len(products),'multiplicity',24,flush=True)
    g,h=G[E],H[E];rng=Random(34034);checks=0;peak=0
    pairs=[(a,b) for a in (g,h) for b in (g,h)]
    while len(pairs)<68:
        a,b=rng.randrange(120),rng.randrange(120)
        if depth(prod(Q[a],S[b]))==1:pairs.append((a,b))
    for a,b in pairs:
        m=prod(Q[a],S[b]);assert depth(m)==1
        for x in shared:
            for u in (Q[a],S[b]):
                l=prod(prod(x,u),conj(x));assert prod(prod(l,x),conj(u))==x
        for n in (0,1,2,3,4,8,16,32,64,128,256):
            z=powq(m,n);assert depth(z)==n
            assert prod(z,powq(conj(m),n))==ONE
            if n:assert powq(m,depth(z))==z
            peak=max(peak,max(abs(v).bit_length() for pair in z[0] for v in pair));checks+=1
    print('MONODROMY pairs',len(pairs),'power_checks',checks,'common_anchor_factor_checks',len(pairs)*len(shared)*2,'max_power',256,'max_numerator_bits',peak,'registered_trace',trace(prod(Q[g],S[h])),flush=True)

def codec():
    # Positive coefficients in the local chart; no stored chart tag.
    M=(1<<25)-1;templates=list(map(digits,Q))
    def enc(c,t,a,b):
        assert 1<=a<=M and 1<=b<=M
        q=scale(Q[t],a,b);d=digits(sig(q) if c else q)
        assert all(-2**27<=x<2**27 for x in d);return d
    def dec(d):
        out=[]
        for c in (0,1):
            w=tuple(z for a,b in zip(d[::2],d[1::2]) for z in ((a+b,-b) if c else (a,b)))
            for t,u in enumerate(templates):
                j=next(j for j in range(0,8,2) if u[j] or u[j+1]);r,s=u[j:j+2];x,y=w[j:j+2]
                det=r*(r+s)-s*s;aa=x*(r+s)-s*y;bb=r*y-s*x
                if aa%det or bb%det:continue
                a,b=aa//det,bb//det
                if 1<=a<=M and 1<=b<=M and enc(c,t,a,b)==d:out.append((c,t,a,b))
        assert len(out)==1;return out[0]
    for c in (0,1):
        for t in range(120):
            for a,b in ((1,1),(1,M),(M,1),(M,M)):
                assert dec(enc(c,t,a,b))==(c,t,a,b)
    rng=Random(34035);anchors=[Q.index(x) for x in shared[:4]];p=Pool(1);ref={};model={};writes=reads=0
    def put(x,d):
        o=('chart',x)
        if p.cells[x] is not None:p.free((x,),o)
        assert p.reserve(x,(1,),(o,))[0]==(x,);p.write((x,),o,(d,));ref[x]=d
    for x in range(120):
        if x in anchors:model[x]=(0,E,M,M);d=enc(*model[x])
        else:d=tuple(rng.randrange(-2**27,2**27) for _ in range(8))
        put(x,d)
    for cnew in (0,1):
        for tnew in range(120):
            for x in anchors:
                c,t,a,b=dec(p.read((x,),('chart',x))[0]);assert (c,t,a,b)==model[x]
                q=undigits(p.read((x,),('chart',x))[0]);r=T[tnew][INV[t]];u=(S if c else Q)[r]
                l=prod(prod(Q[x],u),conj(Q[x]));assert prod(prod(l,Q[x]),conj(u))==Q[x]
                q=prod(u,q)
                if c!=cnew:q=sig(q);assert sig(Q[x])==Q[x]
                assert digits(q)==enc(cnew,tnew,a,b);put(x,digits(q));writes+=1
                a,b=rng.randint(1,M),rng.randint(1,M);model[x]=(cnew,tnew,a,b);put(x,enc(*model[x]));writes+=1
                assert all(dec(p.read((y,),('chart',y))[0])==model[y] for y in anchors)
                assert all(p.read((y,),('chart',y))[0]==ref[y] for y in range(120));reads+=120
    for x in range(120):p.free((x,),('chart',x))
    p.check();assert not p.used
    print('CODEC anchors',anchors,'symbols',240,'writes',writes,'pool_reads',reads,'boundary_checks',960,'amplitude_alphabet',M*M,'joint_marker_bits',int(2*log2(M)+log2(240)),'plate_bits',int(116*224+4*(2*log2(M)+log2(240))),flush=True)

if __name__=='__main__':census();codec()
