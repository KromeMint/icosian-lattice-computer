#!/usr/bin/env python3
"""Exact framed digit mobility and serial cost; quiescent V24 schedule."""
import redistribute_v24 as r
import predict_v22 as v
from native_lag_v4 import canon,prod,conj,seat
from functools import lru_cache
from math import ceil
from random import Random
from collections import Counter
import inspect
WIDTH=31
FRAME=8*WIDTH+2
BUS=8
COST_AWARE=False

def encode(frame,bus):
    q,d=frame; assert 0<=d<=2
    n=d
    for k,x in enumerate(a for pair in q for a in pair):
        assert -(1<<(WIDTH-1))<=x<(1<<(WIDTH-1))
        n|=(x&((1<<WIDTH)-1))<<(2+k*WIDTH)
    words=tuple((n>>i)&((1<<bus)-1) for i in range(0,FRAME,bus))
    z=sum(x<<(bus*k) for k,x in enumerate(words)); assert z==n
    d=z&3; a=[(z>>(2+k*WIDTH))&((1<<WIDTH)-1) for k in range(8)]
    a=[x-(1<<WIDTH) if x>>(WIDTH-1) else x for x in a]
    return (tuple(zip(a[::2],a[1::2])),d),len(words)

@lru_cache(None)
def path(a,b,anchor):
    if a==b:return (a,)
    if b in v.N[a]:return (a,b)
    common=v.N[a]&v.N[b];assert common
    return (a,anchor if anchor in common else min(common),b)

@lru_cache(None)
def transition(a,b):
    assert b in v.N[a]
    return prod(seat(b),conj(seat(a)))

def transfer(i,j,anchor,digits,bus):
    a,b=i%120,j%120; nodes=path(a,b,anchor)
    raw=canon(tuple(zip(digits[::2],digits[1::2])),1)
    frame=prod(seat(a),raw);words=0
    for x,y in zip(nodes,nodes[1:]):
        frame,n=encode(frame,bus);words+=n
        frame=prod(transition(x,y),frame)
        assert frame==prod(seat(y),raw)
    seam=int(i//120!=j//120)
    if seam:frame,n=encode(frame,bus);words+=n
    out=prod(conj(seat(b)),frame);assert out==raw and out[1]<=1
    recovered=tuple(x<<(1-out[1]) for pair in out[0] for x in pair)
    assert recovered==digits
    return len(nodes)-1,seam,words,recovered

def first_plan(p,support,retired,need):
    deficit=max(0,need-sum(p.cells[i] is None or i in retired for i in support))
    moves=[];used=set()
    for i in sorted(support-retired):
        if len(moves)==deficit:break
        if p.cells[i] is None:continue
        owner,_=p.cells[i];anchor=owner[1][0]
        options=[120*k+y for k in range(p.active) for y in p.order[anchor]
                 if 120*k+y not in support and 120*k+y not in used and p.cells[120*k+y] is None]
        if options:
            j=min(options,key=lambda j:(j//120!=i//120,j));moves.append((i,j));used.add(j)
    return moves if len(moves)==deficit else None

def local_plan(p,support,retired,need):
    fallback=first_plan(p,support,retired,need)
    if not COST_AWARE or not fallback:return fallback
    # Same admissible direct moves; choose least transport edges first.
    edges=[]
    for i in sorted(support-retired):
        if p.cells[i] is None:continue
        anchor=p.cells[i][0][1][0]
        for k in range(p.active):
            for y in p.order[anchor]:
                j=120*k+y
                if j in support or p.cells[j] is not None:continue
                h=len(path(i%120,y,anchor))-1
                edges.append((h+int(i//120!=k),i,j))
    seen_i=set();seen_j=set();out=[]
    for _,i,j in sorted(edges):
        if i in seen_i or j in seen_j:continue
        seen_i.add(i);seen_j.add(j);out.append((i,j))
        if len(out)==len(fallback):break
    def cost(moves):
        return sum(len(path(i%120,j%120,p.cells[i][0][1][0]))-1+int(i//120!=j//120) for i,j in moves)
    return out if len(out)==len(fallback) and cost(out)<cost(fallback) else fallback

code=inspect.getsource(r.recover).replace('moves=plan(p,support,retired,need)','moves=local_plan(p,support,retired,need)\n        assert first_plan(p,support,retired,need)==plan(p,support,retired,need)')
code=code.replace('    for i,j in moves:\n        r,k,pos=live[i]', '''    for i,j in moves:
        owner,digits=p.cells[i];assert digits is not None
        hops,seam,words,recovered=transfer(i,j,owner[1][0],digits,BUS)
        st['hops']+=hops;st['seams']+=seam;st['words']+=words
        st['movement_ticks']+=words+hops+seam+1
        r,k,pos=live[i]''')
code=code.replace('p.cells[j]=p.cells[i];p.cells[i]=None','p.cells[j]=(owner,recovered);p.cells[i]=None')
code=code.replace("    print('RECOVER',now,'counts',counts,'lane',d,'moves',n,'free',120*p.active-p.used,flush=True)","")
ns=dict(r.ns,v=v,plan=r.plan,inventory=r.inventory,local_plan=local_plan,first_plan=first_plan,transfer=transfer,BUS=BUS);exec(code,ns)
source=r.src.replace("unresolved=st['unresolved']","unresolved=st['unresolved'],hops=st['hops'],seams=st['seams'],words=st['words'],movement_ticks=st['movement_ticks'],physical_ticks=now+st['movement_ticks']")
exec(source,ns)
run=ns['run']

def controls():
    rng=Random(25025);hist=Counter();n=0
    for a in range(120):
        for b in range(120):
            d=tuple(rng.choice((-(1<<27),(1<<27)-1,rng.randrange(-(1<<27),1<<27))) for _ in range(8))
            h,s,w,recovered=transfer(a,b+120,a,d,8);hist[h]+=1;n+=1
            assert s==1 and w==(h+s)*ceil(FRAME/8)
    print('CONTROLS',n,'all ordered pairs with seam',sorted(hist.items()),'frame_bits',FRAME,flush=True)

if __name__=='__main__':
    import sys
    suite=sys.argv[1] if len(sys.argv)>1 else 'early'
    COST_AWARE='cost' in sys.argv[2:]
    if suite=='controls':controls()
    elif suite=='early':
        for seed in range(301,307):
            for mode in (3,4):assert run(128,.35,150,seed,2,0,0,reuse=mode,limit=5000,recover_at=0)['done']
    elif suite=='stress':
        for mode in (2,3,4):assert run(128,.5,200,401,2,0,0,reuse=mode,limit=5000,recover_at=0)['done']
