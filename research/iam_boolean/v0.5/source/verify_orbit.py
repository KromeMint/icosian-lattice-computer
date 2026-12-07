"""Native transport, signed orbit, affine/string and full solver regressions."""
from itertools import product
from random import Random
from collections import Counter
from symmetry import *
from orbit_stream import *
from bench_orbit import parity_clauses,parity_chain,equality_mixed,replicated
from solver import brute_count,witness_ok

def verify():
    print('PASS native signed face transports:',validate_carrier())
    # The input orbit classes for 16 truth words, NOT output-negation classes.
    unseen=set(range(16));orbits=[]
    while unseen:
        m=min(unseen);b=C.mask_bits(m)
        os={sum(b[p[i]]<<i for i in range(4)) for p in face_permutations()}
        unseen-=os;orbits.append(sorted(os))
    assert orbits==[[0],[1,2,4,8],[3,5,10,12],[6,9],[7,11,13,14],[15]]
    print('PASS six input-relabeling orbits of the sixteen Boolean operators')
    # All 256 possible truth relations on 3 variables; compare affine detector
    # independently by pairwise XOR closure of translated allowed word set.
    for allowed_mask in range(256):
        a={w for w in range(8) if allowed_mask>>w&1}
        state=tuple(sorted((7^w,w) for w in range(8) if w not in a))
        if not state:continue # universal relation has no represented support
        af=affine_system(state)
        if not a:assert af is not None and not af[1]
        else:
            o=min(a);delta={w^o for w in a}
            linear=all(x^y in delta for x in delta for y in delta)
            assert (af is not None)==linear
            if linear:
                basis,ok=af;assert ok and 1<<(3-len(basis))==len(a)
                assert {w for w in range(8) if all(((m&w).bit_count()&1)==b for m,b in basis.values())}==a
    print('PASS exhaustive 256 ternary truth-set affine classification (universal relation implicit)')
    # Every signed cycle on 2..8 vertices: exact parity and H30 holonomy
    # consistency. A balanced cycle leaves one free bit.
    checks=0
    for n in range(2,9):
        for flags in product((0,1),repeat=n):
            cs=[c for i,b in enumerate(flags) for c in parity_clauses((i+1,(i+1)%n+1),b)]
            ref=2 if sum(flags)%2==0 else 0
            assert (sum(15*b for b in flags)%30==0)==bool(ref)
            out=solve_orbit(n,cs)
            assert out.count==ref
            checks+=1
    print(f'PASS {checks} signed relation cycles against exact H30 phase balance')
    # Exact small orbit canonicalization under arbitrary signed labels.
    rr=Random(7);keys=0
    for n in range(1,5):
        for i in range(12):
            st=set()
            for _ in range(7):
                p=rr.randrange(1<<n);q=rr.randrange(1<<n)&~p
                if p|q:st.add((p,q))
            st=tuple(sorted(st));perm=list(range(n));rr.shuffle(perm)
            other=transport(st,{v:(perm[v],rr.randrange(2)) for v in range(n)})
            assert signed_orbit_key(st,exact_small=4)==signed_orbit_key(other,exact_small=4)
            # If heuristic keys collide, the explicit transported formula
            # is an isomorphism certificate. Check counts independently.
            k1=signed_orbit_key(st);k2=signed_orbit_key(other)
            def decode(s):return [tuple([v+1 for v in bits(p)]+[-v-1 for v in bits(q)]) for p,q in s]
            assert brute_count(n,decode(st))==brute_count(n,decode(other))
            if k1==k2:keys+=1
    print(f'PASS 48 signed-orbit transports, heuristic matched {keys}/48')
    r=Random(47);counts=Counter()
    for n in range(11):
        for i in range(75):
            c=[tuple(r.choice((-1,1))*r.randrange(1,n+1) for _ in range(r.randrange(0,6))) for _ in range(r.randrange(0,30))] if n else ([] if i%2 else [()])
            ref=brute_count(n,c)
            for orbit,linear in product((False,True),repeat=2):
                out=solve_orbit(n,c,orbit=orbit,linear=linear)
                assert out.count==ref and out.status==('SAT' if ref else 'UNSAT')
                if ref:assert witness_ok(c,out.witness)
                counts[out.status]+=1
    print(f'PASS {sum(counts.values())} independent count checks on four ablations {dict(counts)}')
    # Ensure affine and mixed signed equality reductions actually fire at scale.
    for n in (128,512,1024):
        a=solve_orbit(n,parity_chain(n))
        assert a.count==4 and a.stats.affine_rank==n-2 and a.stats.states_expanded==1
        b=solve_orbit(n,equality_mixed(n))
        assert b.count==1 and b.stats.variables_identified==n-1
    print('PASS affine rank and mixed equality chain at 128,512,1024 variables')
    n,c,ref=replicated(16)
    raw=solve_orbit(n,c,orbit=False,linear=True);oq=solve_orbit(n,c,orbit=True,linear=True)
    assert raw.count==oq.count==ref and oq.stats.orbit_hits>0
    print(f'PASS signed replicas: states {raw.stats.states_expanded} -> {oq.stats.states_expanded}, orbit hits {oq.stats.orbit_hits}')
    for lim in (OrbitLimits(max_work=1),OrbitLimits(max_cache=1),OrbitLimits(max_bits=1)):
        out=solve_orbit(12,[(1,2,3),(-1,-2,3),(4,5,6)],limits=lim)
        assert out.status=='UNKNOWN_BUDGET' and out.count is None and out.witness is None
    print('PASS work/memo/count-bits fail closed')
    # High-rank affine core plus nonlinear clauses (project all constraints).
    from bench_core import mixed_core
    for n,d in ((64,2),(256,2),(1024,2),(1024,8),(1024,12)):
        cs,ref=mixed_core(n,d)
        out=solve_orbit(n,cs,core_width=16)
        assert out.count==ref and out.stats.projection_used==1
        assert out.stats.projection_rank==n-d and out.stats.projection_patterns==1<<d
    r=Random(9701);used=0;total=0
    for n in range(1,10):
        for t in range(50):
            cs=[tuple(r.choice((-1,1))*r.randrange(1,n+1) for _ in range(r.randrange(1,5))) for _ in range(r.randrange(1,16))]
            if n>=2:
                a,b=r.sample(range(1,n+1),2)
                cs.extend([(a,b),(-a,-b)] if t%2 else [(a,-b),(-a,b)])
            ref=brute_count(n,cs);out=solve_orbit(n,cs,core_width=8)
            assert out.count==ref and (not ref or witness_ok(cs,out.witness))
            used+=out.stats.projection_used;total+=1
    assert used>0
    print(f'PASS {total} affine core projection checks and {used} actual projections; five large mixed-core references')
    print('ALL NATIVE ORBIT/LINEAR VERIFICATIONS PASSED')

if __name__=='__main__':verify()
