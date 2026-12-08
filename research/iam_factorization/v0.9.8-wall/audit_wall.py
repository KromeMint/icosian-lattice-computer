"""Audit public inputs after runs; independent rank bounds via partial order factoring.
No witness informs the benchmark. Unknown rank cofactors are explicitly preserved."""
import json,hashlib,math,functools
from pathlib import Path
import sympy as sp
from generate_wall import generate,canonical,prod
P=Path(__file__).resolve().parent
def load(n):return json.loads((P/(n+'.json')).read_text())
pub=load('inputs');truth=load('witnesses')
assert hashlib.sha256(canonical(truth)).hexdigest()==pub['commitment']
assert canonical(generate(truth['seed']))==canonical((pub,truth))
print('PASS committed seed and first-accepted rough sample regeneration',flush=True)
from sys import path
R=P.parent/'v0.9.7'
if not R.exists():R=P.parent/'iam-factorization-v0_9_7'
path.insert(0,str(R))
from scheduler import SPECS
from golden import fib_pair
spec={z[0]:z for z in SPECS}
def coefficient(n,z,e):
    name,s,D,k=z
    if name=='golden':return fib_pair(e,n)[0]
    a,b=1,0
    for bit in bin(e)[2:]:
        a,b=(a*a-D*b*b)%n,2*a*b%n
        if bit=='1':a,b=(s*a-D*b)%n,(a+s*b)%n
    return b
@functools.lru_cache(None)
def order_factors(n):
    # Bounded factoring; a composite remainder is explicitly not called prime.
    f=sp.factorint(n,limit=2**17)
    assert math.prod(int(p)**int(e) for p,e in f.items())==n
    return [(int(p),int(e),bool(sp.isprime(p))) for p,e in sorted(f.items())]
def rank_bounds(p,z):
    U=p-int(sp.legendre_symbol(-z[2],p))
    factors=order_factors(U);r=U
    assert coefficient(p,z,r)==0
    for a,e,prime in factors:
        if prime:
            while r%a==0 and coefficient(p,z,r//a)==0:r//=a
        else:
            while r%a==0 and coefficient(p,z,r//a)==0:r//=a
    known=1
    for a,e,prime in factors:
        if prime and r%a==0:
            assert coefficient(p,z,r//a)!=0
            b=r
            while b%a==0:known*=a;b//=a
    assert r%known==0 and coefficient(p,z,r)==0
    return dict(order_bound=U,lower_divisor=known,upper_multiple=r,exact=known==r,
                order_factorization=factors,unresolved_cofactor=r//known)
@functools.lru_cache(None)
def M(W):
    xs=[]
    for l in sp.primerange(2,W+1):
        l=int(l);v=l
        while v*l<=W:v*=l
        xs.append(v)
    return prod(xs)
def residual(r,W,z):
    e=M(W)*z[3]
    l,u=(r[x] for x in ('lower_divisor','upper_multiple'))
    a,b=l//math.gcd(l,e),u//math.gcd(u,e)
    return dict(lower_divisor=a,upper_multiple=b,exact=a==b)
def gcd_prediction(n,p,q,rank,z,W,j):
    # True if closure forced by upper divisor, false if excluded by lower
    # divisor, otherwise indeterminate. Each factor evaluated independently.
    want=1;known=True
    for v,r in zip((p,q),rank):
        a=residual(r,W,z)
        if j%a['upper_multiple']==0:want*=v
        elif j%a['lower_divisor']!=0:pass
        else:known=False
    return want if known else None
out=[]
for c,w in zip(pub['samples'],truth['witnesses']):
    p,q=w['p'],w['q'];N=c['N'];assert p*q==N and sp.isprime(p) and sp.isprime(q) and p!=q
    assert p.bit_length()==q.bit_length()==c['factor_bits'] and min(w['rough_residuals'])>1
    Ranks={z[0]:[rank_bounds(v,z) for v in (p,q)] for z in SPECS}
    row=dict(id=c['id'],N=N,p=p,q=q,prime_status='SymPy isprime: probable prime for these widths',rough_residuals=w['rough_residuals'],ranks=Ranks,tiers={})
    for tier in ('A','B','C'):
        dest=P/f"{c['id']}_{tier}.json"
        if not dest.exists():continue
        raw=json.loads(dest.read_text());b=pub['tier_'+tier] if tier!='C' else dict(lift_width=2**19,fold_width=2**19,max_gaps=2**37);r=raw.get('result')
        rr={z[0]:[residual(v,b['lift_width'],z) for v in Ranks[z[0]]] for z in SPECS}
        a=dict(status=raw['status'],bounds=rr,independent_prefix_checks=0,indeterminate_prefix_checks=0,
               lower_wall=min(min(v['lower_divisor'] for v in vs) for vs in rr.values()),
               upper_wall=min(min(v['upper_multiple'] for v in vs) for vs in rr.values()))
        row['tiers'][tier]=a
        if r:
            assert r['N']==N
            if r['status']=='FACTOR':
                assert sorted([r['factor'],r['cofactor']])==[p,q]
                z=spec[r['arm']];E=int(r['witness_hex'],16) if r['method']=='strip' else M(r['W'])*z[3]*r['gap']
                assert math.gcd(coefficient(N,z,E),N)==r['factor']
                a['factor_witness']='exact modular coefficient GCD'
                a['gap']=r.get('gap');a['arm']=r['arm']
            for e in r['ledger']:
                if e['action']=='lift':
                    z=spec[e['arm']];d=gcd_prediction(N,p,q,Ranks[z[0]],z,e['W'],1)
                    if d is not None:assert d==e['gcd']
                elif e['action']=='fold':
                    z=spec[e['arm']];rs=[residual(v,e['W'],z) for v in Ranks[z[0]]]
                    lo=min(v['lower_divisor'] for v in rs);hi=min(v['upper_multiple'] for v in rs)
                    # Each first closure lies between lo and hi. Verify
                    # every prefix if lower bound suffices; otherwise ledger
                    # is exact fold certificate but post-run bound inconclusive.
                    assert e['prefix']<hi
                    if e['prefix']<lo:a['independent_prefix_checks']+=1
                    else:a['indeterminate_prefix_checks']+=1
                    if e['status']=='NO_COLLISION':assert e['prefix']==e['cap']
                    else:
                        assert lo<=e['gap']<=hi and e['prefix']==e['gap']-1
                        d=gcd_prediction(N,p,q,Ranks[z[0]],z,e['W'],e['gap'])
                        if d is not None:assert d==e['gcd']
            if r['status']=='UNKNOWN':
                assert all(v['retired'] or v['prefix']==b['max_gaps'] for v in r['states'])
        print('AUDIT',c['id'],tier,a['status'],'closure min bounds',a['lower_wall'],a['upper_wall'],
              'exact ranks',sum(v['exact'] for vs in Ranks.values() for v in vs),'/16',
              'prefix checks',a['independent_prefix_checks'],'indeterminate',a['indeterminate_prefix_checks'],flush=True)
    row['counterfactual']={}
    for W in (2**20,2**21,2**22):
        rr={z[0]:[residual(v,W,z) for v in Ranks[z[0]]] for z in SPECS}
        row['counterfactual'][str(W)]=dict(lower=min(min(v['lower_divisor'] for v in vs) for vs in rr.values()),upper=min(min(v['upper_multiple'] for v in vs) for vs in rr.values()))
    out.append(row)
(P/'audit.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
print('PASS no witness/cap mismatch; indeterminate rank bounds retained explicitly',flush=True)
