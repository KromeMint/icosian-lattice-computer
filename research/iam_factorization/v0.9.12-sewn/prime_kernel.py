"""Native golden + conjugate-sewn prime harness, exact integer witnesses.
No probable-prime routine or factor-truth input. PASS is not PRIME.
"""
import argparse,json
from functools import lru_cache
from fractions import Fraction
from math import gcd,isqrt
from time import perf_counter
from golden import fib_pair,epsilon,signature,exact_bounded_rank
from sewn_geometry import catalogue
from rational_rect import tp

def jacobi(a,n):
    if n<1 or n%2==0:raise ValueError("odd positive modulus required")
    a%=n;s=1
    while a:
        while a%2==0:
            a//=2
            if n%8 in (3,5):s=-s
        a,n=n,a
        if a%4==n%4==3:s=-s
        a%=n
    return s if n==1 else 0

def proper(d,n):return 1<d<n and n%d==0

def factor(n,d,method,**kw):
    assert proper(d,n)
    return dict(N=n,status="FACTOR",factor=d,cofactor=n//d,method=method,**kw)

def trace_mod(t,n):
    return t.numerator*pow(t.denominator,-1,n)%n

def admissible(t,n):
    a,b=t.numerator,t.denominator
    return gcd(b*(a*a-4*b*b),n)

def native_phases():
    return tuple(w['t'] for w in catalogue()['words'])

def screen(n):
    if n<2:raise ValueError("N >= 2")
    if n in (2,3,5):return dict(N=n,status="PRIME",method="base_prime")
    for d in (2,5):
        if n%d==0:return factor(n,d,"base_division")
    E=n-epsilon(n);f=fib_pair(E,n)[0]
    if f:
        d=gcd(f,n)
        return factor(n,d,"golden_rank_gcd",index=E,residue=f) if proper(d,n) else dict(N=n,status="COMPOSITE_WITNESS",method="golden_rank_failure",index=E,residue=f)
    checked=0;skipped=0
    for t in native_phases():
        g=admissible(t,n)
        if proper(g,n):return factor(n,g,"sewn_singularity",trace=str(t),checked=checked)
        if g==n:skipped+=1;continue
        x=trace_mod(t,n);chi=jacobi(x*x-4,n);assert chi in (-1,1)
        E=n-chi;d=E;s=0
        while d%2==0:d//=2;s+=1
        y=tp(x,d,n);chain=[y];passed=y==2%n
        for j in range(s):
            if passed:break
            if y==(-2)%n:passed=True;break
            for sign in (-2,2):
                g=gcd(y-sign,n)
                if proper(g,n):
                    return factor(n,g,"sewn_strong_gcd",trace=str(t),E=E,odd_part=d,step=j,residue=y,checked=checked)
            if j+1<s:y=(y*y-2)%n;chain.append(y)
        checked+=1
        if not passed:return dict(N=n,status="COMPOSITE_WITNESS",method="sewn_strong_failure",trace=str(t),E=E,odd_part=d,chain=chain,checked=checked)
    return dict(N=n,status="UNRESOLVED",method="screen_pass",checked=checked,skipped=skipped)

@lru_cache(None)
def primes_through(B):
    if B<2:return ()
    a=bytearray(b'\1')*(B+1);a[:2]=b'\0\0'
    for p in range(2,isqrt(B)+1):
        if a[p]:a[p*p::p]=b'\0'*((B-p*p)//p+1)
    return tuple(i for i in range(2,B+1) if a[i])

def trial_prime(q):
    if q<2:return False
    if q%2==0:return q==2
    return all(q%d for d in range(3,isqrt(q)+1,2))

def partial_order_factors(E,B):
    rem=E;out=[]
    for q in primes_through(B):
        if q*q>rem:break
        e=0
        while rem%q==0:rem//=q;e+=1
        if e:out.append((q,e))
    if rem>1 and rem<=(B+1)**2 and trial_prime(rem):out.append((rem,1))
    return out

def verify_certificate(cert):
    """Independent of the catalogue or claimed discovery path. Exact."""
    try:
        n=int(cert['N']);t=Fraction(cert['trace']);E=int(cert['E'])
        if n<3 or n%2==0 or E not in (n-1,n+1) or admissible(t,n)!=1:return False
        x=trace_mod(t,n)
        if tp(x,E,n)!=2%n:return False
        L=1;seen=set()
        for q,e in cert['order_factors']:
            if not isinstance(q,int) or not isinstance(e,int) or q in seen or e<1 or not trial_prime(q):return False
            seen.add(q)
            if E%(q**e) or E%(q**(e+1))==0:return False
            if gcd(tp(x,E//q,n)-2,n)!=1:return False
            L*=q**e
        return L==cert['L'] and (L-1)**2>n
    except (KeyError,ValueError,TypeError,ZeroDivisionError):return False

def order_proof(n,B):
    factors={E:partial_order_factors(E,B) for E in (n-1,n+1)}
    best=0
    for t in native_phases():
        if admissible(t,n)!=1:continue
        x=trace_mod(t,n);E=n-jacobi(x*x-4,n)
        if tp(x,E,n)!=2%n:continue
        L=1;used=[]
        for q,e in factors[E]:
            g=gcd(tp(x,E//q,n)-2,n)
            if proper(g,n):return factor(n,g,"sewn_order_gcd",trace=str(t),E=E,q=q)
            if g==1:
                L*=q**e;used.append([q,e])
                if (L-1)**2>n:
                    cert=dict(N=n,trace=str(t),E=E,order_factors=used,L=L)
                    assert verify_certificate(cert)
                    return dict(N=n,status="PRIME",method="sewn_order_certificate",certificate=cert)
        best=max(best,L)
    return dict(N=n,status="UNRESOLVED",method="order_bound_not_met",best_order_divisor=best,proof_trial_bound=B)

def run(n,*,mode="prove",proof_trial_bound=10000,golden_width=0,lift_width=256,max_width=64,profile=False,profile_width=4096):
    if mode not in ("screen","prove","factor") or proof_trial_bound<2 or golden_width<0 or profile_width<1:raise ValueError("invalid mode/budget")
    start=perf_counter();r=screen(n);screen_result=r.copy()
    if mode!="screen" and r['status']=="UNRESOLVED":
        r=order_proof(n,proof_trial_bound)
        if r['status']=="UNRESOLVED" and golden_width:
            from golden_engine import solve
            old=solve(n,max_width=golden_width,backend="python")
            if old['status'] in ("PRIME","FACTOR"):r=old|dict(method="golden_engine:"+old['method'])
            else:r['golden_fallback']=old
    if mode=="factor" and r['status'] not in ("PRIME","FACTOR"):
        from sewn_solver import solve
        folded=solve(n,lift_width=lift_width,max_width=max_width)
        if folded['status']=="FACTOR":r=folded|dict(method="sewn_fold:"+folded['method'])
        else:r=r|dict(fold_result=folded)
    if profile and r['status']=="PRIME":
        bounded=exact_bounded_rank(n,n-epsilon(n),max_width=profile_width)
        r['prime_profile']=signature(n,bounded['rank'])|dict(rank_status="EXACT") if bounded['status']=="RANK" else bounded
    return r|dict(screen=screen_result,mode=mode,seconds=perf_counter()-start)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("N",type=int);p.add_argument("--mode",choices=("screen","prove","factor"),default="prove")
    for key,default in (("proof-trial-bound",10000),("golden-width",0),("lift-width",256),("max-width",64),("profile-width",4096)):
        p.add_argument("--"+key,type=int,default=default)
    p.add_argument("--profile",action="store_true")
    a=vars(p.parse_args());n=a.pop("N");print(json.dumps(run(n,**a),indent=2))
