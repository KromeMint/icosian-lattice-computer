"""Verify commitment, sample regeneration, exact ranks, folds and recovery."""
import json,hashlib,collections,math
from pathlib import Path
from sympy import factorint,isprime,legendre_symbol
from golden import fib_pair,epsilon
from geometry import arms
from sweep_generate import canonical,generate
P=Path(__file__).resolve().parent
def load(name):return json.loads((P/(name+'.json')).read_text())
def power(n,s,D,j):
    a,b=1,0
    for bit in bin(j)[2:]:
        a,b=(a*a-D*b*b)%n,2*a*b%n
        if bit=='1':a,b=(s*a-D*b)%n,(a+s*b)%n
    return b
def rank(p,bound,check):
    r=bound
    for q in factorint(bound):
        q=int(q)
        while r%q==0 and check(r//q)==0:r//=q
    assert check(r)==0
    assert all(check(r//int(q))!=0 for q in factorint(r))
    return r
pub=load('sweep_inputs');truth=load('sweep_witnesses')
assert hashlib.sha256(canonical(truth)).hexdigest()==pub['commitment']
assert generate(truth['seed'])==(pub,truth)
M=math.lcm(*range(1,pub['lift_width']+1))
def residual(r):return r//math.gcd(r,M)
G,S,T=[load('sweep_'+x) for x in ('geometry','scalar_single','scalar_total')]
out=[]
for c,w,g,s,t in zip(pub['samples'],truth['witnesses'],G,S,T):
    p,q=w['p'],w['q'];N=c['N'];assert p*q==N and p!=q and isprime(p) and isprime(q)
    assert p.bit_length()==q.bit_length()==24
    assert min(w['largest_prime_factors'])>pub['threshold']
    assert all(r['N']==N and r['id']==c['id'] for r in (g,s,t))
    for r in (g,s,t):
        if r['status']=='FACTOR':assert sorted([r['factor'],r['cofactor']])==[p,q]
    gr=[rank(v,v-epsilon(v),lambda k:fib_pair(k,v)[0]) for v in (p,q)]
    gd=list(map(residual,gr));gl=min(gd)
    for r,cap in ((s,pub['per_arm_cap']),(t,pub['scalar_total_cap'])):
        f=r['stage']['result'];assert r['stage']['period_envelope']==pub['lift_width']
        if r['status']=='FACTOR':
            assert r['method']=='partial_lifted_overlap' and r['gap']==gl
            assert math.gcd(fib_pair(M*gl,N)[0],N)==r['factor']
            assert f['prefix']==gl-1
        else:
            assert r['status']=='UNKNOWN_LIFT_BUDGET' and f['prefix']==cap<gl
    planes={}
    for a,D in arms():
        signs=[int(legendre_symbol(-D,v)) for v in (p,q)]
        rr=[rank(v,v-e,lambda k:power(v,a,D,k)) for v,e in zip((p,q),signs)]
        dd=list(map(residual,rr));planes[str(D)]={'signs':signs,'ranks':rr,'residuals':dd}
    for a in g['arms']:
        D=a['D'];dd=planes[str(D)]['residuals'];L=min(dd)
        assert a['seed_gcd']==1
        if a['prefix'] is not None:
            if a['status']=='NO_COLLISION':assert a['prefix']==pub['per_arm_cap']<L
            else:assert a['gap']==L and a['prefix']==L-1
    if g['status']=='FACTOR':
        a,D=g['plane'];j=g['gap'];assert j==min(planes[str(D)]['residuals'])
        assert math.gcd(power(N,a,D,M*j),N)==g['factor']
    else:assert g['status']=='UNKNOWN_GEOMETRY_BUDGET' and all(a['status']=='NO_COLLISION' for a in g['arms'])
    out.append(dict(id=c['id'],N=N,p=p,q=q,golden_ranks=gr,golden_residuals=gd,planes=planes,geometry=g['status'],scalar_single=s['status'],scalar_total=t['status']))
assert len(out)==100
print('PASS 100 inputs regenerated; exact ranks, factors, first collisions and no-collision prefixes verified')
for k in ('scalar_single','scalar_total'):
    print(k,dict(collections.Counter((r['geometry'],r[k]) for r in out)))
for k in ('geometry','scalar_single','scalar_total'):
    print(k,sum(r[k]=='FACTOR' for r in out))
examples=[r for r in out if r['geometry']=='FACTOR' and r['scalar_total']!='FACTOR']
print('geometry-only example:',json.dumps(examples[0]))
print('union with total-cap scalar:',sum(r['geometry']=='FACTOR' or r['scalar_total']=='FACTOR' for r in out))
(P/'sweep_audit.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
