"""Independent exact audit of the same-chart dual-component lift and row strings."""
from random import Random
from math import gcd,isqrt

def dot(u,v):return sum(a*b for a,b in zip(u,v))
def det(u,v):return u[0]*v[1]-u[1]*v[0]
def reduced(s,beta):
    u,v=(1,beta),(0,s)
    while True:
        if dot(v,v)<dot(u,u):u,v=v,u
        k=(2*dot(u,v)+dot(u,u))//(2*dot(u,u))
        if not k:return u,v
        v=tuple(b-k*a for a,b in zip(u,v))
def lift(N,s,a):
    b=(N*pow(a,-1,s))%s
    c,r=divmod(N-a*b,s);assert not r
    alpha=c*pow(a,-1,s)%s;beta=-b*pow(a,-1,s)%s
    u,v=reduced(s,beta)
    assert abs(det(u,v))==s
    assert all((a*w[1]+b*w[0])%s==0 for w in (u,v))
    return b,alpha,beta,u,v
def chart_coords(x,y,alpha,u,v):
    d=det(u,v)
    k,j=divmod(det((x,y-alpha),v),d),divmod(det(u,(x,y-alpha)),d)
    assert not k[1] and not j[1]
    return k[0],j[0]
def coeff(N,s,a,b,alpha,u,v,k):
    P=a+s*k*u[0];Q=b+s*(alpha+k*u[1])
    A=v[0]*v[1];B,r=divmod(P*v[1]+Q*v[0],s);assert not r
    C,r=divmod(P*Q-N,s*s);assert not r
    return A,B,C,B*B-4*A*C
def roots(A,B,C):
    if not A:
        if not B:
            assert C!=0
            return []
        q,r=divmod(-C,B);return [] if r else [q]
    D=B*B-4*A*C
    if D<0:return []
    h=isqrt(D)
    if h*h!=D:return []
    return sorted({n//(2*A) for n in (-B+h,-B-h) if n%(2*A)==0})

rng=Random(771269)
total=0;chart_tests=0;curve_tests=0
for _ in range(350):
    s=rng.randrange(3,48);N=rng.randrange(s*s,3*s**4)
    if gcd(N,s)!=1:continue
    a=rng.choice([a for a in range(1,s) if gcd(a,s)==1])
    b,alpha,beta,u,v=lift(N,s,a)
    xl,xh=0,rng.randrange(1,s);yl,yh=0,rng.randrange(1,s)
    expected={(x,y) for x in range(xl,xh+1) for y in range(yl,yh+1)
              if ((a+s*x)*(b+s*y)-N)%(s*s)==0}
    d=det(u,v)
    def kr(x,y):return det((x,y-alpha),v)*(1 if d>0 else -1)
    def jr(x,y):return det(u,(x,y-alpha))*(1 if d>0 else -1)
    corners=[(x,y) for x in (xl,xh) for y in (yl,yh)]
    kb=[kr(x,y) for x,y in corners];jb=[jr(x,y) for x,y in corners]
    kl,kh=-(-min(kb)//s),max(kb)//s
    jl,jh=-(-min(jb)//s),max(jb)//s
    got=set();found=set()
    for k in range(kl,kh+1):
        A,B,C,D=coeff(N,s,a,b,alpha,u,v,k)
        for j in range(jl,jh+1):
            x=k*u[0]+j*v[0];y=alpha+k*u[1]+j*v[1]
            if xl<=x<=xh and yl<=y<=yh:
                assert (x,y) not in got;got.add((x,y))
                assert A*j*j+B*j+C==((a+s*x)*(b+s*y)-N)//(s*s)
        for j in roots(A,B,C):
            x=k*u[0]+j*v[0];y=alpha+k*u[1]+j*v[1]
            if xl<=x<=xh and yl<=y<=yh:found.add((x,y))
    assert expected==got
    assert found=={(x,y) for x,y in expected if (a+s*x)*(b+s*y)==N}
    total+=len(got);chart_tests+=1;curve_tests+=len(found)
wide=0;strings=0
for bits in (32,64,128,256,512):
    for _ in range(160):
        p,q=sorted(rng.randrange(1<<(bits//2-1),1<<(bits//2))|1 for i in range(2))
        N=p*q;s0,s=1,1
        while s*s<=q:s0,s=s,s+s0
        for i in range(rng.randrange(5)):s0,s=s,s+s0
        if gcd(N,s)!=1:continue
        a=p%s;b,alpha,beta,u,v=lift(N,s,a)
        assert b==q%s
        x=(p-a)//s;y=(q-b)//s
        k,j=chart_coords(x,y,alpha,u,v)
        A,B,C,D=coeff(N,s,a,b,alpha,u,v,k)
        assert A*j*j+B*j+C==0
        assert j in roots(A,B,C)
        old=coeff(N,s,a,b,alpha,u,v,k-5)
        nxt=coeff(N,s,a,b,alpha,u,v,k-4)
        aa,bb,cc,dd=old
        db=nxt[1]-bb;dc=nxt[2]-cc;dD=nxt[3]-dd
        ddc=2*u[0]*u[1];ddD=2*s*s
        for t in range(k-5,k+7):
            assert (aa,bb,cc,dd)==coeff(N,s,a,b,alpha,u,v,t)
            bb+=db;cc+=dc;dc+=ddc;dd+=dD;dD+=ddD;strings+=1
        wide+=1
print("PASS exact small charts",chart_tests,"lattice sites",total,"curve hits",curve_tests)
print("PASS true-factor membership up to 512 bits",wide,"addition-only coefficient steps",strings)
