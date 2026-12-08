"""Replay wide prime and curve certificates independently of the interval search.
Default: verify from stored certificates. --generate: construct auxiliary
prime proof trees from exact factorizations of n-1 (never used by solving engines).
"""
from pathlib import Path
from math import gcd,isqrt,lcm,prod
from random import Random
from functools import lru_cache
from collections import defaultdict
import json,sys
from iam_large_prime_field_stress_2026_12_08 import GF,GeneralCurve,jacobian_mul,certify

D=Path(__file__).resolve().parent
def rows(filename):
    p=D/filename
    return [json.loads(s) for s in p.read_text().splitlines()] if p.exists() else []
counts=rows('large_prime_field_counts.jsonl')+rows('large_prime_field_counts_extended.jsonl')+rows('large_prime_field_counts_80.jsonl')
stress=rows('large_prime_field_stress.jsonl')
# The direct benchmark logs may be present alongside the public proof or
# in the local private experiment directory.
def find_rows(filename):
    return rows(filename) or rows('prime_relation/'+filename)
direct=find_rows('hard_prime_directions.jsonl')+find_rows('nonsmooth_124.jsonl')
negative=find_rows('prime_negative_controls.jsonl')
wider_audits=find_rows('wider_direction_audit.jsonl')
wider=find_rows('wider_direction_fresh.jsonl')
reverse=find_rows('wider_direction_reverse_126.jsonl')
posthoc=find_rows('wider_direction_posthoc_126.jsonl')
needed=set()
for row in counts:
    if row['event']!='curve_order':continue
    needed.update(map(int,row['order_factors']))
    for c in row['curve_certificate']+row['twist_certificate']:needed.update(map(int,c['factorization']))
for r in direct:
    if r.get('event')=='result' and r.get('status')=='FACTOR':needed.update([int(r['factor']),int(r['cofactor']),r['s']])
    if r.get('event')=='postcheck':
        needed.update(v for k,v in r.items() if k.startswith('largest_'))
for r in negative:needed.update([int(r['prime']),r['s']])
for r in wider_audits:
    if r.get('kind')=='square':needed.update([int(r['p']),r['s']])
for r in wider+reverse:
    if r.get('status')=='FACTOR':needed.update([int(r['factor']),int(r['cofactor']),r['s']])
for r in posthoc:needed.update([int(r['factor']),int(r['cofactor']),r['s']])
for name in ('dual_fib_phase_inverse.jsonl','dual_fib_phase_inverse_all.jsonl'):
    for r in rows(name):
        for f in r['rows']:
            needed.update(map(int,f['base_order_factors']));needed.update(map(int,f['period_factors']))
path=D/'large_prime_factor_certificates.json'
if '--generate' in sys.argv:
    from sympy import factorint,isprime
    db={}
    def make(p):
        if p in db:return
        assert isprime(p)
        if p<1<<22:
            assert all(p%d for d in range(2,isqrt(p)+1))
            db[p]={'trial':True};return
        f=factorint(p-1)
        assert prod(r**e for r,e in f.items())==p-1
        w={}
        for q,e in f.items():
            make(q)
            a=next(a for a in range(2,10000) if pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1)
            w[q]=[e,a]
        db[p]={'factors':w}
    for p in sorted(needed):make(p)
    path.write_text(json.dumps(db,sort_keys=True,indent=2)+'\n')
db={int(k):v for k,v in json.loads(path.read_text()).items()}
@lru_cache(None)
def prime(p):
    c=db[p]
    if c.get('trial'):return p>=2 and all(p%d for d in range(2,isqrt(p)+1))
    f={int(q):v for q,v in c['factors'].items()}
    return prod(q**e for q,(e,a) in f.items())==p-1 and all(
        1<q<p and prime(q) and e>=1 and pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1
        for q,(e,a) in f.items())
for p in db:assert prime(p)
assert needed<=db.keys()

def order_factors(n,f):
    f={int(k):v for k,v in f.items()}
    assert prod(k**v for k,v in f.items())==n and all(prime(k) for k in f)
    return f

