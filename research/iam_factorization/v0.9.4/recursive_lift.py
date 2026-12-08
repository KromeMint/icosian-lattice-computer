"""Public recursive golden state and width-coupled atlas schedule."""
from math import gcd,lcm
from golden import fib_pair
from golden_fold import mul,powg,ONE
from lift_atlas import rank_small,trial_factors

class Atlas:
    def __init__(self,N):
        self.N=N;self.m=1;self.phi=(0,1);self.count=0
        self.factors=set();self.ps=[];self.next_int=2;self.updates=0
        # Full 30-tick period shell. Transform is scalar, not physical H30 RTL.
        for r in range(1,31):self.absorb(r)
    def absorb(self,r):
        t=r//gcd(self.m,r)
        if t>1:
            self.phi=powg(self.phi,t,self.N)
            self.m*=t;self.factors.update(trial_factors(t));self.updates+=1
        return t
    def extend(self,count):
        if count<self.count:raise ValueError('non-monotone atlas')
        old=self.m
        while self.count<count:
            p=self.next_int;self.next_int+=1
            if not all(p%q for q in self.ps if q*q<=p):continue
            self.ps.append(p);self.count+=1
            self.absorb(rank_small(p))
        assert self.m%old==0
        return self.m//old
    def seeds(self):
        n=self.N;a,b=self.phi;theta=1-2*(self.m%2)
        # phi^m + psi^m, psi^(-m)=theta phi^m, gamma^m=theta phi^(2m)
        psi_inv=(theta*a%n,theta*b%n)
        g=mul(self.phi,psi_inv,n)
        ig=((g[0]+g[1])%n,-g[1]%n) # conjugate, norm gamma=1
        assert mul(g,ig,n)==ONE
        return dict(fm=b,trace=(2*a+b)%n,theta=theta,psi_inv=psi_inv,g=g,ig=ig,phi=self.phi)

def plan(n,width,B,cycles_cap=6,base_atlas=200):
    """Scheduling policy, not a theorem: one level per 30 input bits,
    geometric atlas/width growth under fixed resource caps."""
    levels=min(cycles_cap,max(1,(n.bit_length()+29)//30))
    for c in range(levels):
        shift=levels-1-c
        yield dict(cycle=c,atlas_count=base_atlas<<c,
                   width=max(1,(width+(1<<shift)-1)>>shift),
                   budget=max(1,(B+(1<<(2*shift))-1)>>(2*shift)))

def carry_prefix(m,certs):
    """Any prior prefix J at exponent a certifies floor(J/(m/gcd(a,m)))."""
    return max((J//(m//gcd(a,m)) for a,J in certs),default=0)
