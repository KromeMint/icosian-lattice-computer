"""Post-run independent audit. Invoked only after all benchmark cases stop."""
import json,hashlib
from pathlib import Path
from math import gcd,isqrt
import sympy as sp
from golden import fib_pair
from generate_manifest import canonical,generate
p=Path(__file__).resolve().parent
pub=json.loads((p/'blind_inputs.json').read_text())
truth=json.loads((p/'witnesses.json').read_text())
assert hashlib.sha256(canonical(truth)).hexdigest()==pub['commitment']
assert generate(truth['seed'])==(pub,truth)
print('PASS committed manifest digest and deterministic seed reproduction')
def rank(prime):
    if prime==5:return 5
    if prime==2:return 3
    R=prime-(1 if prime%5 in (1,4) else -1)
    for d in sp.factorint(R):
        d=int(d)
        while R%d==0 and fib_pair(R//d,prime)[0]==0:R//=d
    assert fib_pair(R,prime)[0]==0
    assert all(fib_pair(R//int(d),prime)[0]!=0 for d in sp.factorint(R))
    return R
out=[]
for c,w in zip(pub['samples'],truth['witnesses']):
    assert c['id']==w['id']
    p1,p2=w['p'],w['q'];N=c['N']
    assert p1*p2==N and sp.isprime(p1) and sp.isprime(p2) and p1!=p2
    assert all(x.bit_length()==c['factor_bits'] for x in (p1,p2))
    assert w['quantities']==[p1-1,p1+1,p2-1,p2+1,p2-p1]
    rough=[]
    for x,fac in zip(w['quantities'],w['factorizations']):
        prod=1
        for a,b in fac:
            assert sp.isprime(a);prod*=a**b
        assert prod==x
        rough.append(max(a for a,b in fac))
    assert min(rough)>c['threshold']
    rs=[rank(p1),rank(p2)];L=min(rs)
    raw=json.loads((p/(c['id']+'.json')).read_text())
    z=raw.get('result')
    if z:
        assert z['examined_prefix']<=L-1
        if z['status']=='FACTOR':
            assert sorted((z['factor'],z['cofactor']))==[p1,p2]
            assert z['examined_prefix']==L-1
            if 'witness_gap' in z:
                assert z['witness_gap']==L
                assert gcd(fib_pair(L,N)[0],N)==z['factor']
        elif z['status']=='UNKNOWN_GAP_BUDGET':
            assert z['examined_prefix']==c['max_gaps']<L
        else:assert z['status'] in ('UNKNOWN_FAMILY_BUDGET',)
    row=dict(id=c['id'],bits=N.bit_length(),N=N,p=p1,q=p2,largest_prime_factors=rough,
             rank_p=rs[0],rank_q=rs[1],first_rank=L,full_bound=isqrt(N)+1,
             status=z['status'] if z else raw['status'],peak_kib=raw['peak_kib'],wall_s=raw['wall_s'])
    out.append(row)
    print('PASS',row)
(p/'post_run_audit.json').write_text(json.dumps(out,indent=2)+'\n')
