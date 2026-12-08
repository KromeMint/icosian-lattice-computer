"""Post-run independent plane ranks, witness GCD, and scalar comparison."""
import json,hashlib
from pathlib import Path
from math import gcd
import sympy as sp
from golden import fib_pair,epsilon
from plane_fold import Plane
from envelope import product
from geometry import arms
from generate_manifest import canonical,generate
p=Path(__file__).resolve().parent
def load(name):return json.loads((p/(name+'.json')).read_text())
pub=load('blind_inputs');truth=load('witnesses')
assert hashlib.sha256(canonical(truth)).hexdigest()==pub['commitment']
assert generate(truth['seed'])==(pub,truth)
print('PASS precommitted seed and sample regeneration')
def rank(p,s,D):
    R=Plane(p,D);e=int(sp.legendre_symbol(-D,p));r=p-e
    fs=sp.factorint(r)
    for q in fs:
        q=int(q)
        while r%q==0 and R.pow((s,1),r//q)[1]==0:r//=q
    assert R.pow((s,1),r)[1]==0
    assert all(R.pow((s,1),r//int(q))[1]!=0 for q in sp.factorint(r))
    return e,r
def golden_rank(p):
    r=p-epsilon(p)
    for q in sp.factorint(r):
        q=int(q)
        while r%q==0 and fib_pair(r//q,p)[0]==0:r//=q
    assert fib_pair(r,p)[0]==0
    assert all(fib_pair(r//int(q),p)[0]!=0 for q in sp.factorint(r))
    return r
def residual(r,W):
    d=1
    for q,e in sp.factorint(r).items():
        q=int(q);a=0;v=q
        while v<=W:a+=1;v*=q
        d*=q**max(0,e-a)
    return d

def exact_m(W):
    powers=[]
    for q in sp.primerange(2,W+1):
        q=int(q);v=q
        while v*q<=W:v*=q
        powers.append(v)
    return product(powers)
def direct_power(N,s,D,index):
    # Independent binary recurrence, no lifted-event code or fold.
    a,b=1,0
    for bit in bin(index)[2:]:
        a,b=(a*a-D*b*b)%N,(2*a*b)%N
        if bit=='1':a,b=(s*a-D*b)%N,(a+s*b)%N
    return a,b

out=[]
def audit(c,p1,p2,rough):
    N=c['N'];W=c['lift_width'];assert N==p1*p2 and sp.isprime(p1) and sp.isprime(p2)
    raw=load(c['id']);r=raw.get('result');rows=[]
    gr=[golden_rank(p1),golden_rank(p2)];gd=[residual(x,W) for x in gr]
    if r:
        for a in r['arms']:
            s,D=a['s'],a['D'];z=[rank(p,s,D) for p in (p1,p2)]
            ds=[residual(rr,W) for _,rr in z];L=min(ds)
            want=(p1 if ds[0]==1 else 1)*(p2 if ds[1]==1 else 1)
            assert a['seed_gcd']==want
            f=a.get('fold')
            if f:
                assert f['prefix']<L
                if f['status']=='NO_COLLISION':assert f['prefix']==c['max_gaps']<L
                else:assert f['gap']==L and f['prefix']==L-1
            rows.append(dict(s=s,D=D,signs=[e for e,rr in z],ranks=[rr for e,rr in z],residuals=ds,
                             min_residual=L,seed_gcd=want,fold=f))
        if r['status']=='FACTOR':
            assert sorted((r['factor'],r['cofactor']))==[p1,p2]
            s,D=r['plane'];j=r['lifted_gap'];m=exact_m(W)
            _,b=direct_power(N,s,D,m*j);assert gcd(b,N)==r['factor']
        else:assert r['status']=='UNKNOWN_GEOMETRY_BUDGET'
    row=dict(id=c['id'],N=N,bits=N.bit_length(),p=p1,q=p2,rough=rough,
             golden_ranks=gr,golden_residuals=gd,status=r['status'] if r else raw['status'],
             seconds=r['seconds'] if r else raw['wall_s'],peak_kib=raw['peak_kib'],planes=rows)
    out.append(row)
    print('PASS',row['id'],row['status'],'golden residuals',gd,'plane residuals',[(x['D'],x['residuals']) for x in rows],flush=True)
audit(pub['known_controls'][0],9311331886357174703,11704388407561447573,None)
for c,w in zip(pub['samples'],truth['witnesses']):
    p1,p2=w['p'],w['q'];assert p1!=p2 and w['quantities']==[p1-1,p1+1,p2-1,p2+1,p2-p1]
    assert all(x.bit_length()==c['factor_bits'] for x in (p1,p2))
    rough=[]
    for x,fac in zip(w['quantities'],w['factorizations']):
        prod=1
        for a,b in fac:assert sp.isprime(a);prod*=a**b
        assert prod==x;rough.append(max(a for a,b in fac))
    assert min(rough)>c['threshold']
    audit(c,p1,p2,rough)
raw=load('scalar_control');z=raw['result'];a=out[-1]
L=min(a['golden_residuals']);assert z['stages'][-1]['examined_prefix']<L
if z['status']=='FACTOR':
    assert sorted((z['factor'],z['cofactor']))==[a['p'],a['q']]
    assert z['lifted_gap']==L
    m=exact_m(pub['samples'][0]['lift_width'])
    assert gcd(fib_pair(m*z['witness']['extra_index'],a['N'])[0],a['N'])==z['factor']
else:assert z['status']=='UNKNOWN_LIFT_BUDGET' and z['stages'][-1]['examined_prefix']==pub['samples'][0]['max_gaps']<L
print('PASS matched scalar control',z['status'],L,flush=True)
(p/'post_run_audit.json').write_text(json.dumps(out,indent=2)+'\n')
