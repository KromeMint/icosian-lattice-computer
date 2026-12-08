"""Independent integer-only checks for reflection, metric basis and row identity.
No solver calls or known-phase input to the search; fixtures are for verification.
"""
from math import gcd,isqrt
from random import Random
from itertools import product
from fractions import Fraction
def ceildiv(a,b): return -((-a)//b)
def det(u,v): return u[0]*v[1]-u[1]*v[0]
def dot(u,v,w): return (u[0]-u[1])*(v[0]-v[1])+w*w*(u[0]+u[1])*(v[0]+v[1])
def basis(s,beta,w):
    u,v=(1,beta),(0,s)
    while True:
        if dot(v,v,w)<dot(u,u,w):u,v=v,u
        n,d=dot(u,u,w),dot(u,v,w)
        k=(2*d+n)//(2*n)
        if not k:
            assert abs(det(u,v))==s and 2*abs(d)<=n
            return u,v
        v=tuple(b-k*a for a,b in zip(u,v))
def chart(N,s,a,w):
    iv=pow(a,-1,s); b=N*iv%s
    assert b*pow(b,-1,s)%s==1 and N*pow(b,-1,s)%s==a
    alpha=((N-a*b)//s*iv)%s;beta=-b*iv%s
    u,v=basis(s,beta,w)
    assert all((a*y+b*x)%s==0 for x,y in (u,v))
    assert (a*(b+s*alpha)-N)%(s*s)==0
    lo=isqrt(N//2);lo+=2*lo*lo<N
    hi=isqrt(N);qhi=N//lo;Slo=isqrt(4*N);Slo+=Slo*Slo<4*N
    Shi=lo+qhi;T=qhi-lo
    def bounds(u,v):
        sign=det(u,v)//s;A,B=sign*v[1],-sign*v[0]
        C=-A*a-B*(b+s*alpha);ac,bc=A+B,B-A
        floor=ceildiv(ac*(Slo if ac>=0 else Shi)-abs(bc)*T+2*C,2*s*s)
        ceil=(ac*(Shi if ac>=0 else Slo)+abs(bc)*T+2*C)//(2*s*s)
        return floor,ceil
    def poly(u,v,k):
        P=a+s*k*u[0];Q=b+s*(alpha+k*u[1])
        B=P*v[1]+Q*v[0];C=P*Q-N
        assert B%s==0 and C%(s*s)==0
        A=v[0]*v[1];B//=s;C//=s*s
        D=B*B-4*A*C
        assert D*s*s==(P*v[1]-Q*v[0])**2+4*N*A
        return A,B,C,D
    for uu,vv in ((u,v),(v,u)):
        low,high=bounds(uu,vv)
        for k in (low,high,0):
            ds=[poly(uu,vv,k+j)[3] for j in range(3)]
            assert ds[2]-2*ds[1]+ds[0]==2*s*s
    return b,alpha,u,v,bounds,poly

rng=Random(291048)
# Exhaust all positive balanced factor points of every small fixture, and all unit residue charts.
coverage=checks=0
for _ in range(150):
    p=rng.randrange(180,1800);q=rng.randrange(p,2*p+1);N=p*q
    lo=isqrt(N//2);lo+=2*lo*lo<N
    s,t=1,1
    while s*s<=N//lo:s,t=t,s+t
    if gcd(N,s)!=1 or s>=lo:continue
    points=[(d,N//d) for d in range(lo,isqrt(N)+1) if N%d==0]
    before=coverage
    for a in range(1,s):
        if gcd(a,s)!=1:continue
        b,alpha,u,v,bounds,poly=chart(N,s,a,4);checks+=1
        if a>b:continue
        for p,q in points:
            if (p%s,q%s)!=(a,b):
                p,q=q,p
                if (p%s,q%s)!=(a,b):continue
            for uu,vv in ((u,v),(v,u)):
                x,y=(p-a)//s,(q-b)//s-alpha
                k,j=Fraction(det((x,y),vv),det(uu,vv)),Fraction(det(uu,(x,y)),det(uu,vv))
                assert k.denominator==j.denominator==1
                k,j=int(k),int(j)
                kl,kh=bounds(uu,vv);assert kl<=k<=kh
                A,B,C,D=poly(uu,vv,k)
                assert A*j*j+B*j+C==0 and D==(2*A*j+B)**2
                coverage+=1
    assert points and coverage-before==2*len(points)
# Wide all-integer checks on randomly selected charts; independent of the factor phase.
wide=[
(3929886986383242637709970777980443,433494437,57052973530986151,68881370122608493),
(18107154149719406096567123439742703,701408733,127668616565448377,141829328435128039),
(53032209832123203493305559474985449,701408733,185390459528222407,286056844387129807),
(206357761147781934933546342858596473,1134903170,436117736067364667,473169844016403419),
(745720648170619433416686515192519801,1134903170,669348009120534101,1114100046626615701)]
for N,s,p,q in wide:
    assert p*q==N and 0<p<q<2*p
    for _ in range(1000):
        a=rng.randrange(1,s)
        if gcd(a,s)>1:continue
        chart(N,s,a,4);checks+=1
print(f"PASS {checks} unit charts; {coverage} exact reflected factor/axis checks")
