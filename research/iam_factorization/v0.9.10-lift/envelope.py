"""Width-coupled complete period envelope M_W=lcm(1,...,W)."""
from math import isqrt,gcd
from hashlib import sha256
from golden import fib_pair
from golden_fold import powg,mul,ONE

def events_through(W):
    flags=bytearray(b'\1')*(W+1);flags[:2]=b'\0'*min(2,W+1)
    for p in range(2,isqrt(W)+1):
        if flags[p]:flags[p*p:W+1:p]=b'\0'*((W-p*p)//p+1)
    events=[]
    for p in range(2,W+1):
        if not flags[p]:continue
        q=p
        while q<=W:events.append((q,p));q*=p
    return sorted(events)

def product(xs):
    a=list(xs)
    if not a:return 1
    while len(a)>1:
        a=[a[i]*a[i+1] if i+1<len(a) else a[i] for i in range(0,len(a),2)]
    return a[0]

def digest(m):return sha256(m.to_bytes((m.bit_length()+7)//8,'big')).hexdigest()

class Envelope:
    def __init__(self,N,max_period):
        self.N=N;self.events=events_through(max_period);self.i=0;self.phi=(0,1);self.width=1
        self.multipliers=[]
    def extend(self,W):
        assert W>=self.width;old=self.i
        while self.i<len(self.events) and self.events[self.i][0]<=W:
            _,p=self.events[self.i];self.phi=powg(self.phi,p,self.N)
            self.multipliers.append(p);self.i+=1
        self.width=W
        return self.i-old
    def m(self):return product(self.multipliers)
    def seeds(self):
        n=self.N;a,b=self.phi;theta=-1 if self.width==1 else 1
        psi_inv=(theta*a%n,theta*b%n);g=mul(self.phi,psi_inv,n)
        ig=((g[0]+g[1])%n,-g[1]%n)
        assert mul(g,ig,n)==ONE
        return dict(fm=b,trace=(2*a+b)%n,theta=theta,psi_inv=psi_inv,g=g,ig=ig,phi=self.phi)

def strip_blocks(N,j,m,factors):
    """At first lifted full gcd, remove multiplier blocks, recurse on
    nonunit-necessity blocks, retain a leaf only if its removal gave unit.
    A returned proper gcd always has an exact original index witness."""
    from math import gcd
    a=m;checks=0
    def visit(lo,hi):
        nonlocal a,checks
        if lo==hi:return None
        b=product(factors[lo:hi]);assert a%b==0
        e=(a//b)*j
        d=gcd(fib_pair(e,N)[0],N);checks+=1
        if 1<d<N:return dict(factor=d,witness_index=e)
        if d==N:a//=b;return None
        if hi-lo==1:return None
        mid=(lo+hi)//2
        h=visit(lo,mid)
        return h if h else visit(mid,hi)
    z=visit(0,len(factors))
    return dict(z or dict(common_rank=a*j),strip_checks=checks)
