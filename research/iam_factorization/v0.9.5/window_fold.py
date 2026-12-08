"""Ordered coefficient recurrence and bounded-memory triangular windows."""
from math import gcd,isqrt
from time import perf_counter
from golden import fib_pair
from golden_fold import ONE,mul,powg,content,neg
from packed_backend import packed_product

def coefficients(N,s,block=8192,m=1,seeds=None):
    """Descending coefficients of P_s; raises Collision at the FIRST bad F_j.
    Only inverses of gcd-verified rational Fibonacci residues are used.
    """
    assert seeds is not None
    step=powg(seeds["psi_inv"],s-1,N)
    z=ONE;c=1;parity=m%2
    yield ONE
    fm=seeds["fm"];trace=seeds["trace"];theta=seeds["theta"]
    f,g=fm,trace*fm%N
    h=powg(seeds["phi"],s,N)[1];k=powg(seeds["phi"],s+1,N)[1]
    for start in range(1,s+1,block):
        end=min(s+1,start+block)
        D=[];A=[];prefix=[1]
        for j in range(start,end):
            d=gcd(f,N)
            if d>1:raise Collision(j,d)
            D.append(f);A.append(h)
            prefix.append(prefix[-1]*f%N)
            f,g=g,(trace*g-theta*f)%N
            h,k=(theta*(trace*h-k))%N,h
        inv=pow(prefix[-1],-1,N)
        for i in range(len(D)-1,-1,-1):
            old=D[i];D[i]=inv*prefix[i]%N;inv=inv*old%N
        for j,(d,a) in enumerate(zip(D,A),start):
            c=c*a*d%N
            z=mul(z,step,N)
            signed=(-c)%N if (j+parity*j*(j-1)//2)%2 else c
            yield (signed*z[0]%N,signed*z[1]%N)

class Collision(Exception):
    def __init__(self,gap,d):
        self.gap=gap;self.d=d

def slot_width(N,s,t):
    return (2*N.bit_length()+(min(s+1,s+t)-1).bit_length()+1+7)//8

def pack(P,count,w):
    stride=3*w
    b=bytearray(stride*count)
    i=0
    for a,c in P:
        j=i*stride
        b[j:j+w]=a.to_bytes(w,'little')
        b[j+w:j+2*w]=c.to_bytes(w,'little')
        i+=1
    assert i==count
    return b

def packed_A(N,s,w,invlam,m=1,seeds=None):
    # a_(s-j) lambda^-t_(s-j), descending powers in ascending packed order.
    t=s*(s-1)//2
    p=powg(invlam,t,N)
    # move k -> k-1: lambda^(k-1)
    lam=powg(seeds["g"],s,N)
    jump=powg(lam,s-1,N)
    def seq():
        nonlocal p,jump
        for a in coefficients(N,s,m=m,seeds=seeds):
            yield mul(a,p,N)
            p=mul(p,jump,N);jump=mul(jump,invlam,N)
    return pack(seq(),s+1,w)

def window(N,s,w,A,lam,first,count,backend):
    # B starts at m=first, so C_(s+i) is now C'_(s+i-first).
    phase=powg(lam,first*(first-1)//2,N)
    jump=powg(lam,first,N)
    def seq():
        nonlocal phase,jump
        for _ in range(s+count):
            yield phase
            phase=mul(phase,jump,N);jump=mul(jump,lam,N)
    B=pack(seq(),s+count,w)
    stride=3*w
    C=packed_product(A,B,stride*(2*s+count),backend)
    del B
    for i in range(count):
        j=(s+i)*stride
        a=int.from_bytes(C[j:j+w],'little')
        b=int.from_bytes(C[j+w:j+2*w],'little')
        c=int.from_bytes(C[j+2*w:j+3*w],'little')
        yield ((a+c)%N,(b+c)%N)

def first_nonunit(N,B,backend='python',max_width=None,tile_rows=None,m=1,seeds=None,prefix=0):
    if N<2 or B<1 or m<1 or not 0<=prefix<=B or gcd(N,5)>1:raise ValueError('bad input')
    start=perf_counter()
    assert seeds is not None
    s=min(isqrt(max(1,B-prefix)-1)+1,max_width or B)
    rows=(B+s-1)//s
    tile=min(rows,tile_rows or s)
    w=slot_width(N,s,tile)
    lam=powg(seeds["g"],s,N);invlam=powg(seeds["ig"],s,N)
    assert mul(lam,invlam,N)==ONE
    def result(status,prefix,tiles,build,**kw):
        return dict(status=status,N=N,prefix=prefix,width=s,rows=rows,tile_rows=tile,
                    tiles=tiles,build_s=build,eval_s=perf_counter()-start-build,
                    seconds=perf_counter()-start,**kw)
    if prefix==B:return result("NO_COLLISION",B,0,0)
    try:
        A=packed_A(N,s,w,invlam,m=m,seeds=seeds)
    except Collision as e:
        assert e.gap>prefix
        return result('FULL' if e.d==N else 'FACTOR',e.gap-1,0,perf_counter()-start,gap=e.gap,gcd=e.d)
    build=perf_counter()-start;tiles=0
    trace=seeds["trace"];theta=seeds["theta"]
    for first in range(prefix//s+1,rows+1,tile):
        count=min(tile,rows-first+1);tiles+=1
        for i,val in enumerate(window(N,s,w,A,lam,first,count,backend),first):
            if content(val,N)==1:continue
            lo=max(prefix+1,(i-1)*s+1);hi=min(i*s,B)
            a=powg(seeds["phi"],lo,N)[1];b=powg(seeds["phi"],lo+1,N)[1]
            for d in range(lo,hi+1):
                q=gcd(a,N)
                if q>1:return result('FULL' if q==N else 'FACTOR',d-1,tiles,build,gap=d,gcd=q)
                a,b=b,(trace*b-theta*a)%N
    return result('NO_COLLISION',B,tiles,build)
