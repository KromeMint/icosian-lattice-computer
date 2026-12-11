"""Brute-force check of direct-deficit certificates on real geometric supports."""
from contention_match import certificate
from contention_v1 import possible
from pool_v20 import Pool
from random import Random

rng=Random(1211)
checks=0;positive=0;negative=0;partial=0
for n in range(600):
    p=Pool(1);x=n%120;S=set(p.order[x]);inside=rng.sample(sorted(S),6);outside=rng.sample(sorted(set(range(120))-S),6)
    pins=set(range(120))-set(inside)-set(outside)
    p.cells=[(('pin',i,i),(0,)*8) if i in pins else None for i in range(120)]
    retired=set();edges={}
    for i in inside:
        anchor=rng.choice(p.order[i]);p.cells[i]=((0,(anchor,(1,0)),0),(0,)*8)
        choice=rng.randrange(5)
        if choice==0:pins.add(i)
        elif choice==1:p.cells[i]=(p.cells[i][0],None)
        elif choice==2:retired.add(i)
        else:edges[i]=set(p.order[anchor])&set(outside)
    # Exhaustive independent oracle over small eligible source sets.
    sources=list(edges)
    def best(k,used):
        if k==len(sources):return 0
        return max([best(k+1,used)]+[1+best(k+1,used|{j}) for j in edges[sources[k]]-used])
    cap=best(0,set());avail=len(retired)
    for d in range(7):
        plan=certificate(p,S,retired,pins,avail+d)
        assert (plan is not None)==(d<=cap)
        assert possible(p,S,retired,pins,avail+d)==(d==0 or cap>0)
        if plan is None:negative+=1;partial+=cap>0
        else:
            positive+=1;assert len(plan)==d and len({i for i,j in plan})==len({j for i,j in plan})==d
            assert all(i in edges and j in edges[i] for i,j in plan)
        checks+=1
print('CERTIFICATE_CONTROLS',checks,'positive',positive,'negative',negative,'partial_not_complete',partial,flush=True)
