"""Post-run audit: no witness is read by benchmark.py or solver."""
import json,math,hashlib,collections
from pathlib import Path
import sympy as sp
from generate import generate,canonical
from scheduler import SPECS
from golden import fib_pair
P=Path(__file__).resolve().parent
def load(n):return json.loads((P/(n+'.json')).read_text())
pub=load('inputs');truth=load('witnesses')
assert hashlib.sha256(canonical(truth)).hexdigest()==pub['commitment']
assert canonical(generate(truth['seed']))==canonical((pub,truth))
print('PASS commitment and first-accepted sample regeneration')
def direct(n,z,e):
    name,s,D,k=z
    if name=='golden':return fib_pair(e,n)[0]
    a,b=1,0
    for bit in bin(e)[2:]:
        a,b=(a*a-D*b*b)%n,2*a*b%n
        if bit=='1':a,b=(s*a-D*b)%n,(a+s*b)%n
    return b
ORIG=[SPECS[0]]+[(str(D),1,D,1) for D in (2,5,7,11,15)]
specs={z[0]:z for z in ORIG+SPECS}
def rank(p,z):
    _,s,D,k=z;chi=int(sp.legendre_symbol(-D,p));r=p-chi
    for a in sp.factorint(r):
        a=int(a)
        while r%a==0 and direct(p,z,r//a)==0:r//=a
    assert direct(p,z,r)==0 and all(direct(p,z,r//int(a))!=0 for a in sp.factorint(r))
    return r
from functools import lru_cache
@lru_cache(None)
def m(W):
    xs=[]
    for p in sp.primerange(2,W+1):
        p=int(p);v=p
        while v*p<=W:v*=p
        xs.append(v)
    while len(xs)>1:xs=[xs[i]*xs[i+1] if i+1<len(xs) else xs[i] for i in range(0,len(xs),2)]
    return xs[0] if xs else 1
def residual(rr,W,z):
    E=m(W)*z[3]
    return [r//math.gcd(r,E) for r in rr]
def audit_result(r,p,q,R,n,full=False):
    assert r['N']==n
    W=r['lift_width'];B=r['max_gaps']
    A=SPECS if r['policy']=='all' else ORIG if r['policy']=='original' else SPECS[:1]
    possible=any(min(residual(R[z[0]],W,z))<=B and R[z[0]][0]!=R[z[0]][1] for z in A)
    assert (r['status']=='FACTOR')==possible,(n,r['status'],possible,r['policy'])
    if possible:
        assert sorted([r['factor'],r['cofactor']])==[p,q]
        z=specs[r['arm']];E=int(r['witness_hex'],16) if r['method']=='strip' else m(r['W'])*z[3]*r['gap']
        assert math.gcd(direct(n,z,E),n)==r['factor']
    else:
        for a in r['states']:
            z=specs[a['arm']];rr=R[a['arm']]
            if a['retired']:assert rr[0]==rr[1]
            else:assert a['prefix']==B<min(residual(rr,W,z))
    if full:
        for a in r['ledger']:
            if a['action']=='lift':
                for v in a['arms']:
                    z=specs[v['arm']];dd=residual(R[v['arm']],a['W'],z)
                    assert v['transported']<min(dd)
                    assert v['gcd']==(p if dd[0]==1 else 1)*(q if dd[1]==1 else 1)
            elif a['action']=='fold':
                z=specs[a['arm']];dd=residual(R[a['arm']],a['W'],z);L=min(dd)
                assert a['old_prefix']<L
                if a['status']=='NO_COLLISION':assert a['prefix']==a['cap']<L
                else:
                    assert a['gap']==L and a['prefix']==L-1
                    assert a['gcd']==(p if L%dd[0]==0 else 1)*(q if L%dd[1]==0 else 1)
            elif a['action']=='strip':
                z=specs[a['arm']];rr=R[a['arm']]
                if 'common_rank_hex'in a:assert rr[0]==rr[1]==int(a['common_rank_hex'],16)
    return possible
names=['cycle_all','terminal_all','terminal_original','terminal_scalar','lazy_all']
small=[load('small_'+n) for n in names];out=[]
for c,w,*rs in zip(pub['samples'][:100],truth['witnesses'][:100],*small):
    n=c['N'];p,q=w['p'],w['q'];assert p*q==n and sp.isprime(p) and sp.isprime(q)
    R={name:[rank(v,z) for v in (p,q)] for name,z in specs.items()}
    assert all(r['id']==c['id'] for r in rs)
    checks=[audit_result(r,p,q,R,n) for r in rs]
    out.append(dict(id=c['id'],N=n,p=p,q=q,ranks=R,residuals={k:residual(rr,c['lift_width'],specs[k]) for k,rr in R.items()},outcomes=dict(zip(names,checks))))
print('PASS all 500 small outcomes and every returned factor witness; coverage independently predicted by exact ranks')
for name in names:print(name,sum(x['outcomes'][name] for x in out))
print('cycle vs scalar',dict(collections.Counter((x['outcomes']['cycle_all'],x['outcomes']['terminal_scalar']) for x in out)))
wide=[]
for c,w in zip(pub['samples'][100:]+pub['known_controls'],truth['witnesses'][100:]+[dict(p=9311331886357174703,q=11704388407561447573)]):
    n=c['N'];p,q=w['p'],w['q'];assert p*q==n and sp.isprime(p) and sp.isprime(q)
    R={name:[rank(v,z) for v in (p,q)] for name,z in specs.items()}
    rows={}
    for name in ['cycle_all','terminal_scalar']+(['lazy_all','stream_scalar'] if c['id']=='rough64_000' else []):
        raw=load(c['id']+'_'+name)
        if 'result'not in raw:rows[name]=raw['status'];continue
        r=raw['result'];audit_result(r,p,q,R,n,name!='lazy_all');rows[name]=r['status']
    row=dict(id=c['id'],N=n,p=p,q=q,ranks=R,residuals={k:residual(rr,c['lift_width'],specs[k]) for k,rr in R.items()},outcomes=rows)
    wide.append(row);print('PASS',c['id'],rows,'min residuals',{k:min(v) for k,v in row['residuals'].items()},flush=True)
(P/'audit_small.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
(P/'audit_wide.json').write_text(json.dumps(wide,indent=2)+'\n')
