"""Source-specific rank envelope from exact inert golden-field prime orbits.
No target factor is used to construct the lift atlas.
"""
from golden_rails import catalogue
from twin_fold import Ring,first_nonunit
from cross_phase import tpower
from prime_kernel import primes_through
from sewn_solver import stages
from math import gcd,lcm,isqrt
from functools import lru_cache
from pathlib import Path
from time import perf_counter
import json
@lru_cache(None)
def factors(n):
    a=n;out=[]
    for q in primes_through(isqrt(n)):
        if q*q>a:break
        e=0
        while a%q==0:a//=q;e+=1
        if e:out.append((q,e))
    if a>1:out.append((a,1))
    return tuple(out)
def modtrace(t,p):
    return tuple(a.numerator*pow(a.denominator,-1,p)%p for a in t)
@lru_cache(None)
def atlas(W=4096,prime_bound=None):
    # M has exactly the previously-tested smooth exponent; no wider base bound.
    ev,ss=stages(W);M=ss[-1][2];P=[p for p in primes_through(prime_bound or W) if p>5 and p%5 in (2,3)]
    rows=[]
    for i,w in enumerate(catalogue()['words']):
        extra=1;records=[];history=[];checks=0;last=0
        for p in P:
            try:x=modtrace(w['t'],p)
            except ValueError:continue
            R=Ring(p,(0,0));D=R.ks(R.km(x,x),(4,0));nd=R.knorm(D)
            if nd==0:continue
            chi=1 if pow(nd,(p-1)//2,p)==1 else -1
            E=p*p-chi;k=E
            assert tpower(R,x,E)==(2,0)
            fs=factors(E)
            for q,e in fs:
                for _ in range(e):
                    if k%q or tpower(R,x,k//q)!=(2,0):break
                    k//=q
            assert tpower(R,x,k)==(2,0)
            for q,_ in fs:
                if k%q==0:assert tpower(R,x,k//q)!=(2,0)
            checks+=1
            u=k//gcd(k,M);nxt=lcm(extra,u)
            if nxt!=extra:
                records.append(dict(p=p,chi=chi,rank=k,extra=u,multiplier=nxt//extra))
                extra=nxt
            # store stage by actual discovered rank, not a synthetic exponent
        for rec in records:
            m=rec['multiplier'];last=rec['p'];history.append((last,m))
        rows.append(dict(id=i,trace=list(map(str,w['t'])),extra=extra,rank_checks=checks,records=records,history=history))
    return dict(W=W,prime_bound=prime_bound or W,primes=len(P),base_bits=M.bit_length(),rows=rows)

def solve(n,W=4096,L=1024,prime_bound=None):
    t=perf_counter();A=atlas(W,prime_bound);ev,ss=stages(W);M=ss[-1][2];ledger=[]
    def done(status,**kw):return dict(N=n,status=status,W=W,L=L,prime_bound=prime_bound or W,seconds=perf_counter()-t,ledger=ledger,**kw)
    for i,w in enumerate(catalogue()['words']):
        R=Ring(n,w['D']);base=R.kred(w['s'])+(1,0);log=dict(id=i,trace=list(map(str,w['t'])),lifts=[]);ledger.append(log)
        d=gcd(10*R.knorm(R.D)*R.knorm(R.norm(base)),n)
        if 1<d<n:return done('FACTOR',factor=d,method='singular',id=i)
        if d==n:log['status']='DEGENERATE';continue
        U=R.power(base,M);E=M
        d=R.kgcd(U[2:]);assert d==1 # completed matched baseline on these residuals
        collision=False
        for p,m in A['rows'][i]['history']:
            U=R.power(U,m);E*=m;d=R.kgcd(U[2:]);log['lifts'].append([p,d])
            if d>1:
                assert R.kgcd(R.power(base,E)[2:])==d
                if d<n:return done('FACTOR',factor=d,method='atlas_lift',id=i,atlas_prime=p,exponent_bits=E.bit_length())
                d0=gcd(gcd(*U[2:]),n)
                if 1<d0<n:return done('FACTOR',factor=d0,method='atlas_embedding',id=i,atlas_prime=p,exponent_bits=E.bit_length())
                log['status']='FULL_ALIAS_UNRESOLVED';collision=True;break
        if collision:continue
        f=first_nonunit(R,U,L*L,L,'gmp',prefix=1)
        log['fold']=f;log['status']=f['status']
        if f['status']=='NO_COLLISION':continue
        j,d=f['gap'],f['gcd'];v=R.power(base,E*j)[2:]
        assert R.kgcd(v)==d
        if 1<d<n:return done('FACTOR',factor=d,method='atlas_fold',id=i,gap=j,exponent_bits=E.bit_length())
        d0=gcd(gcd(*v),n)
        if 1<d0<n:return done('FACTOR',factor=d0,method='atlas_embedding',id=i,gap=j,exponent_bits=E.bit_length())
        log['status']='FULL_ALIAS_UNRESOLVED'
    return done('UNKNOWN')
if __name__=='__main__':
    t=perf_counter();A=atlas();print('atlas primes',A['primes'],'exact rank checks',sum(r['rank_checks'] for r in A['rows']),'base bits',A['base_bits'],'extra bit range',min(r['extra'].bit_length() for r in A['rows']),max(r['extra'].bit_length() for r in A['rows']),'max new multiplier',max(rec['multiplier'] for r in A['rows'] for rec in r['records']),'atlas seconds',perf_counter()-t,flush=True)
    Path('rank_atlas.json').write_text(json.dumps(A,separators=(',',':')))
    rows=json.loads(Path('../v0.9.14-failure-audit/full_failure_ledgers.json').read_text());out=[]
    for x in rows:
        r=solve(x['residual'])
        print(str(x['parent'])[:10],x['residual'].bit_length(),r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),flush=True)
        if r['status']=='FACTOR':assert 1<r['factor']<x['residual'] and x['residual']%r['factor']==0
        out.append(dict(parent=x['parent'],neighbor=x['neighbor'],residual=x['residual'],result=r))
        Path('rank_lift_results.json').write_text(json.dumps(out,separators=(',',':')))
