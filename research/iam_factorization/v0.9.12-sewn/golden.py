"""Integer golden scalar arithmetic. No oracle or witness inputs."""
from math import gcd, isqrt

def norm(v):
    a,b=v
    return a*a+a*b-b*b

def overlap(v,w):
    a,b=v; c,d=w
    return a*d-b*c

def shift(v,n):
    a,b=v
    return b,(a+b)%n

def conjugate(v,n):
    a,b=v
    return (a+b)%n,-b%n

def inverse_shift(v,n):
    a,b=v
    return (b-a)%n,a

def fib_pair(k,n):
    if k<0 or n<2:
        raise ValueError("require k >= 0, n >= 2")
    a,b=0,1
    for bit in bin(k)[2:]:
        c,d=a*(2*b-a)%n,(a*a+b*b)%n
        a,b=(d,(c+d)%n) if bit=='1' else (c,d)
    return a,b

def power_params(k,n):
    f,g=fib_pair(k,n)
    return (g-f)%n,f,g

def apply_power(v,params,n):
    a,b=v; f,g,h=params
    return (a*f+b*g)%n,(a*g+b*h)%n

def direction(k,n):
    f,g=fib_pair(k,n)
    return (g-f)%n,f

def epsilon(p):
    """Residue filter for any integer; prime type only for prime p."""
    if p%5==0:return 0
    return 1 if p%5 in (1,4) else -1

def full_period(p,L):
    if p==2:return L
    if L%2:return 4*L
    return L if L%4==2 else 2*L

def signature(p,L):
    """Call only with an independently established prime and exact rank."""
    e=epsilon(p)
    if L<=0 or (p-e)%L:
        raise ValueError("inconsistent prime rank")
    return dict(prime=p,rank=L,epsilon=e,fixed=e+1,
                orbits=(p-e)//L,full_period=full_period(p,L))

def lower_bound(L):
    return (2*L if L%2 else L)-1

def family_candidates(n,L):
    """All possible smallest prime divisors after a certified common rank."""
    if L<3:raise ValueError("rank >= 3 required")
    root=isqrt(n)
    for k in range(1,(root+1)//L+1):
        for e in (-1,1):
            d=k*L+e
            if 3<=d<=root and gcd(d,10)==1 and epsilon(d)==e:
                yield d

def normalize(v,n,k):
    """Affine coordinate, or None for infinity. Coefficient gcd is a witness.

    The direction is T^k(1,0); a=F_(k-1), b=F_k. Return the
    actual Fibonacci index of a proper gcd, not an inferred rank.
    """
    a,b=v
    for x,index in ((a,k-1),(b,k)):
        g=gcd(x,n)
        if 1<g<n:
            assert index>=1
            return None,(g,index)
    return (b*pow(a,-1,n)%n if a else None),None

def exact_bounded_rank(n,B,*,max_width):
    """Optional BSGS global rank recovery, not a primality test.
    Returns a proper factor, exact rank <= B, or unknown.
    """
    if n<2 or B<1 or max_width<1:raise ValueError("bad bound")
    B=min(B,max_width**2)
    s=isqrt(B-1)+1
    baby={};v=(1,0)
    steps=0
    for j in range(s):
        r,w=normalize(v,n,j);steps+=1
        if w:return dict(status="FACTOR",factor=w[0],gap=w[1],evaluations=steps)
        if r in baby:return dict(status="RANK",rank=j-baby[r],evaluations=steps)
        baby[r]=j
        v=shift(v,n)
    t=power_params(s,n);v=(1,0)
    for i in range(1,(B+s-1)//s+1):
        v=apply_power(v,t,n)
        r,w=normalize(v,n,i*s);steps+=1
        if w:return dict(status="FACTOR",factor=w[0],gap=w[1],evaluations=steps)
        if r in baby:
            L=i*s-baby[r]
            if L<=B:return dict(status="RANK",rank=L,evaluations=steps)
    return dict(status="UNKNOWN_RANK_BUDGET",bound=B,evaluations=steps)
