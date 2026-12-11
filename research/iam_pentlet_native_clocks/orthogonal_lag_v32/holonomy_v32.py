#!/usr/bin/env python3
"""Exact signed two-sided walk census; same-pool orientation code experiment."""
from service_v14 import G,H,C,SEEDS
from native_lag_v2 import T,INV,E,V,N
from native_lag_v4 import seat,prod,conj,canon,ONE
from pool_v20 import Pool
from collections import deque,Counter
from random import Random
from math import log2

NEG=next(i for i,v in enumerate(V) if v==tuple((-a,-b) for a,b in V[E]))
g,h=G[E],H[E]
def key(l,r):return min((l,r),(T[NEG][l],T[NEG][r]))
def compose(a,b):return key(T[a[0]][b[0]],T[a[1]][b[1]])
def inverse(a):return key(INV[a[0]],INV[a[1]])
def act(a,x):return T[T[a[0]][x]][INV[a[1]]]
def move(a,q):return prod(prod(seat(a[0]),q),conj(seat(a[1])))
identity=key(E,E)
base={'G':key(g,E),'H':key(h,E),'C':key(g,INV[h])}
# Inversion J(x)=x^-1 conjugates left multiplication into right multiplication.
# These derived right operators are mathematical walks, not new physical wiring.
extended=dict(base,Rg=key(E,g),Rh=key(E,h))
def signed(gen):return {**gen,**{k+'-':inverse(v) for k,v in gen.items()}}
def crawl(gen):
    seen={identity:()};todo=deque([identity])
    while todo:
        a=todo.popleft()
        for name,b in gen.items():
            c=compose(b,a)
            if c not in seen:seen[c]=seen[a]+(name,);todo.append(c)
    return seen

def main():
    assert all(act(base[k],x)==p[x] for k,p in [('G',G),('H',H),('C',C)] for x in range(120))
    results=[]
    for label,gen in [('registered',base),('inverse_derived',extended)]:
        gen=signed(gen);seen=crawl(gen)
        perms={tuple(act(a,x) for x in range(120)) for a in seen};assert len(perms)==len(seen)
        hist=Counter();lengths=Counter();checks=0
        for x in range(120):
            fixed=[a for a in seen if act(a,x)==x];hist[len(fixed)]+=1
            # Distinguish each action by a pair of non-antipodal orthogonal probes.
            u=min(N[x]);v=next(y for y in sorted(N[x]) if y in N[u])
            assert len({(act(a,u),act(a,v)) for a in fixed})==len(fixed)
            for a in fixed:
                y=x
                for name in seen[a]:y=act(gen[name],y)
                assert y==x and compose(inverse(a),a)==identity;checks+=1
                lengths[len(seen[a])]+=1
        print(label,'actions',len(seen),'anchor_fibers',sorted(hist.items()),'max_word',max(map(len,seen.values())),'closed_word_checks',checks,'lengths',sorted(lengths.items()),flush=True)
        results.append((gen,seen))
    gen,seen=results[-1];assert len(seen)==7200
    # Encode a closed-walk orientation in a generic pure marker (scaled to
    # preserve integral doubled coefficients). The other 119 cells are arbitrary.
    marker=canon(((0,0),(8,0),(16,0),(24,0)),1)
    def digits(q):
        a,d=q;assert d<=1
        return tuple(z<<(1-d) for pair in a for z in pair)
    rng=Random(32032);writes=reads=steps=0
    for x in SEEDS:
        start=prod(seat(x),marker)
        fixed=sorted(a for a in seen if act(a,x)==x)
        codec={digits(move(a,start)):a for a in fixed};assert len(codec)==60
        p=Pool(1);ref={}
        for y in range(120):
            o=('cell',y);assert p.reserve(y,(1,),(o,))[0]==(y,)
            d=digits(start) if y==x else tuple(rng.randrange(-2**27,2**27) for _ in range(8))
            p.write((y,),o,(d,));ref[y]=d
        for a in fixed:
            q=start;y=x
            for name in seen[a]:q=move(gen[name],q);y=act(gen[name],y);steps+=1
            assert y==x and q==move(a,start)
            # Actual same-pool marker write. No orientation index in owner metadata.
            o=('cell',x);p.free((x,),o);assert p.reserve(x,(1,),(o,))[0]==(x,)
            p.write((x,),o,(digits(q),));ref[x]=digits(q)
            read=p.read((x,),o)[0];assert codec[read]==a
            # Read stored marker, evolve for a full registered 30-cycle and recover.
            z=canon(tuple(zip(read[::2],read[1::2])),1)
            for _ in range(30):z=move(base['C'],z);steps+=1
            assert digits(z)==read
            # Change an unrelated arbitrary payload; orientation must persist.
            k=rng.choice([j for j in range(120) if j!=x]);oo=('cell',k)
            p.free((k,),oo);assert p.reserve(k,(1,),(oo,))[0]==(k,)
            ref[k]=tuple(rng.randrange(-2**27,2**27) for _ in range(8));p.write((k,),oo,(ref[k],))
            assert codec[p.read((x,),o)[0]]==a
            assert all(p.read((j,),('cell',j))[0]==ref[j] for j in range(120));reads+=120;writes+=1
            assert move(inverse(a),q)==start
        for y in range(120):p.free((y,),('cell',y))
        p.check();assert p.used==0
    print('MARKER anchors',len(SEEDS),'symbols_per_anchor',60,'orientation_writes',writes,'pool_reads',reads,'walk_steps',steps,'arbitrary_payload_bits',119*224,'joint_whole_bits',int(119*224+log2(60)),'drained',flush=True)
