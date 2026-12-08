"""Shared lift from exact ranks measured across native golden rails.
Single common exponent E; no target-factor information used to build it.
"""
from sewn_geometry import catalogue as baseline
from holonomy_atlas import catalogue as incident
from diamond_atlas import catalogue as diamond
from golden_rails import catalogue as golden
from sewn_solver import stages,alpha
from rational_rect import tp,grect,stats
from plane_fold import first_nonunit
from twin_fold import Ring,first_nonunit as golden_first
from cross_phase import tpower
from rectangle import grect as golden_rect
from math import gcd,lcm
from pathlib import Path
from time import perf_counter
import multiprocessing as mp,json

C=None;E=None
def prepare():
    global C,E
    words={};pairs={}
    for cat in (baseline(),incident(),diamond()):
        for w in cat['words']:words.setdefault(abs(w['t']),w)
        for p in cat['pairs']:pairs.setdefault(tuple(sorted(map(abs,p['t']))),p)
    C=dict(words=list(words.values()),pairs=list(pairs.values()),golden=golden()['words'])
    M=stages(4096)[1][-1][2]
    A=json.loads(Path('wide_rank_atlas.json').read_text())
    F=lcm(*(r['extra'] for r in A['rows']))
    E=M*F
    return M.bit_length(),F.bit_length()

def solve(n,L=1024):
    start=perf_counter();ledger=[];phase_cache={}
    def done(status,**kw):return dict(N=n,status=status,E_bits=E.bit_length(),L=L,seconds=perf_counter()-start,ledger=ledger,**kw)
    def factor(d,**kw):assert 1<d<n and n%d==0;return done('FACTOR',factor=d,**kw)
    def rlift(t):
        key=abs(t)
        if key not in phase_cache:
            x=key.numerator*pow(key.denominator,-1,n)%n
            phase_cache[key]=tp(x,E,n)
        return phase_cache[key]
    for i,w in enumerate(C['words']):
        t=w['t'];R,b,d=alpha(t,n);row=dict(kind='rational_single',id=i,trace=str(t));ledger.append(row)
        if 1<d<n:return factor(d,method='singular_rational',id=i)
        if d==n:row['status']='DEGENERATE';continue
        U=R.pow(b,E);d=gcd(U[1],n)
        if 1<d<n:return factor(d,method='shared_rational_seed',id=i,gap=1)
        if d==n:row['status']='FULL_ALIAS_UNRESOLVED';continue
        f=first_nonunit(R,U,L*L,L,'gmp');row['fold']=f;row['status']=f['status']
        if f['status']!='NO_COLLISION':
            j,d=f['gap'],f['gcd'];assert gcd(R.pow(b,E*j)[1],n)==d
            if 1<d<n:return factor(d,method='shared_rational_fold',id=i,gap=j)
            row['status']='FULL_ALIAS_UNRESOLVED'
    G=Ring(n,(0,0));gs=[]
    for i,w in enumerate(C['golden']):
        R=Ring(n,w['D']);b=R.kred(w['s'])+(1,0);row=dict(kind='golden_single',id=i,trace=list(map(str,w['t'])));ledger.append(row)
        d=gcd(10*R.knorm(R.D)*R.knorm(R.norm(b)),n)
        if 1<d<n:return factor(d,method='singular_golden',id=i)
        if d==n:row['status']='DEGENERATE';gs.append(None);continue
        t=tuple(v.numerator*pow(v.denominator,-1,n)%n for v in w['t'])
        gs.append(tpower(G,t,E));U=R.power(b,E);d=R.kgcd(U[2:])
        if 1<d<n:return factor(d,method='shared_golden_seed',id=i,gap=1)
        if d==n:row['status']='FULL_ALIAS_UNRESOLVED';continue
        f=golden_first(R,U,L*L,L,'gmp',prefix=1);row['fold']=f;row['status']=f['status']
        if f['status']!='NO_COLLISION':
            j,d=f['gap'],f['gcd'];assert R.kgcd(R.power(b,E*j)[2:])==d
            if 1<d<n:return factor(d,method='shared_golden_fold',id=i,gap=j)
            row['status']='FULL_ALIAS_UNRESOLVED'
    for i,p in enumerate(C['pairs']):
        t,u=p['t'];row=dict(kind='rational_pair',id=i,traces=list(map(str,(t,u))),**stats());ledger.append(row)
        ds=[alpha(x,n)[2] for x in (t,u)]
        if any(1<d<n for d in ds):return factor(next(d for d in ds if 1<d<n),method='singular_pair',id=i)
        if n in ds:row['status']='DEGENERATE';continue
        a,b=rlift(t),rlift(u);d=gcd(a-b,n)
        if 1<d<n:return factor(d,method='shared_rational_pair_seed',id=i)
        r=grect(n,a,b,L,row)
        if r:
            k,j,d=r;assert gcd(tp(a,k,n)-tp(b,j,n),n)==d
            return factor(d,method='shared_rational_rectangle',id=i,i=k,j=j)
        row['status']='NO_PROPER_FACTOR'
    def spectral(t):
        c=G.km(t,(pow(2,-1,n),0));R=Ring(n,G.ks((1,0),G.km(c,c)));g=c+(1,0)
        assert R.norm(g)==(1,0);return R,g
    for i,a in enumerate(gs):
        row=dict(kind='golden_conjugate',id=i,**stats());ledger.append(row)
        if a is None:row['status']='DEGENERATE';continue
        b=((a[0]+a[1])%n,-a[1]%n)
        d=G.kgcd(G.ks(a,b))
        if 1<d<n:return factor(d,method='shared_conjugate_seed',id=i)
        if a==b:row['status']='IDENTICAL_LIFTED_TRACE';continue
        RA,ga=spectral(a);RB,gb=spectral(b)
        r=golden_rect(RA,ga,RB,gb,L,row)
        if r:
            k,j,d=r;assert G.kgcd(G.ks(tpower(G,a,k),tpower(G,b,j)))==d
            return factor(d,method='shared_conjugate_rectangle',id=i,i=k,j=j)
        row['status']='NO_PROPER_FACTOR'
    return done('UNKNOWN')
def worker(x):
    return dict(parent=x['parent'],neighbor=x['neighbor'],residual=x['residual'],result=solve(x['residual']))
if __name__=='__main__':
    t=perf_counter();a,b=prepare();print('shared exponent base',a,'extra',b,'total',E.bit_length(),'source counts',{k:len(v) for k,v in C.items()},'prep sec',perf_counter()-t,flush=True)
    Path('shared_lift_exponent.json').write_text(json.dumps(dict(E_hex=hex(E),base_bits=a,extra_bits=b,counts={k:len(v) for k,v in C.items()})))
    rows=json.loads(Path('../v0.9.14-failure-audit/full_failure_ledgers.json').read_text());out=[];t=perf_counter()
    with mp.get_context('fork').Pool(6) as p:
        for x in p.imap_unordered(worker,rows):
            r=x['result'];out.append(x)
            print(str(x['parent'])[:10],x['residual'].bit_length(),r['status'],r.get('factor'),r.get('method'),round(r['seconds'],3),flush=True)
            Path('shared_lift_results.json').write_text(json.dumps(out,separators=(',',':')))
    print('parallel wall seconds',perf_counter()-t,flush=True)
