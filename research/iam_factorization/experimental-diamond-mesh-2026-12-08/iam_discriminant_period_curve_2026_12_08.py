"""Exact independent checks of discriminant periodicity, lifted phase, and curve clipping."""
from random import Random
from math import gcd,isqrt,prod
from fractions import Fraction
rng=Random(819173)
def ceilq(a,b):return -((-a)//b)
def sqset(m):return {i*i%m for i in range(m)}
periods=(64,63,55,17,19)
checks=0;shift_checks=0;period_checks=0
for _ in range(700):
    s=rng.randrange(1,1<<256);ss=s*s
    D=rng.randrange(-(1<<512),1<<512);d=rng.randrange(-(1<<512),1<<512)
    m=rng.choice([*periods,8,27,5,1080,27*5*7,1001,3465])
    k=rng.randrange(-1000000,1000000)
    def value(k):return D+d*k+ss*k*(k-1)
    assert (value(k+m)-value(k))==m*(d+ss*(2*k+m-1))
    period_checks+=1
    sq=sqset(m)
    for a in range(k,k+64):
        assert (value(a)%m in sq)==(value(a+m)%m in sq);checks+=1
    if m%2 and gcd(s,m)==1:
        h=(d-ss)*pow(2*ss,-1,m)%m;e=(D*pow(ss,-1,m)-h*h)%m
        for a in range(k,k+64):
            assert value(a)*pow(ss,-1,m)%m==((a+h)**2+e)%m
            assert (value(a)%m in sq)==(((a+h)**2+e)%m in sq)
            shift_checks+=1
assert all(gcd(m,n)==1 for i,m in enumerate(periods) for n in periods[:i])
clock=(8,27,5);sq1080=sqset(1080);ssmall={m:sqset(m) for m in clock}
for v in range(1080):assert (v in sq1080)==all(v%m in ssmall[m] for m in clock)
print("PASS periods",period_checks,"row masks",checks,"completed-square phases",shift_checks,"1080 residue decomposition",1080,"product",prod(periods))
batch=0;unit_count=0
for _ in range(350):
    s=rng.randrange(2,4096);a=rng.randrange(1,s)
    vals=[i for i in range(a,min(s,a+97)) if gcd(i,s)==1]
    pref=[];p=1
    for v in vals:pref.append(p);p=p*v%s
    iv=pow(p,-1,s);got=[]
    for v,p in zip(reversed(vals),reversed(pref)):
        got.append(iv*p%s);iv=iv*v%s
    assert iv==1 and list(reversed(got))==[pow(v,-1,s) for v in vals]
    batch+=1;unit_count+=len(vals)
print("PASS batch unit inversion",batch,"inverses",unit_count)
def balanced(N):
    lo=isqrt(N//2)+(2*isqrt(N//2)**2<N);hi=isqrt(N)
    qlo=ceilq(N,hi);qhi=N//lo
    return lo,hi,qlo,qhi
def bounds(N,A,B,C,s):
    lo,hi,qlo,qhi=balanced(N);ss=s*s
    sl=isqrt(4*N)+(isqrt(4*N)**2<4*N)
    sh=lo+qhi;dl=qlo-hi;dh=qhi-lo
    ac=A+B;bc=B-A
    vmin=ac*(sl if ac>0 else sh)+bc*(dl if bc>0 else dh)+2*C
    vmax=ac*(sh if ac>0 else sl)+bc*(dh if bc>0 else dl)+2*C
    dmin,dmax=ceilq(vmin,2*ss),vmax//(2*ss)
    def value(p):return Fraction(A*p+C,ss)+Fraction(B*N,p*ss)
    ps=[lo,hi]
    if A*B>0 and 2*abs(B)>=abs(A) and abs(B)<=abs(A):
        x=isqrt(abs(B)*N//abs(A))
        ps.extend(p for p in (x,x+1) if lo<p<hi)
    vals=[value(p) for p in ps]
    mn,mx=min(vals),max(vals)
    low=ceilq(mn.numerator,mn.denominator);high=mx.numerator//mx.denominator
    return dmin,dmax,low,high,value
small=0;wide=0;points=0
for _ in range(1000):
    N=rng.randrange(100,1000000);s=rng.randrange(2,200)
    A=rng.randrange(-s,s+1);B=rng.randrange(-s,s+1);C=rng.randrange(-s*s,s*s+1)
    dl,dh,cl,ch,value=bounds(N,A,B,C,s)
    lo,hi,_,_=balanced(N);vals=[value(p) for p in range(lo,hi+1)]
    mn,mx=min(vals),max(vals)
    assert cl==ceilq(mn.numerator,mn.denominator) and ch==mx.numerator//mx.denominator
    # Diamond bounds constrain only integer p,q; exact curve bounds also
    # cover arbitrary rational q=N/p for integer p.
    for p in range(lo,hi+1):
        if N%p==0:
            k=value(p)
            if k.denominator==1:assert dl<=k<=dh
            points+=1
    small+=1
for bits in (64,128,256,512):
    for _ in range(180):
        p,q=sorted(rng.randrange(1<<(bits//2-1),1<<(bits//2))|1 for __ in range(2))
        N=p*q;s=rng.randrange(2,max(3,isqrt(q)))+isqrt(q)
        A=rng.randrange(-s,s+1);B=rng.randrange(-s,s+1)
        # Choose C so the actual factor's projected coordinate is integral.
        C=-(A*p+B*q)%(s*s)
        dl,dh,cl,ch,value=bounds(N,A,B,C,s)
        k=value(p);assert k.denominator==1 and dl<=k<=dh and cl<=k<=ch
        wide+=1
print("PASS exact curve minima/maxima",small,"integer curve hits",points,"wide memberships",wide)
