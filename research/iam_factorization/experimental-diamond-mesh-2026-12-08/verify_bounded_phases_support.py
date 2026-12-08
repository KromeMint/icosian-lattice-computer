"""Integer-only verification of unrestricted modular compatibility, support
enclosures and quotient-first discriminant. No factor-phase data is used
in chart selection. Arbitrary Python integers are the independent reference."""
from math import gcd,isqrt
from random import Random
R=Random(873016)
SCALE=1<<24
def ceil(a,b):return -((-a)//b)
def det(u,v):return u[0]*v[1]-u[1]*v[0]
def basis(s,beta,w):
    def dot(u,v):return (u[0]-u[1])*(v[0]-v[1])+w*w*(u[0]+u[1])*(v[0]+v[1])
    u,v=(1,beta),(0,s)
    while True:
        if dot(v,v)<dot(u,u):u,v=v,u
        n,d=dot(u,u),dot(u,v);k=(2*d+n)//(2*n)
        if not k:return u,v
        v=tuple(vx-k*ux for ux,vx in zip(u,v))
def clip_support(N,T,a,b,steps=16):
    best=None;knots=[]
    for i in range(steps+1):
        t=T*i//steps
        si=isqrt(4*N+t*t);si+=si*si<4*N+t*t
        knots.append((t*SCALE//si,4*N//si))
    knots.sort()
    # Evaluate all supports independently of the binary search implementation.
    for r,I in knots:
        low=a*I-ceil(max(0,b*SCALE-a*r)*T,SCALE)
        best=low if best is None else max(best,low)
    return best,knots
# Any modulus, including those sharing primes with s.
nmod=0
for _ in range(2000):
    s=R.randrange(2,500);N=R.randrange(100,100000);m=R.randrange(2,1500)
    if gcd(N,s)>1:continue
    a=R.randrange(1,s)
    if gcd(a,s)>1:continue
    b=N*pow(a,-1,s)%s
    M=s*s*m;P=a
    while gcd(P,M)>1:P+=s
    Q=N*pow(P,-1,M)%M
    assert P%s==a and Q%s==b and (P*Q-N)%M==0
    al=(N-a*b)//s*pow(a,-1,s)%s;be=-b*pow(a,-1,s)%s
    x,y=(P-a)//s,(Q-b)//s
    u,v=basis(s,be,4);dv=det(u,v)
    assert (y-al-be*x)%s==0 and abs(dv)==s
    kn,jn=det((x,y-al),v),det(u,(x,y-al))
    assert kn%dv==jn%dv==0;k,j=kn//dv,jn//dv
    P0=a+s*k*u[0];Q0=b+s*(al+k*u[1])
    A=v[0]*v[1];B=(P0*v[1]+Q0*v[0])//s;C=(P0*Q0-N)//(s*s)
    assert (A*j*j+B*j+C)%m==0
    assert (B*B-4*A*C-(2*A*j+B)**2)%m==0;nmod+=1
# Independently square-test every rational lower support and the combined
# bound at random continuous-curve coordinate t (no sqrt approximation).
points=0
for _ in range(2000):
    N=R.randrange(100,1<<125);lo=isqrt(N//2);lo+=2*lo*lo<N;T=N//lo-lo
    a,b=R.randrange(1,6000000001),R.randrange(0,6000000001)
    L,knots=clip_support(N,T,a,b)
    for t in [0,T]+[R.randrange(T+1) for _ in range(8)]:
        rad=4*N+t*t
        for r,I in knots:
            w=I*SCALE+r*t
            assert w*w<=SCALE*SCALE*rad
        w=L+b*t
        assert w<=0 or w*w<=a*a*rad;points+=1
# Cover the new width at arbitrary unit phases and both axis orientations.
charts=rows=guarded=0
for N,s in [(745720648170619433416686515192519801,1134903170),
            (4998848482033158452397388281939731989,1836311903),
            (12546422081794445518005409622158652477,2971215073)]:
    lo=isqrt(N//2);lo+=2*lo*lo<N;hi=N//lo;ss=s*s
    assert hi<ss and N<1<<125
    for _ in range(3000):
        a=R.randrange(1,s)
        if gcd(a,s)>1:continue
        iv=pow(a,-1,s);b=N*iv%s
        al=(N-a*b)//s*iv%s;be=-b*iv%s
        u,v=basis(s,be,4);charts+=1
        if any(abs(c)>s for c in (*u,*v)):u,v=basis(s,be,1)
        for u,v in ((u,v),(v,u)):
            if abs(v[0])+abs(v[1])>s//2:guarded+=1;continue
            sg=det(u,v)//s;aa,bb=sg*v[1],-sg*v[0]
            xl,xh=ceil(lo-a,s),(hi-a)//s
            yl,yh=ceil(lo-b,s),(hi-b)//s
            mn=min(aa*xl,aa*xh)+min(bb*(yl-al),bb*(yh-al))
            mx=max(aa*xl,aa*xh)+max(bb*(yl-al),bb*(yh-al))
            k0,k1=ceil(mn,s),mx//s
            if k0>k1:continue
            # Compare quotient-first formula against independent exact expansion.
            ds=[]
            for k in [k0,k1]:
                P=a+s*k*u[0];Q=b+s*(al+k*u[1]);J=P*v[1]-Q*v[0]
                h,r=divmod(J,s);nq,nr=divmod(N,ss);A=v[0]*v[1]
                tail=2*h*r*s+r*r+4*nr*A
                assert tail%ss==0 and abs(tail)<1<<127
                D=h*h+4*nq*A+tail//ss
                B=(P*v[1]+Q*v[0])//s;C=(P*Q-N)//ss
                assert D==B*B-4*A*C
                dd=2*sg*J+ss
                ds.append((D,dd))
                assert abs(J)<=s*s*(abs(v[0])+abs(v[1]))
                rows+=1
            t=k1-k0
            assert ds[0][0]+t*ds[0][1]+ss*t*(t-1)==ds[1][0]
            assert all(abs(z)<1<<127 for z in (t*ds[0][1],ss*t*(t-1),ds[0][0]+t*ds[0][1]))
assert 2927069280025699399*4286342713994213723==12546422081794445518005409622158652477
print(f"PASS {nmod} modular constructions; {points} support points; {charts} wide unit charts; {rows} quotient-first row endpoints; {guarded} long axes bypassed")
