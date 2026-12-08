from window_fold import *
from golden_fold import ordered_product,geom_values
from random import Random
rng=Random(192837)
nc=nw=0
for N in (7,13,77,121,4181,5777,1000000007,123456789123456789):
    for s in range(1,61):
        expected=None
        for j in range(1,s+1):
            d=gcd(fib_pair(j,N)[0],N)
            if d>1:expected=(j,d);break
        try:P=list(reversed(list(coefficients(N,s))))
        except Collision as e:assert expected==(e.gap,e.d)
        else:
            assert expected is None
            assert P==ordered_product(s,(-1%N,-1%N),N,'python'),(N,s,P)
            lam=powg((-1%N,-1%N),s,N);il=powg((-2%N,1),s,N)
            vals=geom_values(P,lam,il,29,N,'python')
            w=slot_width(N,s,9);A=packed_A(N,s,w,il)
            for start,count in ((1,1),(2,9),(13,7),(25,5)):
                for backend in ('python','gmp'):
                    got=list(window(N,s,w,A,lam,start,count,backend))
                    for i,raw in enumerate(got,start):
                        assert mul(raw,powg(il,i*(i-1)//2,N),N)==vals[i-1]
                        nw+=1
        nc+=1
print('PASS',nc,'coefficient or early collision cases;',nw,'exact window value comparisons',flush=True)
for _ in range(3500):
    N=rng.randrange(2,100000)
    if gcd(N,5)>1:continue
    B=rng.randrange(1,300)
    width=rng.randrange(1,20)
    t=rng.randrange(1,15)
    expected=None;a,b=0,1
    for j in range(1,B+1):
        a,b=b,(a+b)%N;d=gcd(a,N)
        if d>1:expected=(j,d);break
    r=first_nonunit(N,B,'gmp',width,t)
    assert expected==((r['gap'],r['gcd']) if 'gap' in r else None),(N,B,width,t,expected,r)
    assert r['prefix']==(expected[0]-1 if expected else B)
print('PASS randomized bounded window coverage and exact first collision',flush=True)
