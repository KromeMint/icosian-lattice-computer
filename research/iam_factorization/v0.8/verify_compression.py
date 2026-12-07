from compressed_phase import *
from signed_square import paired_phase_projection
from random import Random
from math import gcd
def run():
    criterion=0;projections=0;large=0;blocks=0;factor_sets=0;density=0;aligned=0
    for e in range(1,13):
        qr={r*r%(1<<e) for r in range(1<<e)}
        for d in range(1<<e):
            assert square2(d,e)==(d in qr),(d,e)
            criterion+=1
    rng=Random(41206)
    for e in range(3,11):
        M=15*(1<<e)
        Ns=list(range(1,2*M,2)) if e<=5 else [rng.randrange(1,2*M,2) for _ in range(24)]
        for N in Ns:
            for projected in (False,True):
                lanes,nodes=phase_classes(N,e,projected)
                actual=[r for l in lanes for r in range(l.residue,M,l.period)]
                expected=paired_phase_projection(N,M) if projected else allowed_phases(N,M)
                assert len(set(actual))==len(actual)
                assert sorted(actual)==list(expected),(N,e,projected)
                assert count_phases(lanes,M)==len(expected)
                assert all(l.period%120==0 for l in lanes)
                assert nodes<=64*(e+1)
                projections+=1
    for e in (20,32,64,128,256):
        for N in [1,17,41,7,9,25,2**127+1,2**255-1]+[rng.getrandbits(256)|1 for _ in range(25)]:
            for projected in (False,True):
                lanes,nodes=phase_classes(N,e,projected)
                for j in range(80):
                    if j<len(lanes):
                        l=lanes[j];a=l.residue+l.period*rng.randrange(1<<64)
                    else:a=rng.getrandbits(300)
                    actual=sum(a%l.period==l.residue for l in lanes)
                    expected=(square2(a*a-N,e+int(projected)) and (a*a-N)%15 in {x*x%15 for x in range(15)})
                    assert actual==expected,(N,e,a)
                    large+=1
    for p in (7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67):
        qr={x*x%p for x in range(p)}
        for N in range(p):
            actual=prime_mask(N,p).bit_count()
            assert actual==(p if N==0 else (p+(1 if N in qr else -1))//2)
            density+=1
    for _ in range(350):
        N=rng.randrange(1,100000,2);e=rng.randrange(3,65)
        lanes,_=phase_classes(N,e);ps=(7,11,13,17)
        patterns=tuple((p,prime_mask(N,p)) for p in ps)
        start=rng.randrange(-100000,100000);size=rng.randrange(1,400)
        x=block_mask(lanes,patterns,start,size)
        expected=[i for i in range(size) if square2((start+i)**2-N,e+1) and
                  all(((start+i)**2-N)%p in {b*b%p for b in range(p)} for p in (15,*ps))]
        assert list(set_positions(x))==expected
        blocks+=1
    # Independent complete factor-set comparison, including small nonunits,
    # prime squares, composites, empty intervals and multiple factorizations.
    for k in range(2,9):
        L,H=1<<(k-1),(1<<k)-1
        numbers={rng.randrange(L*L,H*H+1)|1 for _ in range(35)}
        numbers.update(p*q for p,q in [(rng.randrange(L,H+1)|1,rng.randrange(L,H+1)|1) for _ in range(65)])
        for N in numbers:
            expected=[(p,N//p) for p in range(L,H+1) if N%p==0 and p<=N//p<=H]
            for ps in ((),(7,11,13)):
                out=search(N,k,e=64,primes=ps,block_size=37,trace=True)
                assert out['status']=='EXACT' and sorted(out['factors'])==expected,(N,k,ps,out,expected)
                factor_sets+=1
    # Exercise the optimized stable-base path, variable periods, partial
    # final blocks and arbitrary blocks independently against exact trial.
    for _ in range(100):
        k=rng.randrange(9,15);L,H=1<<(k-1),(1<<k)-1
        p,q=sorted((rng.randrange(L,H+1)|1,rng.randrange(L,H+1)|1))
        N=p*q
        expected=[(x,N//x) for x in range(L,H+1) if N%x==0 and x<=N//x<=H]
        for width in (120,240,960,997):
            out=search(N,k,64,(7,11,13,17),block_size=width)
            assert out['status']=='EXACT' and sorted(out['factors'])==expected,(N,k,width,out,expected)
            aligned+=1
    # Explicit budget tests and exact clipping.
    N=2924217869*3183760429
    assert search(N,32,limit=0)['status']=='UNKNOWN_CHECK_BUDGET'
    assert search(N,32,max_span=0)['status']=='UNKNOWN_SPAN_BUDGET'
    assert search(101*103,7,first=True)['factors']==[(101,103)]
    print('PASS',criterion,'square criteria;',projections,'exact projected/nonprojected wheel sets;',
          large,'high-scale membership tests;',blocks,'segmented masks;',factor_sets,'factor-set controls;',density,'prime density cases;',aligned,'aligned/unaligned optimized search controls; budget tests.')
if __name__=='__main__':run()
