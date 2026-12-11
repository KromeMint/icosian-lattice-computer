"""Independent exact finite geometry, lift and payload audit, not integrated HDL."""
from native_lag_v2 import V,T,INV,N,E,ORD
from native_lag_v4 import seat,sig,prod,conj,ONE,trace,depth,powq
from pool_v20 import Pool
from random import Random
from collections import Counter
from math import gcd

def geometry():
    assert len(V)==120 and all(len(n)==30 for n in N)
    units=[seat(i) for i in range(120)]; shadow=[sig(a) for a in units]
    assert len(set(units)&set(shadow))==24 and len(set(units)|set(shadow))==216
    for i in range(120):
        assert T[i][INV[i]]==E
        for j in range(120):
            assert prod(units[i],units[j])==units[T[i][j]]
            assert sig(prod(units[i],units[j]))==prod(shadow[i],shadow[j])
            for k in range(120):assert T[T[i][j]][k]==T[i][T[j][k]]
    walks=0
    for a in range(120):
        for b in N[a]:
            for c in N[b]:
                assert T[T[c][INV[b]]][T[b][INV[a]]]==T[c][INV[a]];walks+=1
    neg=next(i for i in range(120) if i!=E and ORD[i]==2)
    lifts=set();projected=set();returns=0
    for l in range(120):
        for r in range(120):
            action=tuple(T[T[l][x]][INV[r]] for x in range(120));lifts.add((l,r));projected.add(action)
            assert action==tuple(T[T[T[neg][l]][x]][INV[T[neg][r]]] for x in range(120))
            returns+=sum(x==y for x,y in enumerate(action))
    assert len(lifts)==14400 and len(projected)==7200 and returns==14400
    print('GEOMETRY',len(V),'orthogonal_edges',sum(map(len,N)),'associative_triples',120**3,'two_hop',walks,'lift_pairs',len(lifts),'projected',len(projected),'fixed_anchor_lifts',returns,flush=True)
    products=Counter(prod(a,b) for a in units for b in shadow)
    assert len(products)==600 and set(products.values())=={24}
    counts=Counter();finite=Counter()
    for q,m in products.items():
        assert prod(q,conj(q))==ONE
        d=depth(q);counts[d]+=m
        if d==0:
            o=next((i for i in (1,2,3,4,5,6,10) if powq(q,i)==ONE),None);assert o is not None;finite[o]+=m
        else:
            assert d==1
            for n in (1,2,3,8,16,32,64):assert depth(powq(q,n))==n
    assert counts=={0:5184,1:9216}
    print('MIXED',len(products),'multiplicity',24,'trace_depth',dict(sorted(counts.items())),'finite_order',dict(sorted(finite.items())),'mixed_power_depth_checks',384*7,flush=True)

def memory():
    rng=Random(1211);writes=checks=0
    for plates in (1,2):
        p=Pool(plates);p.active=plates;ids=[]
        # Fill each anchor on each plate via the real API. Order is determined by existing allocator.
        for x in range(120):
            for k in range(plates):
                owner=('test',x,k);b=p.reserve(x,(1,),[owner])[0];d=tuple(rng.randrange(-(1<<27),1<<27) for _ in range(8));p.write(b,owner,(d,));ids.append((x,b,owner))
        assert p.used==120*plates
        before=p.cells.copy();assert p.reserve(0,(1,),[('extra',)]) is None and p.cells==before
        for x,b,o in ids:
            i=b[0];original=p.read(b,o)[0]
            for k in range(224):
                a=list(original);j,bit=divmod(k,28);v=(a[j]&((1<<28)-1))^(1<<bit);a[j]=v-(1<<28) if v>>27 else v
                p.free(b,o);nb=p.reserve(x,(1,),[o])[0];assert nb==b;p.write(b,o,(tuple(a),));assert p.read(b,o)==(tuple(a),)
                assert all(p.cells[z]==before[z] for z in range(120*plates) if z!=i)
                writes+=1;checks+=120*plates-1
            p.free(b,o);assert p.reserve(x,(1,),[o])[0]==b;p.write(b,o,(original,))
        for x,b,o in ids:p.free(b,o)
        p.check();assert p.used==0
        print('MEMORY plates',plates,'payload_bits',120*plates*224,'full_drain',p.used,flush=True)
    print('MEMORY_TOTAL bit_writes',writes,'other_cell_checks',checks,flush=True)
if __name__=='__main__':geometry();memory()
