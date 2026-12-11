#!/usr/bin/env python3
"""Independent mathematical and capacity cross-checks, not the V31-V34 runners."""
from service_v14 import G,H,C,SEEDS
from native_lag_v2 import T,INV,E,V,N
from native_lag_v4 import seat,prod,conj,sig,ONE,depth,powq
from pool_v20 import Pool
from collections import Counter,deque
from random import Random
from math import factorial
Q=list(map(seat,range(120)));S=list(map(sig,Q));neg=next(i for i,x in enumerate(V) if x==tuple((-a,-b) for a,b in V[E]))
assert len(set(Q))==120 and len(set(S))==120
assert all(prod(Q[i],Q[j])==Q[T[i][j]] and sig(prod(Q[i],Q[j]))==prod(S[i],S[j]) for i in range(120) for j in range(120))
products=Counter(prod(a,b) for a in Q for b in S);assert len(products)==600 and set(products.values())=={24}
assert len(set(Q)&set(S))==24 and len(set(Q+S))==216
assert all(prod(z,conj(z))==ONE for z in products)
assert Counter(depth(z) for z in products)=={0:216,1:384}
assert sum(map(len,N))==3600
print('MIXED pairs 14400 products 600 multiplicity 24 union 216 shared 24 depth_hist',dict(Counter(depth(z) for z in products)),flush=True)
M=prod(Q[G[E]],S[H[E]])
assert depth(M)==1
for n in range(257):assert depth(powq(M,n))==n and prod(powq(M,n),powq(conj(M),n))==ONE
print('MIXED depth/inverse powers 257 max_power 256',flush=True)
def mul(a,b):return T[a[0]][b[0]],T[a[1]][b[1]]
def walk(gen):
    seen={(E,E)};todo=deque(seen)
    while todo:
        a=todo.popleft()
        for g in gen:
            b=mul(g,a)
            if b not in seen:seen.add(b);todo.append(b)
    return seen
def act(a,x):return T[T[a[0]][x]][INV[a[1]]]
g,h=G[E],H[E];base=[(g,E),(h,E),(g,INV[h])]
for name,gen in [('registered',base),('extended',base+[(E,g),(E,h)])]:
    seen=walk(gen);projected={min((l,r),(T[neg][l],T[neg][r])) for l,r in seen}
    hist=Counter(sum(act(a,x)==x for a in projected) for x in range(120))
    assert len(projected)==(360 if name=='registered' else 7200)
    assert hist==({3:120} if name=='registered' else {60:120})
    print('HOLONOMY',name,'lifted',len(seen),'projected',len(projected),'stabilizers',dict(hist),flush=True)
rng=Random(1211)
for plates in (1,2):
    p=Pool(plates);p.active=plates
    for i in range(120*plates):
        o=('bench',i);assert p.reserve(i%120,(1,),(o,))[0]==(i,);p.write((i,),o,(tuple(rng.randrange(-2**27,2**27) for _ in range(8)),))
    n=0; comparisons=0
    for i in range(120*plates):
        o=('bench',i)
        for bit in range(224):
            before=p.cells[:];a=list(p.read((i,),o)[0]);j,k=divmod(bit,28);u=(a[j]&((1<<28)-1))^(1<<k);a[j]=u-(1<<28) if u&(1<<27) else u
            p.free((i,),o);assert p.reserve(i%120,(1,),(o,))[0]==(i,);p.write((i,),o,(tuple(a),));assert p.read((i,),o)==(tuple(a),)
            assert p.cells[:i]==before[:i] and p.cells[i+1:]==before[i+1:];n+=1;comparisons+=len(before)-1
    for i in range(120*plates):p.free((i,),('bench',i))
    p.check();assert not p.used;print('POOL',plates,'bit_writes',n,'other_cell_comparisons',comparisons,'drained',flush=True)
checks=0
for n in range(13):
    a=[k**n for k in range(40)]
    for _ in range(n):a=[y-x for x,y in zip(a,a[1:])]
    assert all(x==factorial(n) for x in a);checks+=len(a)
    assert all(y-x==0 for x,y in zip(a,a[1:]));checks+=len(a)-1
print('STRING difference-root and terminator checks',checks,'degrees 0..12; independent identity only',flush=True)
