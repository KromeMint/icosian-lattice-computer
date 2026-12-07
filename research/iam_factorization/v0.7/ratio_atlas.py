"""Exact rational ratio atlas for the weighted square-string search.
All interval limits are integer/rational; no floating point selection of
an admissible mean or use of the unknown factor pair.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import gcd,isqrt
from paired_wheel import bounds

def farey(Q):
    """Farey sequence on [1,2] by translating the ordinary [0,1] one.
    Return (numerator,denominator). Successor construction is exact."""
    if Q<1:raise ValueError('Q>=1')
    a,b,c,d=0,1,1,Q
    out=[(1,1)]
    while c<=d:
        out.append((c+d,d))
        t=(Q+b)//d
        a,b,c,d=c,d,t*c-a,t*d-b
    return out

def mediant_centers(Q):
    """Addition-only Stern-Brocot traversal of [1,2].
    Inorder leaves give the same reduced denominator-bounded atlas.
    """
    if Q<1:raise ValueError('Q>=1')
    out=[(1,1)];stack=[(1,1,2,1)]
    while stack:
        a,b,c,d=stack.pop();m,n=a+c,b+d
        if n>Q:out.append((c,d));continue
        stack.append((m,n,c,d));stack.append((a,b,m,n))
    return out

def floor_sqrt(x):
    return isqrt(x.numerator//x.denominator)
def ceil_sqrt(x):
    r=floor_sqrt(x);return r+(r*r*x.denominator<x.numerator)

@dataclass(frozen=True)
class Cell:
    m:int
    n:int
    ratio_lo:Fraction
    ratio_hi:Fraction
    scale:int
    radicand:int
    lo:int
    hi:int
    @property
    def span(self):return max(0,self.hi-self.lo+1)
    @property
    def parity(self):return 'half' if self.scale==2 else 'odd_full'

def ratio_bounds(N,k):
    if N<=0 or N%2==0 or k<2:raise ValueError('positive odd N and k>=2')
    B=bounds(N,k)
    if B is None:return None
    u,v=B[:2]
    # p<=q, both k-bit. q/p=N/p^2. Endpoints clipped to [1,2].
    return max(Fraction(1),Fraction(N,v*v)),min(Fraction(2),Fraction(N,u*u))

def atlas(N,k,Q):
    """All reduced centers in [1,2], denominator<=Q, split at mediants.
    Cell bounds clipped with exact rational endpoint calculations.
    Closed cells overlap at boundary only; factor results deduplicated.
    """
    R=ratio_bounds(N,k)
    if R is None or R[0]>R[1]:return ()
    cs=mediant_centers(Q);out=[]
    mids=[Fraction(a+c,b+d) for (a,b),(c,d) in zip(cs,cs[1:])]
    for i,(m,n) in enumerate(cs):
        l=max(R[0],mids[i-1] if i else Fraction(1))
        u=min(R[1],mids[i] if i<len(mids) else Fraction(2))
        if l>u:continue
        scale=2 if (m%2 and n%2) else 1
        C=4*m*n*N//(scale*scale)
        def g(t):return N*(m+n*t)**2/(scale*scale*t)
        v0,v1=g(l),g(u)
        minval=Fraction(C) if l<=Fraction(m,n)<=u else min(v0,v1)
        maxval=max(v0,v1)
        lo,hi=ceil_sqrt(minval),floor_sqrt(maxval)
        out.append(Cell(m,n,l,u,scale,C,lo,hi))
    return tuple(out)