def verify_point(E,P,r,fs):
    f=order_factors(r,fs);assert E.on(P) and jacobian_mul(E,r,P) is None
    assert all(jacobian_mul(E,r//q,P) is not None for q in f)
    return f

def curve_cert(E,N,C):
    q=E.F.q;h=isqrt(4*q);L=q+1-h;U=q+1+h;m=1
    for c in C:
        r=c['order'];P=tuple(c['point']);verify_point(E,P,r,c['factorization'])
        m=lcm(m,r)
    assert (L+m-1)//m==U//m==N//m and N%m==0 and L<=N<=U
    return m

pfields={}
for r in counts+stress:
    if r['event']=='prime_certificate':
        c=r['certificate'];assert certify(c) and c['p'].bit_length()==r['bits']
        pfields[c['p']]=r['kind']
ncurve=nt=phase_ticks=0;dual=defaultdict(list);seed_rng=Random(73081226)
for r in counts:
    if r['event']!='curve_order':continue
    p=r['p'];assert p in pfields and pfields[p]==r['kind']
    F=GF(p,r['root']);assert F.q==r['q']
    if r['root'] is not None:assert (F.phi**2-F.phi-1)%p==0
    else:assert pow(5,(p-1)//2,p)==p-1
    E=GeneralCurve(F,F.phi);assert E.disc()!=0
    N=r['N'];fac=order_factors(N,r['order_factors'])
    curve_cert(E,N,r['curve_certificate'])
    T=r['twist_non_square'];assert F.pow(T,(F.q-1)//2)==F.n(1)
    E2=GeneralCurve(F,F.m(E.A,F.m(T,T)),F.pow(T,3));assert E2.disc()!=0
    curve_cert(E2,r['twist_N'],r['twist_certificate'])
    assert N+r['twist_N']==2*(F.q+1);nt+=1;ncurve+=1
    P=(0,1);m=r['seed_order'];assert N%m==0
    fs={q:e for q,e in fac.items() if m%q==0}
    for q in fs:
        n=m;e=0
        while n%q==0:n//=q;e+=1
        fs[q]=e
    verify_point(E,P,m,fs)
    comps=[]
    for q,e in fs.items():
        u=q**e;c=m//u
        Q=jacobian_mul(E,c*pow(c,-1,u),P)
        verify_point(E,Q,u,{q:e})
        comps.append((u,Q))
    for k in [0,1,m-1]+[seed_rng.randrange(m) for _ in range(16)]:
        R=None
        for u,Q in comps:R=E.add(R,jacobian_mul(E,k%u,Q))
        assert R==jacobian_mul(E,k,P)
        phase_ticks+=1
    if r['kind']=='split':dual[p].append((E,m,fs))
    else:
        shadow=GeneralCurve(F,F.conj(F.phi))
        for c in r['curve_certificate']:
            P=tuple(F.conj(v) for v in c['point']);verify_point(shadow,P,c['order'],c['factorization'])
nperiod=0
for r in counts:
    if r['event']!='dual_period':continue
    d=dual[r['p']];assert len(d)==2
    T=r['joint_h30_period'];assert T==lcm(30,*[m for E,m,fs in d]) and T%30==0
    assert all(jacobian_mul(E,T,(0,1)) is None for E,m,fs in d)
    primes={2,3,5}|set(d[0][2])|set(d[1][2])
    for q in primes:
        assert T//q%30!=0 or any(jacobian_mul(E,T//q,(0,1)) is not None for E,m,fs in d)
    nperiod+=1
n_direct=0
for r in direct:
    if r.get('event')=='result' and r.get('status')=='FACTOR':
        p,q,s=int(r['factor']),int(r['cofactor']),r['s']
        assert p*q==int(r['N']) and prime(p) and prime(q) and prime(s);n_direct+=1
    if r.get('event')=='postcheck':
        p,q=int(r['p']),int(r['q'])
        for name,n in [('largest_p_minus_1',p-1),('largest_q_minus_1',q-1),('largest_p_plus_1',p+1),('largest_q_plus_1',q+1)]:
            d=r[name];assert prime(d) and n%d==0
for r in negative:
    p=int(r['prime']);N=int(r['N']);assert prime(p) and prime(r['s'])
    assert (r['kind']=='prime' and N==p and r['status']=='UNKNOWN' and int(r.get('returned',0))==0) or (r['kind']=='square' and N==p*p and r['status']=='FACTOR' and int(r.get('returned',p))==p)
print('PASS prime field recursive certificates',len(pfields),'auxiliary prime proofs',len(db))
print('PASS exact curve counts',ncurve,'independent twists',nt,'phase reconstruction ticks',phase_ticks,'minimal dual+h30 returns',nperiod)
print('PASS direct factors',n_direct,'prime/square controls',len(negative))

wide=D/'hard_256_math_certificate.json'
if wide.exists():
    c=json.loads(wide.read_text());N=int(c['N']);p,q=sorted((int(c['factor']),int(c['cofactor'])))
    assert N.bit_length()==256 and p*q==N and 100*q>=115*p and q<2*p
    for x,P,T in zip((p,q),c['prime_certificates'],c['plus1_certificates']):
        assert P['p']==x and certify(P) and certify(T)
        assert P['q']['p'].bit_length()==69 and T['p'].bit_length()==46
        assert (x-1)%P['q']['p']==0 and (x+1)%T['p']==0
    X,Y,g=map(int,c['witness'])
    assert (X*X-Y*Y)%N==0 and g in (p,q) and g in (gcd(X-Y,N),gcd(X+Y,N))
    print('PASS certified 256-bit wide relation witness, four nonsmooth neighbors')

n_wide=0
for r in wider+reverse:
    if r.get('status')=='FACTOR':
        p,q=int(r['factor']),int(r['cofactor'])
        assert p*q==int(r['N']) and prime(p) and prime(q) and prime(r['s'])
        n_wide+=1
n_square=0
for r in wider_audits:
    if r.get('kind')=='square':
        p=int(r['p']);assert prime(p) and prime(r['s']) and p*p==int(r['N']) and r['output'].split()[:2]==['FACTOR',str(p)]
        n_square+=1
print('PASS widened exact products',n_wide,'prime squares',n_square)

for r in posthoc:
    p,q,s=int(r['factor']),int(r['cofactor']),r['s'];x,y=r['x'],r['y'];N=p*q
    assert N==int(r['N']) and prime(p) and prime(q) and prime(s)
    assert (x-y)**2+16*(x+y)**2==r['metric']<=(924*s+99)//100
    # Orientation may exchange the two recovered factors.
    assert any((a*y+b*x)%s==0 and (a*y-b*x)**2+4*N*x*y==(a*y+b*x)**2 for a,b in [(p,q),(q,p)])
    assert r['kind']=='posthoc_known_direction_not_blind'
print('PASS posthoc known-direction witnesses (not blind factors)',len(posthoc))
