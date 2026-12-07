"""Independent interval-join and quotient-coordinate verification."""
from random import Random
from math import prod,isqrt
from interval_join import prepare,join_interval
from interval_join import search as join_search
from lane_index import search as lane_search,fold_lanes,index_bounds
from compressed_phase import phase_classes,search as old_search
from signed_square import allowed_phases

def run():
    rng=Random(120301)
    queries=fold_cases=controls=matched=0
    # Both interval algorithms versus direct enumeration, including
    # negative integers, crossed cycles, singleton and empty intervals.
    for _ in range(500):
        ms=rng.sample([2,3,5,7,11,13],rng.randrange(0,5))
        parts=[(m,tuple(r for r in range(m) if rng.randrange(3)!=0)) for m in ms]
        M=prod(ms);lo=rng.randrange(-2*M,2*M+1);hi=lo+rng.randrange(-1,2*M+1)
        J=prepare(parts)
        expected=[a for a in range(lo,hi+1) if all(a%m in S for m,S in parts)]
        for method in ('bisect','sweep'):
            d=dict(period_queries=0,row_queries=0)
            actual=list(join_interval(J,lo,hi,d,method))
            assert sorted(actual)==expected and len(actual)==len(set(actual)),(parts,lo,hi,actual,expected)
            queries+=1
    for _ in range(200):
        N=rng.randrange(1,100000,2);e=rng.randrange(3,24);lo=rng.randrange(-2000,2000);hi=lo+rng.randrange(1,3000)
        ps=tuple((p,frozenset(allowed_phases(N,p))) for p in (7,11,13))
        ls,_=phase_classes(N,e)
        for depth in range(4):
            folded,nodes=fold_lanes(ls,ps,lo,hi,depth,rng.randrange(1,25))
            got=[]
            for r,h,j in folded:
                a,b=index_bounds(r,h,lo,hi)
                for n in range(a,b+1):
                    x=r+h*n
                    if all(x%p in S for p,S in ps[j:]):got.append(x)
            want=[x for x in range(lo,hi+1) if any(x%l.period==l.residue for l in ls) and all(x%p in S for p,S in ps)]
            assert sorted(got)==want and len(got)==len(set(got))
            fold_cases+=1
    # Full factor sets by direct division; use prime squares, primes,
    # nonunit cases, multi-factor composites and independent random products.
    for k in range(2,10):
        L,H=1<<(k-1),(1<<k)-1
        Ns={rng.randrange(L*L,H*H+1)|1 for _ in range(18)}
        Ns.update((rng.randrange(L,H+1)|1)*(rng.randrange(L,H+1)|1) for _ in range(12))
        for N in Ns:
            want=[(p,N//p) for p in range(L,H+1) if N%p==0 and p<=N//p<=H]
            e=rng.randrange(3,14);ps=(7,11,13,17)
            for r in (join_search(N,k,e,ps,method='sweep',window=71),
                      lane_search(N,k,e,ps,chunk=37,window=73,fold=3,fold_min=1,direct_cutoff=2)):
                assert r['status']=='EXACT' and r['factors']==want,(N,k,r,want)
                controls+=1
    # Exact compatibility with prior complete wheel and truncated scan;
    # all candidates checked in ascending mean, not just final factors.
    for _ in range(150):
        k=rng.randrange(8,14);L,H=1<<(k-1),(1<<k)-1;N=(rng.randrange(L,H+1)|1)*(rng.randrange(L,H+1)|1)
        e=rng.randrange(3,16);ps=(7,11,13);projected=bool(rng.randrange(2))
        cap=rng.randrange(0,6000);f=bool(rng.randrange(2))
        a=old_search(N,k,e,ps,max_span=cap,first=f,trace=True,block_size=120,projected=projected)
        for b in (join_search(N,k,e,ps,max_span=cap,first=f,trace=True,window=211,projected=projected),
                  lane_search(N,k,e,ps,max_span=cap,first=f,trace=True,chunk=53,window=177,fold=2,fold_min=1,direct_cutoff=8,projected=projected)):
            assert (a['status'],a['factors'],a['checks'],a['trace'])==(b['status'],b['factors'],b['checks'],b['trace']),(N,k,a,b)
            matched+=1
    N=2924217869*3183760429
    assert join_search(N,32,emit_cap=0)['status']=='UNKNOWN_EMIT_BUDGET'
    assert join_search(N,32,half_cap=0)['status']=='UNKNOWN_MEMORY_BUDGET'
    assert lane_search(N,32,index_cap=0)['status']=='UNKNOWN_INDEX_BUDGET'
    assert lane_search(N,32,fold_node_cap=0)['status']=='UNKNOWN_FOLD_BUDGET'
    assert lane_search(101*103,7,candidate_cap=0)['status']=='UNKNOWN_CANDIDATE_BUDGET'
    print('PASS',queries,'signed interval join controls;',fold_cases,'disjoint fold controls;',controls,'integer factor sets;',matched,'matched trace and budget controls; explicit resource budgets')
if __name__=='__main__':run()
