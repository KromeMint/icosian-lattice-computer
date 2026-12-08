"""Quadratic plane closure and exact lifted ordered coefficient scan."""
from math import gcd,isqrt
from time import perf_counter
from packed_backend import packed_product

ONE=(1,0)
class Plane:
    def __init__(self,N,D):self.N=N;self.D=D
    def mul(self,x,y):
        a,b=x;c,d=y;N=self.N;D=self.D
        return ((a*c-D*b*d)%N,(a*d+b*c)%N)
    def pow(self,x,k):
        r=ONE
        while k:
            if k&1:r=self.mul(r,x)
            x=self.mul(x,x);k>>=1
        return r
    def conj(self,x):return x[0],-x[1]%self.N
    def norm(self,x):return (x[0]*x[0]+self.D*x[1]*x[1])%self.N
    def inverse(self,x):
        v=pow(self.norm(x),-1,self.N);a,b=self.conj(x)
        return a*v%self.N,b*v%self.N
    def add(self,x,y):return ((x[0]+y[0])%self.N,(x[1]+y[1])%self.N)
    def sub(self,x,y):return ((x[0]-y[0])%self.N,(x[1]-y[1])%self.N)
    def content(self,x):return gcd(gcd(x[0],x[1]),self.N)
    def scaled(self,x,c):return (x[0]*c%self.N,x[1]*c%self.N)

class Collision(Exception):
    def __init__(self,j,d):self.j=j;self.d=d

def seeds(R,U):
    Q=R.norm(U);iq=pow(Q,-1,R.N);v=R.conj(U);iv=R.inverse(v);g=R.mul(U,iv)
    ig=R.conj(g);assert R.mul(g,ig)==ONE
    return dict(U=U,Q=Q,iq=iq,trace=2*U[0]%R.N,g=g,ig=ig,iv=iv)

def coefficients(R,S,s,block=8192):
    # desc a_(s-j), step=-v^(-(s-1)); ratio Q^(j-1) H_(s-j+1)/H_j
    N=R.N;Q=S['Q'];iq=S['iq'];T=S['trace'];U=S['U']
    step=R.scaled(R.pow(S['iv'],s-1),N-1)
    phase=ONE;c=1;qp=1
    f,g=U[1],T*U[1]%N
    h=R.pow(U,s)[1];k=R.pow(U,s+1)[1]
    yield ONE
    for start in range(1,s+1,block):
        D=[];A=[];P=[1]
        for j in range(start,min(s+1,start+block)):
            d=gcd(f,N)
            if d>1:raise Collision(j,d)
            D.append(f);A.append(h);P.append(P[-1]*f%N)
            f,g=g,(T*g-Q*f)%N;h,k=((T*h-k)*iq)%N,h
        inv=pow(P[-1],-1,N)
        for i in range(len(D)-1,-1,-1):
            old=D[i];D[i]=inv*P[i]%N;inv=inv*old%N
        for d,a in zip(D,A):
            c=c*a*d%N*qp%N;qp=qp*Q%N
            phase=R.mul(phase,step)
            yield R.scaled(phase,c)

def pack(P,count,w):
    stride=3*w;b=bytearray(stride*count);i=0
    for a,c in P:
        j=i*stride;b[j:j+w]=a.to_bytes(w,'little');b[j+w:j+2*w]=c.to_bytes(w,'little');i+=1
    assert i==count;return b
def packed_A(R,S,s,w,ilam,lam):
    p=R.pow(ilam,s*(s-1)//2);jump=R.pow(lam,s-1)
    def seq():
        nonlocal p,jump
        for a in coefficients(R,S,s):
            yield R.mul(a,p);p=R.mul(p,jump);jump=R.mul(jump,ilam)
    return pack(seq(),s+1,w)

def window(R,s,w,A,lam,first,count,backend):
    p=R.pow(lam,first*(first-1)//2);jump=R.pow(lam,first)
    def seq():
        nonlocal p,jump
        for _ in range(s+count):
            yield p;p=R.mul(p,jump);jump=R.mul(jump,lam)
    B=pack(seq(),s+count,w);stride=3*w
    C=packed_product(A,B,stride*(2*s+count),backend);del B
    for i in range(count):
        j=(s+i)*stride
        a=int.from_bytes(C[j:j+w],'little');b=int.from_bytes(C[j+w:j+2*w],'little');c=int.from_bytes(C[j+2*w:j+3*w],'little')
        yield ((a-R.D*c)%R.N,b%R.N)

def first_nonunit(R,U,B,width,backend='gmp',tile_rows=None,prefix=0):
    N=R.N;start=perf_counter();S=seeds(R,U)
    assert prefix<=B and gcd(2*R.D,N)==1
    if B==prefix:return dict(status='NO_COLLISION',prefix=B,seconds=0,tiles=0)
    s=min(isqrt(B-prefix-1)+1,width);rows=(B+s-1)//s;tile=min(rows,tile_rows or s)
    w=(2*N.bit_length()+(s).bit_length()+1+7)//8
    lam=R.pow(S['g'],s);ilam=R.pow(S['ig'],s);tiles=0
    def result(status,pre,**kw):return dict(status=status,prefix=pre,width=s,rows=rows,tiles=tiles,seconds=perf_counter()-start,**kw)
    try:A=packed_A(R,S,s,w,ilam,lam)
    except Collision as e:
        assert e.j>prefix
        return result('FULL' if e.d==N else 'FACTOR',e.j-1,gap=e.j,gcd=e.d)
    Q=S['Q'];T=S['trace']
    for first in range(prefix//s+1,rows+1,tile):
        tiles+=1
        for i,val in enumerate(window(R,s,w,A,lam,first,min(tile,rows-first+1),backend),first):
            if R.content(val)==1:continue
            lo=max(prefix+1,(i-1)*s+1);hi=min(i*s,B)
            a=R.pow(U,lo)[1];b=R.pow(U,lo+1)[1]
            for j in range(lo,hi+1):
                d=gcd(a,N)
                if d>1:return result('FULL' if d==N else 'FACTOR',j-1,gap=j,gcd=d)
                a,b=b,(T*b-Q*a)%N
    return result('NO_COLLISION',B)
