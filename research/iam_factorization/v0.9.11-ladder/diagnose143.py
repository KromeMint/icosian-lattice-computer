"""Separate post-run diagnostic using already disclosed factors.
Does not enter the factorization solver or modify its policy."""
from pathlib import Path
import sys,json,math,functools
import sympy as sp
P=Path(__file__).resolve().parent
A=P.parent/'iam-factorization-v0_9_10-lift'
if not A.exists():A=P.parent/'v0.9.10-lift'
sys.path.insert(0,str(A))
from cross_phase import pairs
from envelope import events_through,product
from twin_fold import Ring
from cached_lift import tp
from twin_geometry import trace
r=json.loads((P/'full143.json').read_text())
assert r['status'] in ('FACTOR','UNKNOWN')
w=json.loads((A/'witnesses.json').read_text())
truth=next(x for x in w['witnesses'] if x['id']=='rough144_0')
p,q=truth['p'],truth['q']
assert sp.isprime(p) and sp.isprime(q) and p*q==r['N']
WS=(2**16,2**18,2**20)
MS={W:product(l for _,l in events_through(W)) for W in WS}
@functools.lru_cache(None)
def factors(n):
    f=sp.factorint(n,limit=32768)
    assert math.prod(int(x)**int(y) for x,y in f.items())==n
    return [(int(x),int(y),bool(sp.isprime(x))) for x,y in f.items()]
@functools.lru_cache(None)
def rank(p,phi,s,D):
    R=Ring(p,(0,0))
    def val(a):return R.kred(a) if phi is None else ((a[0]+phi*a[1])%p,0)
    s,D=val(s),val(D);ss=R.km(s,s);Q=R.ka(ss,D)
    z=R.ks(ss,D);t=R.km(R.ka(z,z),R.kinv(Q))
    chi=int(sp.legendre_symbol((-D[0])%p,p)) if phi is not None else int(sp.legendre_symbol(R.knorm(D),p))
    U=(p if phi is not None else p*p)-chi
    assert tp(R,t,U)==(2,0)
    fs=factors(U);e=U
    for l,_,is_p in fs:
        while e%l==0 and tp(R,t,e//l)==(2,0):e//=l
    lo=1
    for l,_,is_p in fs:
        if is_p and e%l==0:
            assert tp(R,t,e//l)!=(2,0)
            v=e
            while v%l==0:lo*=l;v//=l
    assert tp(R,t,e)==(2,0) and e%lo==0
    return dict(lower=lo,upper=e,exact=(lo==e),order_bound=U,character=chi,certificate_primes=fs)
def contract(a,W):
    M=MS[W]
    return a['lower']//math.gcd(a['lower'],M),a['upper']//math.gcd(a['upper'],M)
rows=[]
for p0 in (p,q):
    roots=sp.sqrt_mod(5,p0,all_roots=True)
    phis=[((int(v)+1)*pow(2,-1,p0))%p0 for v in roots] if roots else [None]
    for phi in phis:
        for pair in pairs():
            a,b=[rank(p0,phi,*pair[k][:2]) for k in ('A','B')]
            row=dict(p=p0,phi=phi,pair=pair['id'],ranks=[a,b],widths={})
            for W in WS:
                ra,ua=contract(a,W);rb,ub=contract(b,W)
                gU=math.gcd(ua,ub)
                # r/gcd(r,s) divisible by ra/gcd(ra,ub). Analogous for s.
                ma=ra//math.gcd(ra,ub);mb=rb//math.gcd(rb,ua)
                L=math.lcm(ra,rb);U=math.lcm(ua,ub)
                row['widths'][str(W)]=dict(lower=[ra,rb],upper=[ua,ub],min_axis_divisibilities=[ma,mb],index_lower=L,index_upper=U,exact=(ra==ua and rb==ub),pigeonhole_width=math.isqrt(U))
            rows.append(row)
    print('audited',p0,'embeddings',len(phis),'rows',len(rows),flush=True)
(P/'diagnostic143.json').write_text(json.dumps(dict(N=r['N'],p=p,q=q,rows=rows),indent=2)+'\n')
for W in WS:
    for B in (16384,32768,65536,262144):
        z=[x['widths'][str(W)] for x in rows]
        poss=[x for x in z if max(x['min_axis_divisibilities'])<=B]
        guarantee=[x for x in poss if min(x['lower'])>B and (B+1)**2>x['index_upper']]
        print('envelope',W,'axis',B,'embedding pairs',len(z),'excluded',len(z)-len(poss),'guaranteed field relation',len(guarantee),'min remaining upper index',min((x['index_upper'] for x in poss),default=None),flush=True)