def joint():
    gen=signed(extended);seen=crawl(gen);rng=Random(32033)
    marker=canon(((0,0),(8,0),(16,0),(24,0)),1)
    def digits(q):
        a,d=q;assert d<=1
        return tuple(z<<(1-d) for pair in a for z in pair)
    starts={x:prod(seat(x),marker) for x in SEEDS}
    codec={x:{digits(move(a,starts[x])):a for a in seen if act(a,x)==x} for x in SEEDS}
    assert all(len(c)==60 for c in codec.values())
    choices={x:sorted(c.values()) for x,c in codec.items()}
    selected={x:identity for x in SEEDS};p=Pool(1);ref={}
    for y in range(120):
        o=('joint',y);assert p.reserve(y,(1,),(o,))[0]==(y,)
        ref[y]=digits(starts[y]) if y in starts else tuple(rng.randrange(-2**27,2**27) for _ in range(8))
        p.write((y,),o,(ref[y],))
    def write(y,d):
        o=('joint',y);p.free((y,),o);assert p.reserve(y,(1,),(o,))[0]==(y,)
        p.write((y,),o,(d,));ref[y]=d
    checks=0
    for k in range(60):
        for x in SEEDS:
            target=choices[x][k];read=p.read((x,),('joint',x))[0]
            current=codec[x][read];assert current==selected[x]
            delta=compose(target,inverse(current))
            q=canon(tuple(zip(read[::2],read[1::2])),1);y=x
            for name in seen[delta]:q=move(gen[name],q);y=act(gen[name],y)
            assert y==x and q==move(target,starts[x]);write(x,digits(q));selected[x]=target
            other=rng.choice([j for j in range(120) if j not in starts])
            write(other,tuple(rng.randrange(-2**27,2**27) for _ in range(8)))
            for j in SEEDS:assert codec[j][p.read((j,),('joint',j))[0]]==selected[j]
            assert all(p.read((j,),('joint',j))[0]==ref[j] for j in range(120));checks+=120
    for y in range(120):p.free((y,),('joint',y))
    p.check();assert p.used==0
    print('JOINT markers',len(SEEDS),'selective_orientation_writes',240,'pool_reads',checks,'joint_orientation_symbols',60**4,'joint_whole_bits',int(116*224+4*log2(60)),'drained',flush=True)

if __name__=='__main__':main();joint()
