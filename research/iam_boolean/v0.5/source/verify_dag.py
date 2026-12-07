"""Reproducible independent regression coverage for compressed folded states."""
from random import Random
from collections import Counter
from itertools import product
from fold_dag import FoldDAG,DAGLimits,solve_dag,ZERO,ONE
from solver import brute_count,witness_ok
from bench import fib,chain_nae

def verify():
    # The finite-difference branch basis and canonical content reduction.
    d=FoldDAG(2,[0,1],DAGLimits())
    p=d.intern(1,(2,0),(4,0));q=d.intern(1,(3,0),(6,0))
    assert p[1]==q[1] and p[0]==2 and q[0]==3
    assert d.intern(0,p,p)==p
    r=d.add(p,q);t=d.mul(p,q)
    for x in range(4):
        a=d.evaluate(p,x);b=d.evaluate(q,x)
        assert d.evaluate(r,x)==a+b and d.evaluate(t,x)==a*b
    a=d.intern(0,ZERO,ONE);b=d.intern(0,ONE,ZERO)
    for join in ('pairwise','fused'):
        d.join=join
        assert d.contract([a,b],0)==ZERO
        assert d.contract([a,a],0)==ONE
    print('PASS canonical shared suffix, gcd scales, exact branch products and signed contradiction')
    # Full fused polynomial contraction on random non-Boolean count factors:
    # check each output for every assignment, not just aggregate counts.
    rng=Random(629)
    checks=0
    for i in range(120):
        d=FoldDAG(5,list(range(5)),DAGLimits())
        def tree(r):
            if r==5:return rng.randrange(0,7),0
            return d.intern(r,tree(r+1),tree(r+1))
        es=[tree(0) for _ in range(2+i%4)]
        a=d.contract(es,0)
        for x in range(0,32,2):
            v=1;w=1
            for e in es:v*=d.evaluate(e,x);w*=d.evaluate(e,x|1)
            assert d.evaluate(a,x)==v+w
            checks+=1
    print(f'PASS {checks} explicit integer-factor fused signed contraction checks')
    r=Random(5619);counts=Counter();collections=0
    for n in range(11):
        for i in range(45):
            cs=[tuple(r.choice((-1,1))*r.randrange(1,n+1) for _ in range(r.randrange(0,6))) for _ in range(r.randrange(0,25))] if n else ([] if i%2 else [()])
            ref=brute_count(n,cs)
            for order,join in product(('natural','min-frontier'),('pairwise','fused')):
                out=solve_dag(n,cs,order=order,limits=DAGLimits(gc_threshold=8),join=join)
                assert out.count==ref and out.status==('SAT' if ref else 'UNSAT')
                if ref:assert witness_ok(cs,out.witness)
                counts[out.status]+=1;collections+=out.stats.collections
    print(f'PASS {sum(counts.values())} solver/brute counts, {dict(counts)}, {collections} actual collections')
    # High-width counterexample to coefficient count as a necessary bound:
    # one k-input OR has 2^k nonzero Walsh coefficients and k DAG nodes.
    for k in (5,20,64,256):
        out=solve_dag(k,[tuple(range(1,k+1))])
        assert out.count==(1<<k)-1
        assert out.stats.peak_reachable_nodes==k
        assert witness_ok([tuple(range(1,k+1))],out.witness)
        print(f'PASS wide OR k={k} has 2^{k} nonzero Walsh terms, {k} active DAG nodes at initial compile')
    # A chain supports independent closed-form exact counting at larger scale.
    out=solve_dag(512,chain_nae(512),witness=False)
    assert out.count==2*fib(513)
    print('PASS 512-variable structured chain without witness history')
    for limits in (DAGLimits(max_nodes=1),DAGLimits(max_work=1),DAGLimits(max_cache=1)):
        cs=[(1,2,3),(-1,-2,-3),(1,-2,3),(2,3,4),(-1,2,-4)]
        out=solve_dag(4,cs,limits=limits)
        assert out.status=='UNKNOWN_BUDGET' and out.count is None and out.witness is None,(limits,out)
    print('PASS node/work/cache limits fail closed')
    rr=Random(23);flushes=0
    for i in range(80):
        n=8;c=[tuple(rr.choice((-1,1))*v for v in rr.sample(range(1,n+1),3)) for _ in range(32)]
        out=solve_dag(n,c,limits=DAGLimits(max_cache=12,gc_threshold=15),cache_policy='evict')
        assert out.count==brute_count(n,c)
        flushes+=out.stats.cache_flushes
    assert flushes>0
    print(f'PASS 80 bounded-cache exact counts, {flushes} cache flushes')
    print('ALL COMPRESSED FOLD DAG VERIFICATIONS PASSED')

if __name__=='__main__':verify()
