#!/usr/bin/env python3
"""Independent regression tests for native geometry, logic, and SAT solver."""
from itertools import product
from random import Random
from fractions import Fraction
from collections import Counter
import carrier as C
import ternary as T
from solver import solve, brute_count, witness_ok, Limits, parse_dimacs, native_clause_factor, direct_clause_factor, Engine

def verify():
    V=C.vertices(); K=C.h24(); Q=C.q8(); hs=C.power(C.H,2)
    assert len(V)==120 and len(K)==24 and len(Q)==8
    assert len(set(V))==120
    for p,q in product(V,repeat=2):
        assert C.qmul(p,q) in V
        assert C.dot4(p,p)==(4,0)
        a=C.qadd(p,q); b=C.qsub(p,q)
        assert C.dot4(a,b)==C.Z
        assert C.add(C.dot4(a,a),C.dot4(b,b))==(16,0)
        assert C.sub(C.dot4(a,a),C.dot4(b,b))==C.scale(C.dot4(p,q),4)
    print("PASS 14,400 native products and signed golden overlap identities")
    assert C.power(C.ALPHA,5)==C.NEGONE and C.power(C.ALPHA,10)==C.ONE
    assert C.gate_and(C.ALPHA,C.ALPHA)==C.ALPHA
    B=[C.mask_bits(m) for m in range(16)]
    assert {C.truth_vertex(b) for b in B if sum(b)%2==0}=={C.qmul(q,C.H) for q in Q}
    assert {C.truth_vertex(b) for b in B if sum(b)%2==1}=={C.qmul(q,hs) for q in Q}
    assert {C.walsh_vertex(q) for q in K}==K
    assert all(C.walsh_vertex(C.walsh_vertex(q))==q for q in K)
    for b,x,y in product(B,(0,1),(0,1)):
        assert C.gate_word(b,x,y)==C.power(C.ALPHA,b[2*x+y])
    print("PASS 24-cell spectral involution, affine/nonlinear cosets, all 64 gate words")
    assert all(orb[(i+15)%30]==C.qneg(q) for orb in C.clocks() for i,q in enumerate(orb))
    perm=[C.phase_permutation(b) for b in B]
    assert len(set(perm))==16
    for i,j in product(range(16),repeat=2):
        assert tuple(perm[i][v] for v in perm[j])==perm[i^j]
    print("PASS four H30 clocks, 16 phase masks, 256 full-carrier compositions")
    for g,p,q in product(B,T.VALID,T.VALID):
        a,b=T.unfold(p); c,d=T.unfold(q)
        expected=T.fold(*(1-2*g[2*((1-x)//2)+(1-y)//2] for x,y in ((a,c),(b,d))))
        assert T.gate(g,p,q)==expected
    print("PASS all 256 combinations of operator and ternary input pairs")
    for f,g,h in product(B,repeat=3):
        # Compose every outer gate with two inner binary truth operators, on two faces.
        expected=tuple(f[2*x+y] for x,y in zip(g,h))
        result=[]
        for k in (0,2):
            pair=T.gate(f,T.fold(1-2*g[k],1-2*g[k+1]),T.fold(1-2*h[k],1-2*h[k+1]))
            result.extend((1-x)//2 for x in T.unfold(pair))
        assert tuple(result)==expected
    print("PASS 4,096 full ternary operator compositions")
    hist=Counter(C.qmul(C.conj(C.truth_vertex(a)),C.truth_vertex(b)) for a,b in product(B,repeat=2))
    assert len(hist)==24 and Counter(hist.values())==Counter({16:8,8:16})
    for a,b in product(B,repeat=2):
        av=tuple(1-2*x for x in a);bv=tuple(1-2*x for x in b)
        r,s,d=T.signed_overlap(av,bv)
        assert r==Fraction(sum(x*y for x,y in zip(av,bv)),4) and s+d==1
        assert 1-Fraction(sum(av),4)-Fraction(sum(bv),4)+r==sum(x*y for x,y in zip(a,b))
    print("PASS 256 three-input relative folds and signed-overlap conjunctions")
    clause_checks=0
    for k in range(4):
        for signs in product((-1,1),repeat=k):
            cl=tuple(s*(i+1) for i,s in enumerate(signs))
            assert native_clause_factor(cl)==direct_clause_factor(cl)
            clause_checks+=1
    assert native_clause_factor((1,-1))==direct_clause_factor((1,-1))
    print(f"PASS native H24 clause compiler matches independent algebra for {clause_checks} signed 0-3-literal clauses + tautology")
    rng=Random(2468)
    for w in range(7,11):
        masks=[sum(((m>>i)&1)<<(2*i) for i in range(w)) for m in range(1<<w)]
        a={m:rng.randint(-9,9) for m in masks};b={m:rng.randint(-7,7) for m in masks}
        a={m:v for m,v in a.items() if v};b={m:v for m,v in b.items() if v}
        g=Engine(Limits(max_products=2_000_000),"hybrid");s=Engine(Limits(max_products=2_000_000),"sparse")
        x={};y={}
        g.convolve_add(x,a,b);s.convolve_add(y,a,b)
        assert x==y and g.stats.transform_joins==1
    print("PASS dense recursive signed-transform convolution versus independent sparse XOR convolution, 4 noncontiguous support widths")
    # The important negative control: wrong merge would give 1/4, exact fold gives 0.
    sat=solve(1,[(1,),(-1,)])
    assert sat.status=="UNSAT" and sat.count==0 and sat.stats.differential_channels_used>0
    x=(1,1,-1,-1);y=(1,-1,1,-1);z=tuple(a*b for a,b in zip(x,y))
    assert T.signed_overlap(z,z)[0]==1 and T.signed_overlap(z,tuple(-a for a in z))[0]==-1
    print("PASS shared-variable contradiction and higher-order XOR/XNOR controls")
    cases=[(0,[]),(0,[[]]),(5,[]),(5,[(1,-1)]),(5,[(1,1,1)]),(5,[(1,),(-1,)]),(3,[(1,2,3)]),(2,[[],(1,)]),(3,[(1,2),(-1,2)])]
    r=Random(120246)
    # Unfiltered random 3-CNF and random mixed clauses with repeat/tautology controls.
    for n in range(3,11):
        for t in range(24):
            m=max(1,int(4.25*n)+r.randrange(-5,6))
            cases.append((n,[tuple(i if r.randrange(2) else -i for i in r.sample(range(1,n+1),3)) for _ in range(m)]))
        for t in range(12):
            cases.append((n,[tuple(r.choice((-1,1))*r.randrange(1,n+1) for _ in range(r.randrange(1,5))) for _ in range(r.randrange(0,20))]))
    results=Counter()
    for n,cs in cases:
        exact=brute_count(n,cs)
        for order in ("min-frontier","natural"):
            out=solve(n,cs,order=order)
            assert out.count==exact,(n,cs,out,exact)
            assert out.status==("SAT" if exact else "UNSAT")
            if exact:assert witness_ok(cs,out.witness)
            results[out.status]+=1
    print(f"PASS {len(cases)*2} solver/oracle comparisons over {len(cases)} formulas, both orders; {dict(results)}")
    n,cs=parse_dimacs("c example\np cnf 3 2\n1 -2\n3 0\n-1 0\n")
    assert n==3 and cs==((1,-2,3),(-1,))
    assert solve(n,cs).count==brute_count(n,cs)
    unknown=solve(3,[(1,2,3),(-1,-2,-3)],limits=Limits(max_products=1))
    assert unknown.status=="UNKNOWN_BUDGET" and unknown.count is None and unknown.witness is None
    print("PASS DIMACS parsing and fail-closed budget status")
    print("ALL IAM BOOLEAN v0.1 VERIFICATIONS PASSED")

if __name__=="__main__":verify()
