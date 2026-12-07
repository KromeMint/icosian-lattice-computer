from fold_stream import solve_stream,DAGLimits
from solver import brute_count,witness_ok
from random import Random
from collections import Counter

def verify():
    r=Random(8123);a=Counter()
    for n in range(11):
        for i in range(75):
            c=[tuple(r.choice((-1,1))*r.randrange(1,n+1) for _ in range(r.randrange(0,7))) for _ in range(r.randrange(0,35))] if n else ([] if i%2 else [()])
            ref=brute_count(n,c)
            out=solve_stream(n,c)
            assert out.count==ref and out.status==('SAT' if ref else 'UNSAT')
            if ref:assert witness_ok(c,out.witness)
            a[out.status]+=1
    print(f'PASS {sum(a.values())} independent scalar residual count comparisons {dict(a)}')
    # Independent components, duplicate indicator idempotence, tautology,
    # absent variables, signed contradiction, and a wide clause.
    c=[(1,2),(1,2),(-1,2),(3,-4),(-3,-4),(5,-5)]
    out=solve_stream(9,c)
    assert out.count==128 and out.stats.independent_splits>=1
    assert solve_stream(1,[(1,),(-1,)]).count==0
    assert solve_stream(30,[tuple(range(1,31))]).count==(1<<30)-1
    out=solve_stream(4,[(1,2,3),(1,-2,4)],limits=DAGLimits(max_work=1))
    assert out.status=='UNKNOWN_BUDGET' and out.count is None and out.witness is None
    print('PASS component split, duplicate clauses, free variables, contradiction, wide clause, budget')
    print('ALL SCALAR RESIDUAL CONTRACTION VERIFICATIONS PASSED')

if __name__=='__main__':verify()
