from geometry import *
from plane_fold import *
from envelope import events_through,product
from random import Random
rng=Random(90206)
print('CATALOGUE',[(r['s'],r['D'],r['count'],r['h24_count'],finite_order(r['s'],r['D'])) for r in catalogue()])
print('ARMS',arms())
assert sum(r['h24_count']>0 for r in catalogue())==9 and len(catalogue())==13
ct=0
for s,D in arms():
    for N in (7,11,21,77,121,4181,5777,123456789123456789):
        if gcd(2*D*(s*s+D),N)>1:continue
        R=Plane(N,D)
        for m in (1,2,3,5,12,30,120):
            U=R.pow((s%N,1),m);S=seeds(R,U)
            for l in (1,3,7,19):
                expected=next(((j,gcd(R.pow(U,j)[1],N)) for j in range(1,l+1) if gcd(R.pow(U,j)[1],N)>1),None)
                try:P=list(reversed(list(coefficients(R,S,l))))
                except Collision as e:assert expected==(e.j,e.d)
                else:
                    assert expected is None
                    # Direct polynomial product in this exact plane.
                    A=[ONE];v=ONE
                    for _ in range(l):
                        C=[(0,0)]*(len(A)+1)
                        for i,x in enumerate(A):
                            C[i]=R.sub(C[i],R.mul(x,v));C[i+1]=R.add(C[i+1],x)
                        A=C;v=R.mul(v,S['g'])
                    assert A==P,(s,D,N,m,l,A,P)
                ct+=1
print('PASS',ct,'direct plane coefficient/early closure comparisons')
ct=0
for _ in range(2600):
    s,D=rng.choice(arms());N=rng.randrange(3,100000)
    if gcd(2*D*(s*s+D),N)>1:continue
    R=Plane(N,D);U=R.pow((s%N,1),rng.randrange(1,100));B=rng.randrange(1,300)
    expected=next(((j,gcd(R.pow(U,j)[1],N)) for j in range(1,B+1) if gcd(R.pow(U,j)[1],N)>1),None)
    r=first_nonunit(R,U,B,rng.randrange(1,20),'gmp',tile_rows=rng.randrange(1,10))
    assert expected==((r['gap'],r['gcd']) if 'gap' in r else None),(s,D,N,B,r,expected)
    ct+=1
print('PASS',ct,'exact lifted plane folded-prefix tests')
