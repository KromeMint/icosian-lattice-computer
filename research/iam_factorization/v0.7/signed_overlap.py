"""Unimodular adjacent ratio cells: exact signed residual pairs.

No projection-only assumption: retain U=b*q-a*p and V=c*p-d*q.
Interval tests are necessary conditions, never an integer solution proof.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import gcd
from functools import lru_cache
from ratio_atlas import mediant_centers,ratio_bounds,ceil_sqrt,floor_sqrt
from paired_projection import pairs
from carrier import clocks,h24,qmul,conj,vertices

def ceildiv(a,b):return -(-a//b)

@dataclass(frozen=True)
class Gap:
    a:int;b:int;c:int;d:int
    left:Fraction;right:Fraction
    ulo:int;uhi:int;vlo:int;vhi:int
    @property
    def empty(self):return self.ulo>self.uhi or self.vlo>self.vhi
    def forward(self,p,q):return self.b*q-self.a*p,self.c*p-self.d*q
    def inverse(self,u,v):return self.d*u+self.b*v,self.c*u+self.a*v
    def norm(self,u,v):
        p,q=self.inverse(u,v);return p*q
    def children(self,u,v):
        if u<=v:return 'left',(u,v-u)
        return 'right',(u-v,v)
    def center_mean(self,u,v,side):
        p,q=self.inverse(u,v)
        m,n=(self.a,self.b) if side=='left' else (self.c,self.d)
        s=2 if m%2 and n%2 else 1
        return (m*p+n*q)//s

def make_gap(N,a,b,c,d,l,r):
    assert b*c-a*d==1 and Fraction(a,b)<=l<=r<=Fraction(c,d)
    def usq(t):return N*(b*t-a)**2/t
    def vsq(t):return N*(c-d*t)**2/t
    return Gap(a,b,c,d,l,r,ceil_sqrt(usq(l)),floor_sqrt(usq(r)),ceil_sqrt(vsq(r)),floor_sqrt(vsq(l)))

def gaps(N,k,Q,halves=False):
    R=ratio_bounds(N,k)
    if R is None or R[0]>R[1]:return ()
    cs=mediant_centers(Q);out=[]
    for (a,b),(c,d) in zip(cs,cs[1:]):
        l=max(R[0],Fraction(a,b));r=min(R[1],Fraction(c,d))
        if l>r:continue
        mid=Fraction(a+c,b+d)
        if not halves:out.append(make_gap(N,a,b,c,d,l,r));continue
        if l<=min(mid,r):out.append(make_gap(N,a,b,c,d,l,min(mid,r)))
        if max(l,mid)<=r:out.append(make_gap(N,a,b,c,d,max(l,mid),r))
    return tuple(out)

def intersect(r,M,lo,hi):
    a=r+M*ceildiv(lo-r,M);b=r+M*((hi-r)//M)
    return (a,b) if a<=b else None

def residual_support(N,g,M,k):
    """Complete modular pair image and safe rectangle/product/width clip."""
    if g.empty:return (),0,0
    L,H=1<<(k-1),(1<<k)-1
    out=[];raw=interval=0
    for p,q in pairs(N%M,M):
        u,v=g.forward(p,q);u%=M;v%=M;raw+=1
        U=intersect(u,M,g.ulo,g.uhi);V=intersect(v,M,g.vlo,g.vhi)
        if U is None or V is None:continue
        interval+=1
        p0,q0=g.inverse(U[0],V[0]);p1,q1=g.inverse(U[1],V[1])
        if p0>H or q0>H or p1<L or q1<L:continue
        if p0*q0>N or p1*q1<N:continue
        out.append((u,v))
    assert len(out)==len(set(out)) # determinant +/-1
    return tuple(out),raw,interval

@lru_cache(maxsize=1)
def phase_cosets():
    """Five exact left H24 cosets of 2I, indexed by four-clock phase labels."""
    H=h24();remain=set(vertices());groups=[]
    while remain:
        g=min(remain);S=frozenset(qmul(g,h) for h in H)
        assert len(S)==24 and S<=remain
        groups.append(S);remain-=S
    assert len(groups)==5
    C=tuple(v for orb in clocks() for v in orb)
    lookup={x:i for i,S in enumerate(groups) for x in S}
    return C,tuple(lookup[x] for x in C)
def native_pair(u,v):
    C,H=phase_cosets();a,b=u%120,v%120
    z=qmul(conj(C[a]),C[b])
    assert (z in h24())==(H[a]==H[b])
    return dict(u_address=divmod(a,30),v_address=divmod(b,30),
                u_coset=H[a],v_coset=H[b],overlap_in_H24=z in h24())
