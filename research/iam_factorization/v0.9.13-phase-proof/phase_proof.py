"""Experimental multi-phase order certificate; requires v0.9.12-sewn.
No probabilistic oracle, truth data, or external factorizer in discovery/verification.
"""
from fractions import Fraction
from math import gcd,isqrt
from prime_kernel import (screen, native_phases, admissible, trace_mod, jacobi,
                         tp, partial_order_factors, trial_prime, proper, factor)

# Nonzero discriminant classes are not assumed equal across phases:
# each witnessed prime power independently forces p = +1 or -1 mod q**e.
def residue_classes(moduli, cap):
    M=1; rs=[0]
    for m in moduli:
        if gcd(M,m)!=1:raise ValueError("noncoprime moduli")
        inv=pow(M,-1,m)
        rs=sorted({r+M*((s-r)*inv % m) for r in rs for s in {1%m,-1%m}})
        M*=m
        if len(rs)>cap:return None
    return M,rs

def exclude(n,moduli,cap):
    """Return exhaustive small-divisor exclusion, a divisor, or no proof."""
    cand=residue_classes(moduli,cap)
    if cand is None:return None
    M,rs=cand;root=isqrt(n)
    starts=[r+max(0,(2-r+M-1)//M)*M for r in rs]
    count=sum((root-a)//M+1 for a in starts if a<=root)
    if count>cap:return None
    for a in starts:
        for p in range(a,root+1,M):
            d=gcd(p,n)
            if 1<d<n:return d
    return dict(modulus=M,classes=len(rs),tested=count)

def verify_certificate(cert,*,cap=4096,base_limit=10000):
    """Recompute each phase order implication and exhaust all allowed small divisors."""
    try:
        n=cert['N']
        if type(n) is not int or n<2:return False
        if cert['kind']=='trial':
            return n<=base_limit and trial_prime(n)
        if cert['kind']!='phase_crt' or n%2==0:return False
        powers={}
        for w in cert['witnesses']:
            q,e,E=w['q'],w['e'],w['E']
            if any(type(x) is not int for x in (q,e,E)) or not 2<=q<n or not 1<=e<=n.bit_length() or q in powers:return False
            if E not in (n-1,n+1):return False
            if w['prime_certificate']['N']!=q or not verify_certificate(w['prime_certificate'],cap=cap,base_limit=base_limit):return False
            m=q**e
            if E%m or E%(m*q)==0:return False
            t=Fraction(w['trace'])
            if admissible(t,n)!=1:return False
            x=trace_mod(t,n)
            if tp(x,E,n)!=2%n or gcd(tp(x,E//q,n)-2,n)!=1:return False
            powers[q]=m
        if not powers:return False
        info=exclude(n,[powers[q] for q in sorted(powers)],cap)
        return isinstance(info,dict) and info==cert['exclusion']
    except (KeyError,TypeError,ValueError,ZeroDivisionError,OverflowError):return False

class Discovery:
    def __init__(self,trial_bound=10000,cap=4096,recursive=True,node_cap=128,fold_budget=None,fold_cap=12):
        self.B=trial_bound; self.cap=cap;self.recursive=recursive
        self.node_cap=node_cap;self.nodes=0;self.memo={}
        self.base_limit=(self.B+1)**2
        self.fold_budget=fold_budget;self.fold_cap=fold_cap;self.folds=[]

    def known(self,E,n):
        rem=E;out=[]
        for q,e in partial_order_factors(E,self.B):
            # E can equal n+1 but every genuine prime q must be < n to recurse.
            if q>=n:continue
            out.append((q,e,dict(N=q,kind='trial')));rem//=q**e
        # Split a remainder only when a native screen actually returns a factor,
        # or recurse to certify a possible prime; never assume a screen pass.
        if rem>1 and self.recursive:
            queue=[rem];found={}
            while queue and self.nodes<self.node_cap:
                q=queue.pop()
                if q>=n:continue
                r=self.prove(q)
                if r['status']=='COMPOSITE_WITNESS' and self.fold_budget and len(self.folds)<self.fold_cap:
                    from sewn_solver import solve
                    W,L=self.fold_budget
                    f=solve(q,lift_width=W,max_width=L)
                    self.folds.append(dict(N=q,status=f['status'],seconds=f['seconds'],factor=f.get('factor'),method=f.get('method')))
                    if f['status']=='FACTOR':r=f
                if r['status']=='PRIME':
                    found[q]=r['certificate']
                elif r['status']=='FACTOR':
                    queue.extend([r['factor'],q//r['factor']])
            for q,c in found.items():
                e=0;v=E
                while v%q==0:e+=1;v//=q
                if not any(x[0]==q for x in out):out.append((q,e,c))
        return out

    def prove(self,n,*,top=False):
        if n in self.memo:return self.memo[n]
        if n in (2,3,5) or (not top and n<=self.base_limit and trial_prime(n)):
            return dict(N=n,status='PRIME',certificate=dict(N=n,kind='trial'))
        if self.nodes>=self.node_cap:return dict(N=n,status='UNRESOLVED',method='node_cap')
        self.nodes+=1
        s=screen(n)
        if s['status']!='UNRESOLVED':
            self.memo[n]=s;return s
        fs={E:self.known(E,n) for E in (n-1,n+1)}
        selected={}
        # Preserve source-phase origin of every witnessed order valuation.
        for t in native_phases():
            if admissible(t,n)!=1:continue
            x=trace_mod(t,n);E=n-jacobi(x*x-4,n)
            if tp(x,E,n)!=2%n:continue
            for q,e,c in fs[E]:
                if q in selected and selected[q]['e']>=e:continue
                g=gcd(tp(x,E//q,n)-2,n)
                if proper(g,n):
                    r=factor(n,g,'phase_order_gcd',trace=str(t),E=E,q=q);self.memo[n]=r;return r
                if g!=1:continue
                selected[q]=dict(q=q,e=e,E=E,trace=str(t),prime_certificate=c)
                info=exclude(n,[q**selected[q]['e'] for q in sorted(selected)],self.cap)
                if type(info) is int:
                    r=factor(n,info,'phase_crt_divisor');self.memo[n]=r;return r
                if isinstance(info,dict):
                    cert=dict(N=n,kind='phase_crt',witnesses=[selected[q] for q in sorted(selected)],exclusion=info)
                    assert verify_certificate(cert,cap=self.cap,base_limit=self.base_limit)
                    r=dict(N=n,status='PRIME',method='phase_crt_certificate',certificate=cert)
                    self.memo[n]=r;return r
        r=dict(N=n,status='UNRESOLVED',method='phase_crt_budget',witnessed_powers=[(q,w['e']) for q,w in sorted(selected.items())]);self.memo[n]=r;return r

def run(n,**kw):
    d=Discovery(**kw);r=d.prove(n,top=True);return r|dict(nodes=d.nodes,folds=d.folds,limits=dict(base_limit=d.base_limit,cap=d.cap,node_cap=d.node_cap,trial_bound=d.B,fold_budget=d.fold_budget,fold_cap=d.fold_cap))

if __name__=='__main__':
    import argparse,json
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
    print(json.dumps(run(a.N,recursive=not a.no_recursion,trial_bound=a.trial_bound,cap=a.candidate_cap,node_cap=a.node_cap,fold_budget=tuple(a.fold) if a.fold else None,fold_cap=a.fold_cap),indent=2))
