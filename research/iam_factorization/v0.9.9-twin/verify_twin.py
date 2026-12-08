import random,math
from twin_fold import *
from twin_geometry import catalogue
rng=random.Random(987654)
rows,_,_=catalogue();ct=0
# Algebra and recurrence vs direct full quaternion powers, golden norm.
from carrier import mul,add,sub
def qmul(x,y,N):
    a,b,c,d=x;w,z,t,h=y
    def m(x,y):return mul(x,y)
    A=sub(sub(sub(m(a,w),m(b,z)),m(c,t)),m(d,h))
    B=add(add(sub(m(a,z),m(d,t)),m(b,w)),m(c,h))
    C=add(sub(add(m(a,t),m(c,w)),m(b,h)),m(d,z))
    D=add(add(sub(m(a,h),m(c,z)),m(b,t)),m(d,w))
    return tuple(tuple(x%N for x in q) for q in (A,B,C,D))
def qpow(x,k,N):
    r=((1,0),(0,0),(0,0),(0,0))
    while k:
        if k&1:r=qmul(r,x,N)
        x=qmul(x,x,N);k>>=1
    return r
for _ in range(800):
    row=rng.choice(rows);N=rng.randrange(3,100000)|1;R=Ring(N,row['D'])
    U=R.kred(row['s'])+(1,0)
    k=rng.randrange(1,200);a=R.power(U,k);Q=qpow(row['q'],k,N)
    assert Q[0]==a[:2] and Q[1:]==tuple(R.km(v,a[2:]) for v in row['q'][1:])
    ct+=1
print('PASS',ct,'full-quaternion / four-coordinate power comparisons')
ct=0
for _ in range(1800):
    row=rng.choice(rows);N=rng.randrange(3,100000)|1;R=Ring(N,row['D'])
    a=R.kred(row['s'])+(1,0)
    if math.gcd(2*R.knorm(R.D)*R.knorm(R.norm(a)),N)>1:continue
    U=R.power(a,rng.randrange(1,70));B=rng.randrange(2,200);prefix=0
    want=next(((j,d) for j in range(1,B+1) if (d:=R.kgcd(R.power(U,j)[2:]))>1),None)
    r=first_nonunit(R,U,B,rng.randrange(1,25),'gmp',prefix,tile_rows=rng.randrange(1,12))
    assert want==((r['gap'],r['gcd']) if 'gap'in r else None),(row,N,B,r,want)
    ct+=1
print('PASS',ct,'exact folded norm-closure comparisons')
