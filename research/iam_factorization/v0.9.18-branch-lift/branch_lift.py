"""Preserve and interrogate exact orthogonal phase-power branches.

Only the existing E and the exact relation orders choose new exponents.
No modulus-factor truth is used in selecting the schedule.
"""
from pathlib import Path
from fractions import Fraction as F
from math import gcd,prod
from time import perf_counter
from collections import Counter
import multiprocessing as mp,json
from twin_fold import Ring
from cross_phase import tpower
from rational_rect import tp,grect as rational_rect,stats
from rectangle import grect as golden_rect

E=int(json.loads(Path('../v0.9.15-holonomy-atlas/shared_lift_exponent.json').read_text())['E_hex'],16)
REL=json.loads(Path('../v0.9.17-mixed-orthogonal-chords/phase_relations.json').read_text())
INPUT=json.loads(Path('../v0.9.16-orthogonal-atlas/orthogonal_results.json').read_text())
def valuation(n,p):
    v=0
    while n%p==0:n//=p;v+=1
    return v
V2,V3=valuation(E,2),valuation(E,3)
BASE=E//(2**V2*3**V3)
# The 2- and 3-adic boundary variants preserve branch residues of the
# exact order-2/3 common power relations. All exponents divide E.
VAR=[('odd',E//2**V2),('three_free',E//3**V3),('two_three_free',BASE),('two_once',E//2**(V2-1))]
# Two-adic and three-adic stages, and the full E as a control.
STAGES=[(f'2^{k}',E//2**(V2-k)) for k in range(V2+1)]+[(f'3^{k}',E//3**(V3-k)) for k in range(V3+1)]
STAGES=list(dict.fromkeys(STAGES))
def traces(r):
    return tuple(tuple(map(F,t)) if r['kind']=='direct_pair' else (F(t),F(0)) for t in r['traces'])
def mod(t,n):return tuple(v.numerator*pow(v.denominator,-1,n)%n for v in t)
def spectral(G,t):
    c=G.km(t,(pow(2,-1,G.N),0));R=Ring(G.N,G.ks((1,0),G.km(c,c)));g=c+(1,0)
    assert R.norm(g)==(1,0);return R,g

def solve(n,L=1024):
    start=perf_counter();G=Ring(n,(0,0));ledger=[];cache={};seeds=[]
    def result(status,**kw):return dict(N=n,status=status,E_bits=E.bit_length(),L=L,seconds=perf_counter()-start,seeds=seeds,ledger=ledger,**kw)
    def factor(d,**kw):assert 1<d<n and n%d==0;return result('FACTOR',factor=d,**kw)
    def lift(t,k):
        key=(t,k)
        if key not in cache:cache[key]=tpower(G,mod(t,n),k)
        return cache[key]
    def checks(a):
        # A full norm collision can still be a proper coefficient-content
        # collision in a split golden algebra. Keep both, not just norm.
        return G.kgcd(a),gcd(gcd(*a),n)
    for i,r in enumerate(REL):
        t,u=traces(r);d=gcd(10*prod(v.denominator for x in (t,u) for v in x),n)
        if 1<d<n:return factor(d,method='denominator',relation=i)
        assert d==1
        for label,k in STAGES:
            a,b=lift(t,k),lift(u,k)
            # Exact short-power coherence: T_m(a)=sign^k T_n(b).
            m,j,s=r['m'],r['n'],r['sign']
            assert tpower(G,a,m)==tuple(v*(s if k%2 else 1)%n for v in tpower(G,b,j))
            vals={'t_minus_2':G.ks(a,(2,0)),'t_plus_2':G.ka(a,(2,0)),
                  'u_minus_2':G.ks(b,(2,0)),'u_plus_2':G.ka(b,(2,0)),
                  'difference':G.ks(a,b),'sum':G.ka(a,b)}
            check={name:checks(z) for name,z in vals.items()}
            seeds.append(dict(relation=i,stage=label,exponent_divisor=E//k,checks=check))
            for name,ds in check.items():
                for v,d in zip(('norm','content'),ds):
                    if 1<d<n:return factor(d,method='branch_seed',relation=i,variant=label,exponent_divisor=E//k,expression=name,gcd_kind=v)
    for i,r in enumerate(REL):
        t,u=traces(r)
        for label,k in VAR:
            a,b=lift(t,k),lift(u,k);row=dict(relation=i,source_kind=r['kind'],variant=label,exponent_divisor=E//k,
                                            traces=r['traces'],**stats());ledger.append(row)
            if a==b:
                row['status']='IDENTICAL_LIFTED_TRACE';continue
            # The same seed checks also cover the joint 2/3-free variant.
            for name,z in [('difference',G.ks(a,b)),('sum',G.ka(a,b)),('t_minus_2',G.ks(a,(2,0))),('t_plus_2',G.ka(a,(2,0))),('u_minus_2',G.ks(b,(2,0))),('u_plus_2',G.ka(b,(2,0)))]:
                for v,d in zip(('norm','content'),checks(z)):
                    if 1<d<n:return factor(d,method='branch_seed',relation=i,variant=label,exponent_divisor=E//k,expression=name,gcd_kind=v)
            if not a[1] and not b[1]:
                f=rational_rect(n,a[0],b[0],L,row)
                if f:
                    x,y,d=f
                    assert gcd(tp(a[0],x,n)-tp(b[0],y,n),n)==d
            else:
                RA,ga=spectral(G,a);RB,gb=spectral(G,b)
                f=golden_rect(RA,ga,RB,gb,L,row)
                if f:
                    x,y,d=f;assert G.kgcd(G.ks(tpower(G,a,x),tpower(G,b,y)))==d
            if f:
                row['status']='FACTOR'
                return factor(d,method='branch_rectangle',relation=i,variant=label,exponent_divisor=E//k,i=x,j=y,gcd_kind='norm')
            row['status']='NO_PROPER_FACTOR'
    return result('UNKNOWN')
def worker(x):
    r=solve(x['residual']);return {k:v for k,v in x.items() if k!='result'}|dict(result=r)
if __name__=='__main__':
    print('E',E.bit_length(),'v2',V2,'v3',V3,'relations',len(REL),'seed stages',len(STAGES),'rectangle variants',[(a,E//k) for a,k in VAR],flush=True)
    start=perf_counter();out=[]
    with mp.get_context('fork').Pool(6) as p:
        for x in p.imap_unordered(worker,INPUT):
            r=x['result'];out.append(x)
            print(str(x['parent'])[:10],x['residual'].bit_length(),r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),dict(Counter(w['status'] for w in r['ledger'])),flush=True)
            Path('branch_lift_results.json').write_text(json.dumps(out,separators=(',',':')))
    print('parallel wall',perf_counter()-start,flush=True)
