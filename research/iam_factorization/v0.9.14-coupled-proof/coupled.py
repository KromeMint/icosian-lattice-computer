"""IAM follow-on. Couple signs only where exact common-phase/squareclass or
overlapping order witnesses force agreement. Baseline v0.9.13 is unchanged."""
from fractions import Fraction
from math import gcd,isqrt,prod
from phase_proof import Discovery as OldDiscovery,exclude
from prime_kernel import native_phases,admissible,trace_mod,jacobi,tp,proper,factor
from independent_coupled import verify

def disc(t):
    f=Fraction(t);return f.numerator*f.numerator-4*f.denominator*f.denominator

def groups(witnesses):
    parent={};powers={};phase={}
    def find(q):
        parent.setdefault(q,q)
        while parent[q]!=q:
            parent[q]=parent[parent[q]];q=parent[q]
        return q
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:parent[b]=a
    for w in witnesses:
        q,e=w['q'],w['e'];m=q**e
        find(q);powers[q]=max(powers.get(q,1),m)
        if m<=2:continue # ±1 identical, cannot transport a sign
        d=disc(w['trace'])
        # The same discriminant squareclass has the same split type modulo
        # every prime divisor of N (by the admissibility premise).
        for d0,r in phase.items():
            P=d*d0
            if P>0 and isqrt(P)**2==P:union(q,r)
        phase[d]=q
    buckets={}
    for q,m in powers.items():
        k=find(q);buckets[k]=buckets.get(k,1)*m
    return sorted(buckets.values())

class Discovery(OldDiscovery):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.graph=[]

    def known(self,E,n):
        ans=super().known(E,n)
        self.graph.append(dict(parent=n,E=E,known=[(q,e) for q,e,c in ans],
                               remainder=E//prod(q**e for q,e,c in ans)))
        return ans

    def prove(self,n,*,top=False):
        if n in self.memo:return self.memo[n]
        from prime_kernel import screen,trial_prime
        if n in (2,3,5) or (not top and n<=self.base_limit and trial_prime(n)):
            return dict(N=n,status='PRIME',certificate=dict(N=n,kind='trial'))
        if self.nodes>=self.node_cap:return dict(N=n,status='UNRESOLVED',method='node_cap')
        self.nodes+=1
        s=screen(n)
        if s['status']!='UNRESOLVED':
            self.memo[n]=s;return s
        fs={E:self.known(E,n) for E in (n-1,n+1)}
        ws=[];primes={};old_groups=None
        for t in native_phases():
            if admissible(t,n)!=1:continue
            x=trace_mod(t,n);E=n-jacobi(x*x-4,n)
            if tp(x,E,n)!=2%n:continue
            for q,e,c in fs[E]:
                g=gcd(tp(x,E//q,n)-2,n)
                if proper(g,n):
                    r=factor(n,g,'coupled_order_gcd',trace=str(t),E=E,q=q);self.memo[n]=r;return r
                if g!=1:continue
                ws.append(dict(q=q,e=e,E=E,trace=str(t)));primes[str(q)]=c
            if not ws:continue
            gs=groups(ws)
            if gs==old_groups:continue
            old_groups=gs
            info=exclude(n,gs,self.cap)
            if type(info) is int:
                r=factor(n,info,'coupled_crt_divisor');self.memo[n]=r;return r
            if isinstance(info,dict):
                cert=dict(N=n,kind='coupled_crt',witnesses=ws[:],primes=primes.copy(),groups=gs,exclusion=info)
                assert verify(cert,cap=self.cap,base_limit=self.base_limit)
                r=dict(N=n,status='PRIME',method='coupled_crt_certificate',certificate=cert);self.memo[n]=r;return r
        powers={}
        for w in ws:powers[w['q']]=max(powers.get(w['q'],0),w['e'])
        r=dict(N=n,status='UNRESOLVED',method='coupled_crt_budget',witnessed_powers=sorted(powers.items()),groups=groups(ws),witnesses=len(ws));self.memo[n]=r;return r

def run(n,**kw):
    d=Discovery(**kw);r=d.prove(n,top=True)
    return r|dict(nodes=d.nodes,folds=d.folds,dependencies=d.graph,limits=dict(base_limit=d.base_limit,cap=d.cap,node_cap=d.node_cap,trial_bound=d.B,fold_budget=d.fold_budget,fold_cap=d.fold_cap))

if __name__=='__main__':
    import argparse,json,time
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('N',type=int)
    p.add_argument('--no-recursion',action='store_true')
    p.add_argument('--trial-bound',type=int,default=10000)
    p.add_argument('--candidate-cap',type=int,default=4096)
    p.add_argument('--node-cap',type=int,default=128)
    p.add_argument('--fold',type=int,nargs=2,metavar=('W','L'))
    p.add_argument('--fold-cap',type=int,default=12)
    a=p.parse_args()
    if a.N<2 or a.trial_bound<2 or a.candidate_cap<1 or a.node_cap<1 or a.fold_cap<0 or (a.fold and (a.fold[0]<2 or a.fold[1]<3)):p.error('invalid candidate or caps')
    t=time.perf_counter()
    r=run(a.N,recursive=not a.no_recursion,trial_bound=a.trial_bound,cap=a.candidate_cap,node_cap=a.node_cap,fold_budget=tuple(a.fold) if a.fold else None,fold_cap=a.fold_cap)
    print(json.dumps(r|dict(seconds=time.perf_counter()-t),indent=2))
