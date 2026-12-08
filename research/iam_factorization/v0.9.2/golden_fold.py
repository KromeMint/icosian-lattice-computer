"""Native ordered golden fold, exact golden-ring convolution."""
from math import gcd,isqrt
from time import perf_counter
from packed_backend import packed_product
from golden import fib_pair

ONE=(1,0);ZERO=(0,0)
def add(x,y,n):return ((x[0]+y[0])%n,(x[1]+y[1])%n)
def sub(x,y,n):return ((x[0]-y[0])%n,(x[1]-y[1])%n)
def neg(x,n):return (-x[0]%n,-x[1]%n)
def mul(x,y,n):
    a,b=x;c,d=y
    return ((a*c+b*d)%n,(a*d+b*c+b*d)%n)
def powg(x,k,n):
    if k<0:raise ValueError('explicit unit inverse required')
    r=ONE
    while k:
        if k&1:r=mul(r,x,n)
        x=mul(x,x,n);k>>=1
    return r
def content(x,n):return gcd(gcd(x[0],x[1]),n)
def fold_pair(p,q,n):
    v=(-1%n,1) # phi^-1
    return add(p,mul(v,q,n),n),add(mul(v,p,n),q,n)
def unfold_pair(u,w,n):
    phi=(0,1)
    return sub(mul(phi,u,n),w,n),sub(mul(phi,w,n),u,n)

def poly_iter(A,na,B,nb,n,backend,window=None,reverse_a=False,reverse_b=False,stream=False):
    """Packed ordered coefficient strings: never expand the transported child
    or the triangular evaluation sequence into a separate tuple array."""
    w=(2*n.bit_length()+(min(na,nb)-1).bit_length()+1+7)//8
    stride=3*w
    def pack(P,length,reverse):
        buff=bytearray(stride*length)
        count=0
        for i,(a,b) in enumerate(P):
            j=stride*(length-1-i if reverse else i)
            buff[j:j+w]=a.to_bytes(w,'little')
            buff[j+w:j+2*w]=b.to_bytes(w,'little')
            count+=1
        assert count==length
        return bytes(buff)
    size=na+nb-1
    C=packed_product(pack(A,na,reverse_a),pack(B,nb,reverse_b),stride*size,backend)
    lo,hi=(0,size) if window is None else window
    def decode():
        for j in range(stride*lo,stride*hi,stride):
            a=int.from_bytes(C[j:j+w],'little')
            b=int.from_bytes(C[j+w:j+2*w],'little')
            c=int.from_bytes(C[j+2*w:j+3*w],'little')
            yield ((a+c)%n,(b+c)%n)
    return decode() if stream else list(decode())

def poly(A,B,n,backend,window=None):
    return poly_iter(A,len(A),B,len(B),n,backend,window)

def ordered_product(s,g,n,backend):
    """P_s(X)=product_(j=0..s-1)(X-g^j), build one half only.
    Ordered child 2 is the exact dilation of child 1.
    """
    if s==0:return [ONE]
    if s==1:return [neg(ONE,n),ONE]
    t=s//2
    left=ordered_product(t,g,n,backend)
    lam=powg(g,t,n)
    def transported_child():
        scale=ONE
        for a in reversed(left):
            yield mul(a,scale,n)
            scale=mul(scale,lam,n)
    P=poly_iter(left,t+1,transported_child(),t+1,n,backend,reverse_b=True)
    if s%2:
        P=poly(P,[neg(mul(lam,lam,n),n),ONE],n,backend)
    assert len(P)==s+1 and P[-1]==ONE
    return P

def triangle_powers(lam,count,n):
    """lambda^[k(k-1)/2], exact additive exponent string."""
    p=ONE;jump=ONE
    for _ in range(count):
        yield p
        p=mul(p,jump,n)
        jump=mul(jump,lam,n)

def raw_geom_coefficients(P,lam,invlam,rows,n,backend):
    """Convolution coefficient is exact evaluation times a known unit."""
    s=len(P)-1
    A=(mul(a,p,n) for a,p in zip(P,triangle_powers(invlam,s+1,n)))
    B=triangle_powers(lam,s+rows+1,n)
    return poly_iter(A,s+1,B,s+rows+1,n,backend,
                     window=(s+1,s+rows+1),reverse_a=True,stream=True)

def geom_values(P,lam,invlam,rows,n,backend):
    """Restore the exact values using the known inverse triangular weights."""
    vals=raw_geom_coefficients(P,lam,invlam,rows,n,backend)
    weights=triangle_powers(invlam,rows+1,n);next(weights)
    return [mul(v,w,n) for v,w in zip(vals,weights)]

def first_nonunit(N,B,backend='python'):
    """Return first nonunit Fibonacci gap in exact prefix 1..B.
    This is a research kernel, not yet a full primality/family driver.
    """
    if N<2 or B<1:raise ValueError('bad input')
    if gcd(N,5)>1:
        return dict(status='BASE_5',N=N)
    start=perf_counter();s=isqrt(B-1)+1;rows=(B+s-1)//s
    # phi/psi=-phi^2; inverse=-phi^-2
    g=(-1%N,-1%N);ig=(-2%N,1)
    assert mul(g,ig,N)==ONE
    P=ordered_product(s,g,N,backend)
    buildtime=perf_counter()-start
    values=raw_geom_coefficients(P,powg(g,s,N),powg(ig,s,N),rows,N,backend)
    del P
    evaltime=perf_counter()-start-buildtime
    for i,val in enumerate(values,1):
        if content(val,N)==1:continue
        lo=(i-1)*s+1;hi=min(i*s,B)
        a,b=fib_pair(lo,N)
        for d in range(lo,hi+1):
            q=gcd(a,N)
            if q>1:
                return dict(status='FULL' if q==N else 'FACTOR',N=N,gcd=q,gap=d,
                            prefix=d-1,width=s,rows=rows,build_s=buildtime,
                            eval_s=evaltime,seconds=perf_counter()-start)
            a,b=b,(a+b)%N
    return dict(status='NO_COLLISION',N=N,prefix=B,width=s,rows=rows,
                build_s=buildtime,eval_s=evaltime,seconds=perf_counter()-start)
