#!/usr/bin/env python3
"""Signed anchor lifts, commutator closure and invariant payload/orientation codec."""
from holonomy_v32 import T,INV,E,V,NEG,SEEDS,base,extended,signed,compose,inverse,act,move,identity,crawl,seat,prod,conj,canon,Pool
from collections import Counter,deque
from random import Random
from math import log2


def liftmul(a,b):return T[a[0]][b[0]],T[a[1]][b[1]]
def liftinv(a):return INV[a[0]],INV[a[1]]
def project(a):return min(a,(T[NEG][a[0]],T[NEG][a[1]]))
def comm(a,b):return T[T[T[a][b]][INV[a]]][INV[b]]
def order(a):
    z=a;n=1
    while z!=E:z=T[z][a];n+=1
    return n

def census():
    # Recover generator signs from registered left permutations, not representatives.
    from service_v14 import G,H
    g,h=G[E],H[E]
    gen={'G':(g,E),'H':(h,E),'C':(g,INV[h]),'Rg':(E,g),'Rh':(E,h)}
    gen.update({k+'-':liftinv(a) for k,a in list(gen.items())})
    seen={(E,E):()};todo=deque(seen)
    while todo:
        a=todo.popleft()
        for k,b in gen.items():
            c=liftmul(b,a)
            if c not in seen:seen[c]=seen[a]+(k,);todo.append(c)
    assert len(seen)==14400
    quotient=Counter(project(a) for a in seen);assert len(quotient)==7200 and set(quotient.values())=={2}
    assert all(act(project(a),x)==act(project((T[NEG][a[0]],T[NEG][a[1]])),x) for a in seen for x in range(120))
    hist=Counter();checks=0
    for x in range(120):
        fixed=[a for a in seen if act(project(a),x)==x];assert len(fixed)==120
        assert len({a[1] for a in fixed})==120
        for a in fixed:
            assert a[0]==T[T[x][a[1]]][INV[x]];checks+=1
        hist.update(order(a[1]) for a in fixed)
    print('LIFT',len(seen),'quotient',len(quotient),'anchor_checks',checks,'max_word',max(map(len,seen.values())),'orders_per_anchor',sorted((k,n//120) for k,n in hist.items()))
    # Exhaustive nested commutators on the anchor's right factor (2I).
    s=set(range(120));counts=[]
    for _ in range(3):
        s={comm(a,b) for a in s for b in s};counts.append(len(s))
    c=Counter(comm(a,b) for a in range(120) for b in range(120))
    assert set(c)==set(range(120)) and counts==[120]*3
    print('COMMUTATORS levels',counts,'pairs',sum(c.values()),'central_minus',c[NEG],'identity',c[E])
    # A lifted orientation is distinct only with an actual spinor reference.
    a=(NEG,NEG);assert project(a)==identity
    for t in range(120):assert T[NEG][t]!=t
    print('CENTRAL_LOOP vertex_and_vector_identity True spinor_sign_changes',120,'word',seen[a])
    return gen,seen


def digits(q):
    a,d=q;assert d<=1
    return tuple(z<<(1-d) for pair in a for z in pair)
def undigits(d):return canon(tuple(zip(d[::2],d[1::2])),1)
def scale(q,a,b):return prod(q,(((a,b),(0,0),(0,0),(0,0)),0))

def codec_test():
    # Scalar part invariant, pure part carries positive golden amplitude and orbit.
    # Store in anchor-local frame; global frame arithmetic is transient.
    gen=signed(extended);words=crawl(gen);rng=Random(33033)
    marker=(((0,0),(4,0),(8,0),(12,0)),0)
    templates={r:digits(prod(prod(seat(r),marker),conj(seat(r))))[2:] for r in range(120)}
    keys=sorted({min(r,T[NEG][r]) for r in range(120)})
    templates={r:templates[r] for r in keys};assert len(set(templates.values()))==60
    # Each output pair (u,v)*(a+b phi) = (ua+vb,va+(u+v)b).
    weight=max(max(abs(u)+abs(v),abs(v)+abs(u+v)) for t in templates.values() for u,v in zip(t[::2],t[1::2]))
    limit=((1<<27)-1)//weight;bits=limit.bit_length()-1;M=1<<bits
    assert M*weight<1<<27
    def encode(s,a,b,r):
        assert 1<=a<=M and 0<=b<M
        t=templates[r];return s+tuple(z for u,v in zip(t[::2],t[1::2]) for z in (u*a+v*b,v*a+(u+v)*b))
    def decode(d):
        out=[]
        for r,t in templates.items():
            j=next(j for j in range(0,6,2) if t[j] or t[j+1]);u,v=t[j:j+2];x,y=d[j+2:j+4]
            det=u*(u+v)-v*v;assert det
            aa=x*(u+v)-v*y;bb=u*y-v*x
            if aa%det or bb%det:continue
            a,b=aa//det,bb//det
            if 1<=a<=M and 0<=b<M and encode(d[:2],a,b,r)==d:out.append((d[:2],a,b,r))
        assert len(out)==1;return out[0]
    p=Pool(1);ref={};model={};checks=writes=walks=0
    def put(x,d):
        o=('local',x)
        if p.cells[x] is not None:p.free((x,),o)
        assert p.reserve(x,(1,),(o,))[0]==(x,);p.write((x,),o,(d,));ref[x]=d
    for x in range(120):
        if x in SEEDS:
            s=tuple(rng.randrange(-2**27,2**27) for _ in range(2));a,b=M,M-1;r=keys[0];model[x]=(s,a,b,r);d=encode(s,a,b,r)
        else:d=tuple(rng.randrange(-2**27,2**27) for _ in range(8))
        put(x,d)
    for i,rnew in enumerate(keys):
        for x in SEEDS:
            read=p.read((x,),('local',x))[0];s,a,b,r=decode(read);assert (s,a,b,r)==model[x]
            delta=T[rnew][INV[r]];l=T[T[x][delta]][INV[x]];op=project((l,delta));q=prod(seat(x),undigits(read));y=x
            for name in words[op]:q=move(gen[name],q);y=act(gen[name],y);walks+=1
            assert y==x
            out=digits(prod(conj(seat(x)),q));assert out==encode(s,a,b,rnew);put(x,out);writes+=1
            # Independently replace invariant scalar/amplitude data, preserving orientation.
            s=tuple(rng.randrange(-2**27,2**27) for _ in range(2));a=rng.randint(1,M);b=rng.randrange(M)
            put(x,encode(s,a,b,rnew));model[x]=(s,a,b,rnew);writes+=1
            for j in SEEDS:assert decode(p.read((j,),('local',j))[0])==model[j]
            assert all(p.read((j,),('local',j))[0]==ref[j] for j in range(120));checks+=120
    for x in range(120):p.free((x,),('local',x))
    p.check();assert not p.used
    print('CODEC', 'weight',weight,'amplitude_bits_each',bits,'scalar_bits',56,'orientation_symbols',60,'writes',writes,'pool_reads',checks,'walk_steps',walks,'joint_marker_whole_bits',int(56+2*bits+log2(60)),'plate_whole_bits',int(116*224+4*(56+2*bits+log2(60))))


def spinor_test(gen,words):
    # A lifted frame reference t transforms as r*t, not by conjugation.
    # Store t times a positive golden amplitude, so the sign cannot hide in data.
    rng=Random(33034);p=Pool(1);ref={};model={};checks=writes=walks=0
    weight=max(max(abs(u)+abs(v),abs(v)+abs(u+v)) for q in V for u,v in q)
    bits=(((1<<27)-1)//weight).bit_length()-1;M=1<<bits
    def enc(t,a,b):
        assert 1<=a<=M and 0<=b<M
        return digits(scale(seat(t),a,b))
    def dec(d):
        q=undigits(d);out=[]
        for t in range(120):
            z,k=prod(conj(seat(t)),q)
            if k or any(pair!=(0,0) for pair in z[1:]):continue
            a,b=z[0]
            if 1<=a<=M and 0<=b<M:out.append((t,a,b))
        assert len(out)==1;return out[0]
    def put(x,d):
        o=('spin',x)
        if p.cells[x] is not None:p.free((x,),o)
        assert p.reserve(x,(1,),(o,))[0]==(x,);p.write((x,),o,(d,));ref[x]=d
    for x in range(120):
        if x in SEEDS:model[x]=(E,M,M-1);d=enc(*model[x])
        else:d=tuple(rng.randrange(-2**27,2**27) for _ in range(8))
        put(x,d)
    for tnew in range(120):
        for x in SEEDS:
            d=p.read((x,),('spin',x))[0];t,a,b=dec(d);assert (t,a,b)==model[x]
            r=T[tnew][INV[t]];l=T[T[x][r]][INV[x]];q=undigits(d);y=x
            for name in words[l,r]:
                L,R=gen[name];q=prod(seat(R),q);y=T[T[L][y]][INV[R]];walks+=1
            assert y==x and digits(q)==enc(tnew,a,b);put(x,digits(q));writes+=1
            a,b=rng.randint(1,M),rng.randrange(M);put(x,enc(tnew,a,b));model[x]=(tnew,a,b);writes+=1
            for j in SEEDS:assert dec(p.read((j,),('spin',j))[0])==model[j]
            assert all(p.read((j,),('spin',j))[0]==ref[j] for j in range(120));checks+=120
    # Execute the actual central loop, observing only the reference sign flip.
    for x in SEEDS:
        t,a,b=model[x];q=undigits(p.read((x,),('spin',x))[0]);y=x
        for name in words[NEG,NEG]:
            L,R=gen[name];q=prod(seat(R),q);y=T[T[L][y]][INV[R]]
        assert y==x and dec(digits(q))==(T[NEG][t],a,b)
    for x in range(120):p.free((x,),('spin',x))
    p.check();assert not p.used
    print('SPINOR','weight',weight,'amplitude_bits_each',bits,'symbols',120,'writes',writes,'pool_reads',checks,'walk_steps',walks,'central_loop_controls',4,'joint_marker_whole_bits',int(2*bits+log2(120)))

if __name__=='__main__':
    gen,words=census();codec_test();spinor_test(gen,words)
