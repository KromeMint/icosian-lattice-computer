from itertools import product
from random import Random
from nonlinear import *
from solver import brute_count

def gate_clauses(out,a,b,mask):
    return [tuple(-v if u else v for v,u in zip((a,b,out),(x,y,z)))
            for x,y,z in product((0,1),repeat=3) if z!=value(mask,x,y)]

def verify(solver=solve_nonlinear):
    cases=0
    def check(n,cs,expected=None):
        nonlocal cases
        if expected is None:expected=brute_count(n,cs)
        for order in ('natural','reverse'):
            result=solver(n,cs,order=order)
            assert result.count==expected,(n,cs,expected,result.as_dict())
            assert result.status==('SAT' if expected else 'UNSAT')
        cases+=1
    # Exhaustive 256 ternary relations, all 16 operators, every output orientation.
    for r in range(256):
        cs=[tuple(-i-1 if w>>i&1 else i+1 for i in range(3)) for w in range(8) if r>>w&1]
        check(3,cs,8-r.bit_count())
    for m in range(16):
        c=gate_clauses(3,1,2,m)
        for z in (-3,3):
            check(3,c+[(z,)])
        a,b,c,d=anf(m)
        for x,y in product((0,1),repeat=2):
            assert value(m,x,y)==a^(b*x)^(c*y)^(d*x*y)
        for x,y,dx,dy in product((0,1),repeat=4):
            diff=value(m,x^dx,y^dy)^value(m,x,y)
            assert diff==(b*dx)^(c*dy)^(d*((x*dy)^(y*dx)^(dx*dy)))
    r=Random(642)
    for _ in range(250):
        n=r.randrange(1,10)
        cs=[tuple(r.choice((-1,1))*r.randrange(1,n+1) for _ in range(r.randrange(1,5))) for _ in range(r.randrange(25))]
        check(n,cs)
    for _ in range(200):
        n=9;cs=[]
        for j in range(3,10):
            a,b=r.sample([v for v in range(1,n+1) if v!=j],2)
            cs+=gate_clauses(j,a,b,r.randrange(16))
        cs+=[(r.choice((-1,1))*r.randrange(1,n+1),) for _ in range(2)]
        check(n,cs)
        # Signed, permuted equivalent formula.
        perm=list(range(1,n+1));r.shuffle(perm);flips=[r.choice((-1,1)) for _ in perm]
        transformed=[tuple((1 if v>0 else -1)*flips[abs(v)-1]*perm[abs(v)-1] for v in c) for c in cs]
        check(n,transformed,brute_count(n,cs))
    check(0,[],1);check(0,[()],0);check(7,[],128);check(2,[(1,),(-1,)],0)
    # Common three-clause Tseitin AND/OR gates, with shared short premises.
    def tseitin(y,a,b,kind):
        return [(-a,-b,y),(a,-y),(b,-y)] if kind=='and' else [(a,b,-y),(-a,y),(-b,y)]
    for _ in range(100):
        cs=[]
        for j in range(3,10):
            a,b=r.sample(range(1,j),2)
            cs+=tseitin(j,a,b,r.choice(('and','or')))
        check(9,cs)
        g,t,seeds,res=project(9,cs,Stats(),lambda:None)
        assert len(g)==7 and len(seeds)==2 and not res
        check(9,cs+[(9,)])
    # Exact signed overlap is recoverable after nonlinear projection.
    from ternary import signed_overlap
    for _ in range(100):
        cs=[]
        for j in range(4,21):
            x,y=r.sample(range(1,j),2)
            cs+=gate_clauses(j,x,y,r.randrange(16))
        g,t,seeds,res=project(20,cs,Stats(),lambda:None)
        for _ in range(10):
            a,b=([r.randrange(2) for _ in seeds] for j in range(2))
            A,B,overlap=lift_signed_pair(20,g,t,seeds,a,b)
            assert witness_ok(cs,A) and witness_ok(cs,B) and not res
            assert [A[v-1] for v in seeds]==a and [B[v-1] for v in seeds]==b
            assert overlap==signed_overlap([1-2*v for v in A],[1-2*v for v in B])[0]
    # Two directed definitions with a residual equality; no illegal cyclic deletion.
    check(3,gate_clauses(3,1,2,8)+gate_clauses(1,2,3,14))
    # Forced cycle between different supports, which cannot both be consumed.
    cyc=gate_clauses(3,1,2,8)+gate_clauses(1,3,4,14)
    check(4,cyc)
    for l in (Limits(max_work=1),Limits(max_nodes=1),Limits(max_cache=1),Limits(max_bits=1)):
        o=solver(8,[(1,2,3),(4,5,6)],limits=l)
        assert o.status=='UNKNOWN_BUDGET' and o.count is None and o.witness is None
    print('NONLINEAR VERIFIED:',cases,'formulas x 2 orders; all 16 native gates, finite-difference and signed-lift identities; budget checks')

if __name__=='__main__':verify()
