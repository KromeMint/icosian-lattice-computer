"""Exact folded projective closure over K=Z/N[phi], L=K[beta]/(beta²+D).
Each L element is four modular integers (a0,a1,b0,b1). 9 lane packing.
Absolute norm detects either split embedding (or the inert golden field)."""
from math import gcd,isqrt
from time import perf_counter
from packed_backend import packed_product
KONE=(1,0);KZERO=(0,0);ONE=(1,0,0,0)
class Ring:
    def __init__(self,N,D):self.N=N;self.D=self.kred(D)
    def kred(self,x):return x[0]%self.N,x[1]%self.N
    def ka(self,x,y):return ((x[0]+y[0])%self.N,(x[1]+y[1])%self.N)
    def ks(self,x,y):return ((x[0]-y[0])%self.N,(x[1]-y[1])%self.N)
    def km(self,x,y):
        a,b=x;c,d=y;N=self.N
        return ((a*c+b*d)%N,(a*d+b*c+b*d)%N)
    def knorm(self,x):
        a,b=x;return (a*a+a*b-b*b)%self.N
    def kinv(self,x):
        a,b=x;N=self.N;d=pow(self.knorm(x),-1,N)
        return ((a+b)*d%N,-b*d%N)
    def kgcd(self,x):return gcd(self.knorm(x),self.N)
    def mul(self,x,y):
        a,b=x[:2],x[2:];c,d=y[:2],y[2:]
        ac=self.km(a,c);bd=self.km(b,d)
        return self.ks(ac,self.km(self.D,bd))+self.ks(self.ks(self.km(self.ka(a,b),self.ka(c,d)),ac),bd)
    def scaled(self,x,c):return self.km(x[:2],c)+self.km(x[2:],c)
    def conj(self,x):return x[:2]+self.ks(KZERO,x[2:])
    def norm(self,x):return self.ka(self.km(x[:2],x[:2]),self.km(self.D,self.km(x[2:],x[2:])))
    def inverse(self,x):return self.scaled(self.conj(x),self.kinv(self.norm(x)))
    def gcd(self,x):return self.kgcd(self.norm(x))
    def power(self,x,k):
        r=ONE
        for bit in bin(k)[2:]:
            r=self.mul(r,r)
            if bit=='1':r=self.mul(r,x)
        return r
class Collision(Exception):
    def __init__(self,j,d):self.j,self.d=j,d
def seed(R,U):
    Q=R.norm(U);V=R.conj(U);iv=R.inverse(V);g=R.mul(U,iv);ig=R.conj(g)
    assert R.mul(g,ig)==ONE
    return dict(U=U,Q=Q,iq=R.kinv(Q),T=R.ka(U[:2],U[:2]),g=g,ig=ig,iv=iv)
def coefficients(R,S,s,block=4096):
    Q,iq,T,U=S['Q'],S['iq'],S['T'],S['U']
    step=R.scaled(R.power(S['iv'],s-1),(R.N-1,0));phase=ONE;c=KONE;qp=KONE
    f,g=U[2:],R.km(T,U[2:]);h,k=R.power(U,s)[2:],R.power(U,s+1)[2:]
    yield ONE
    for start in range(1,s+1,block):
        D=[];A=[];P=[KONE]
        for j in range(start,min(s+1,start+block)):
            d=R.kgcd(f)
            if d>1:raise Collision(j,d)
            D.append(f);A.append(h);P.append(R.km(P[-1],f))
            f,g=g,R.ks(R.km(T,g),R.km(Q,f));h,k=R.km(R.ks(R.km(T,h),k),iq),h
        inv=R.kinv(P[-1])
        for i in range(len(D)-1,-1,-1):
            old=D[i];D[i]=R.km(inv,P[i]);inv=R.km(inv,old)
        for d,a in zip(D,A):
            c=R.km(R.km(R.km(c,a),d),qp);qp=R.km(qp,Q);phase=R.mul(phase,step)
            yield R.scaled(phase,c)
def pack(P,count,w):
    stride=9*w;b=bytearray(stride*count);i=0
    for row in P:
        j=i*stride
        for x,lane in zip(row,(0,1,3,4)):
            t=j+lane*w;b[t:t+w]=x.to_bytes(w,'little')
        i+=1
    assert i==count;return b
def decode(R,C,j,w):
    # lanes indexed 3*beta_degree+phi_degree, no inter-lane carries.
    v=[int.from_bytes(C[j+i*w:j+(i+1)*w],'little') for i in range(9)]
    def red(k):return ((v[k]+v[k+2])%R.N,(v[k+1]+v[k+2])%R.N)
    return R.ks(red(0),R.km(R.D,red(6)))+red(3)
def packed_A(R,S,s,w,ilam,lam):
    p=R.power(ilam,s*(s-1)//2);jump=R.power(lam,s-1)
    def seq():
        nonlocal p,jump
        for a in coefficients(R,S,s):
            yield R.mul(a,p);p=R.mul(p,jump);jump=R.mul(jump,ilam)
    return pack(seq(),s+1,w)
def window(R,s,w,A,lam,first,count,backend):
    p=R.power(lam,first*(first-1)//2);jump=R.power(lam,first)
    def seq():
        nonlocal p,jump
        for _ in range(s+count):
            yield p;p=R.mul(p,jump);jump=R.mul(jump,lam)
    B=pack(seq(),s+count,w);stride=9*w
    C=packed_product(A,B,stride*(2*s+count),backend);del B
    for i in range(count):yield decode(R,C,(s+i)*stride,w)
def first_nonunit(R,U,B,width,backend='gmp',prefix=1,tile_rows=None):
    start=perf_counter();S=seed(R,U)
    if B==prefix:return dict(status='NO_COLLISION',prefix=B,seconds=0,tiles=0)
    s=min(isqrt(B-prefix-1)+1,width);rows=(B+s-1)//s;tile=min(rows,tile_rows or s)
    w=(2*R.N.bit_length()+s.bit_length()+3+7)//8
    lam=R.power(S['g'],s);ilam=R.power(S['ig'],s);tiles=0
    def result(status,pre,**kw):return dict(status=status,prefix=pre,width=s,rows=rows,tiles=tiles,seconds=perf_counter()-start,**kw)
    try:A=packed_A(R,S,s,w,ilam,lam)
    except Collision as e:
        assert e.j>prefix
        return result('FULL' if e.d==R.N else 'FACTOR',e.j-1,gap=e.j,gcd=e.d)
    for first in range(prefix//s+1,rows+1,tile):
        tiles+=1
        for i,val in enumerate(window(R,s,w,A,lam,first,min(tile,rows-first+1),backend),first):
            if R.gcd(val)==1:continue
            lo=max(prefix+1,(i-1)*s+1);hi=min(i*s,B)
            a=R.power(U,lo)[2:];b=R.power(U,lo+1)[2:]
            for j in range(lo,hi+1):
                d=R.kgcd(a)
                if d>1:return result('FULL' if d==R.N else 'FACTOR',j-1,gap=j,gcd=d)
                a,b=b,R.ks(R.km(S['T'],b),R.km(S['Q'],a))
    return result('NO_COLLISION',B)
