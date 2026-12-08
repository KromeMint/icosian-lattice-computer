"""Post-run audit only; no witness file is read by the factor engine."""
import json,hashlib
from pathlib import Path
from math import gcd,isqrt
import sympy as sp
from golden import fib_pair,epsilon
from lift_atlas import scale
from generate_manifest import canonical,generate
p=Path(__file__).resolve().parent
def load(name):return json.loads((p/(name+'.json')).read_text())
pub=load('blind_inputs');truth=load('witnesses')
assert hashlib.sha256(canonical(truth)).hexdigest()==pub['commitment']
assert generate(truth['seed'])==(pub,truth)
print('PASS committed manifest digest and deterministic seed reproduction')
def rank(prime):
    R=prime-epsilon(prime)
    for d in sp.factorint(R):
        d=int(d)
        while R%d==0 and fib_pair(R//d,prime)[0]==0:R//=d
    assert fib_pair(R,prime)[0]==0
    assert all(fib_pair(R//int(d),prime)[0]!=0 for d in sp.factorint(R))
    return R
out=[]
def audit(c,p1,p2,rough):
    N=c['N'];assert p1*p2==N and sp.isprime(p1) and sp.isprime(p2)
    m,_=scale(c['lift']);rs=[rank(p1),rank(p2)]
    cs=[gcd(r,m) for r in rs];ds=[r//g for r,g in zip(rs,cs)]
    Ks=[(p1-epsilon(p1))//rs[0],(p2-epsilon(p2))//rs[1]]
    L=min(ds)
    raw=load(c['id']);z=raw.get('result')
    if z:
        assert z['m']==m and z['examined_lifted_prefix']<=L-1
        if z['status']=='FACTOR':
            assert sorted((z['factor'],z['cofactor']))==[p1,p2]
            assert z['lifted_gap']==L and z['examined_lifted_prefix']==L-1
            if 'witness_gap' in z:assert gcd(fib_pair(z['witness_gap'],N)[0],N)==z['factor']
        elif z['status']=='UNKNOWN_GAP_BUDGET':
            assert z['examined_lifted_prefix']==c['max_gaps']<L
        else:assert z['status']=='UNKNOWN_FAMILY_BUDGET'
    row=dict(id=c['id'],bits=N.bit_length(),N=N,p=p1,q=p2,largest_prime_factors=rough,
             rank=rs,original_orbit_count=Ks,shared_rank_divisor=cs,lifted_rank=ds,
             lifted_orbit_count=[k*g for k,g in zip(Ks,cs)],original_first_rank=min(rs),
             first_lifted_rank=L,status=z['status'] if z else raw['status'],
             peak_kib=raw['peak_kib'],wall_s=raw['wall_s'])
    out.append(row);print('PASS',row)
audit(pub['known_controls'][0],685247227846897,797401948902469,None)
for c,w in zip(pub['samples'],truth['witnesses']):
    assert c['id']==w['id'];p1,p2=w['p'],w['q']
    assert p1!=p2 and all(x.bit_length()==c['factor_bits'] for x in (p1,p2))
    assert w['quantities']==[p1-1,p1+1,p2-1,p2+1,p2-p1]
    rough=[]
    for x,fac in zip(w['quantities'],w['factorizations']):
        prod=1
        for a,b in fac:assert sp.isprime(a);prod*=a**b
        assert prod==x
        rough.append(max(a for a,b in fac))
    assert min(rough)>c['threshold']
    audit(c,p1,p2,rough)
(p/'post_run_audit.json').write_text(json.dumps(out,indent=2)+'\n')
