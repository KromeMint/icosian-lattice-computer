"""Exact 3-lane rectangular fold over a rational norm-one spectral plane."""
from math import gcd
from plane_fold import Plane,ONE
from packed_backend import packed_product
class StreamPlane(Plane):
    def pow(self,x,k):
        if k<0:return self.pow(self.inverse(x),-k)
        r=ONE
        for b in bin(k)[2:]:
            r=self.mul(r,r)
            if b=='1':r=self.mul(r,x)
        return r

def tp(t,k,N):
    a,b=2%N,t%N
    for bit in bin(k)[2:]:
        y=(a*b-t)%N
        if bit=='1':a,b=y,(b*b-2)%N
        else:a,b=(a*a-2)%N,y
    return a
def trseq(t,first,count,N):
    a,b=tp(t,first,N),tp(t,first+1,N)
    for _ in range(count):
        yield a
        a,b=b,(t*b-a)%N

def spectral(t,N):
    a=t*pow(2,-1,N)%N
    R=StreamPlane(N,(1-a*a)%N)
    g=(a,1)
    assert R.norm(g)==1
    return R,g

def poly_mul(a,b,N):
    w=(2*N.bit_length()+min(len(a),len(b)).bit_length()+7)//8
    def pack(x):return bytearray().join(v.to_bytes(w,'little') for v in x)
    n=len(a)+len(b)-1
    z=packed_product(pack(a),pack(b),(n+1)*w,'gmp')
    return [int.from_bytes(z[i*w:(i+1)*w],'little')%N for i in range(n)]

def column_poly(t,first,count,N):
    P=[[1,(-v)%N,1] for v in trseq(t,first,count,N)]
    while len(P)>1:
        P=[poly_mul(P[i],P[i+1],N) if i+1<len(P) else P[i] for i in range(0,len(P),2)]
    return P[0]

def evaluate(R,g,P,first,count):
    d=len(P)-1;N=R.N
    w=(2*N.bit_length()+len(P).bit_length()+2+7)//8
    stride=3*w;ig=R.conj(g)
    A=bytearray(stride*(d+1));p=ONE;step=ONE
    for k,c in enumerate(P):
        a,b=R.scaled(p,c);j=(d-k)*stride
        A[j:j+w]=a.to_bytes(w,'little');A[j+w:j+2*w]=b.to_bytes(w,'little')
        p=R.mul(p,step);step=R.mul(step,ig)
    B=bytearray(stride*(d+count));p=R.pow(g,first*(first-1)//2);step=R.pow(g,first)
    for i in range(d+count):
        a,b=p;j=i*stride
        B[j:j+w]=a.to_bytes(w,'little');B[j+w:j+2*w]=b.to_bytes(w,'little')
        p=R.mul(p,step);step=R.mul(step,g)
    C=packed_product(A,B,stride*(2*d+count+1),'gmp')
    del A,B
    for i in range(count):
        j=(i+d)*stride
        a,b,c=(int.from_bytes(C[j+k*w:j+(k+1)*w],'little') for k in range(3))
        yield ((a-R.D*c)%N,b%N)

def subrect(R,g,ta,tb,P,ilo,ni,jlo,nj,stats):
    N=R.N
    for i,(t,v) in enumerate(zip(trseq(ta,ilo,ni,N),evaluate(R,g,P,ilo,ni)),ilo):
        stats['rows']+=1
        if gcd(R.norm(v),N)==1:continue
        stats['nonunit_rows']+=1
        for j,u in enumerate(trseq(tb,jlo,nj,N),jlo):
            stats['refinements']+=1;d=gcd(t-u,N)
            if 1<d<N:return i,j,d
            if d==N:stats['aliases']+=1
    return None
def stats():
    return dict(rows=0,nonunit_rows=0,refinements=0,aliases=0,complete_width=0,covered=0)
def grect(N,ta,tb,width,st,progress=None):
    R,g=spectral(ta,N);old=0;P=None
    while old<width:
        w=min(width,max(1,2*old))
        Q=column_poly(tb,old+1,w-old,N)
        if old:
            r=subrect(R,g,ta,tb,P,old+1,w-old,1,old,st)
            if r:return r
        r=subrect(R,g,ta,tb,Q,1,w,old+1,w-old,st)
        if r:return r
        P=Q if old==0 else poly_mul(P,Q,N)
        old=w;st['complete_width']=w;st['covered']=w*w
        if progress:progress(st)
    return None
