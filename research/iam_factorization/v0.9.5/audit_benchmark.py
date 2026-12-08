"""Independent post-run rank/seed audit of same-input envelope retests."""
import json,hashlib
from pathlib import Path
from math import gcd
import sympy as sp
from golden import fib_pair,epsilon
from envelope import product,digest
p=Path(__file__).resolve().parent
def load(name):return json.loads((p/(name+'.json')).read_text())
pub=load('blind_inputs');truth=load('witnesses')
assert hashlib.sha256(json.dumps(truth,sort_keys=True,separators=(',',':')).encode()).hexdigest()==pub['commitment']
print('PASS shared witness commitment')
def rank(prime):
    r=prime-epsilon(prime)
    for q in sp.factorint(r):
        q=int(q)
        while r%q==0 and fib_pair(r//q,prime)[0]==0:r//=q
    assert fib_pair(r,prime)[0]==0
    assert all(fib_pair(r//int(q),prime)[0]!=0 for q in sp.factorint(r))
    return r
def residual(factors,W):
    d=1
    for q,e in factors.items():
        q=int(q);a=0;power=q
        while power<=W:power*=q;a+=1
        d*=q**max(0,e-a)
    return d
def exponent(W):
    powers=[]
    for q in sp.primerange(2,W+1):
        q=int(q);v=q
        while v*q<=W:v*=q
        powers.append(v)
    return product(powers)
rows=[]
for c,w in zip(pub['samples'],truth['witnesses']):
    N=c['N'];p1,p2=w['p'],w['q'];assert N==p1*p2 and sp.isprime(p1) and sp.isprime(p2)
    rs=[rank(p1),rank(p2)];fs=[sp.factorint(r) for r in rs];ks=[(a-epsilon(a))//r for a,r in zip((p1,p2),rs)]
    rough=[max(a for a,b in f) for f in w['factorizations']]
    assert min(rough)>c['threshold']
    raw=load(c['id']);z=raw.get('result');srows=[]
    if z:
        for s in z['stages']:
            W=s['period_envelope']
            ds=[residual(f,W) for f in fs]
            want=(p1 if ds[0]==1 else 1)*(p2 if ds[1]==1 else 1)
            assert s['seed_gcd']==want
            srows.append(dict(cycle=s['cycle'],width=W,lifted_ranks=ds,lifted_Ks=[k*r//d for k,r,d in zip(ks,rs,ds)],seed_gcd=want))
        s=z['stages'][-1];W=s['period_envelope'];m=exponent(W);L=min(srows[-1]['lifted_ranks'])
        assert m.bit_length()==s['m_bits'] and digest(m)==s['m_digest']
        assert s['examined_prefix']<L
        if z['status']=='FACTOR':
            assert sorted((z['factor'],z['cofactor']))==[p1,p2]
            assert z['lifted_gap']==L
            assert s['examined_prefix']==L-1
            if 'witness' in z:assert gcd(fib_pair(m*z['witness']['extra_index'],N)[0],N)==z['factor']
            if 'witness_index_hex' in z:assert gcd(fib_pair(int(z['witness_index_hex'],16),N)[0],N)==z['factor']
        elif z['status']=='UNKNOWN_LIFT_BUDGET':
            assert s['examined_prefix']==c['max_gaps']<L
        else:assert z['status']=='UNKNOWN_FAMILY_BUDGET'
    row=dict(id=c['id'],N=N,bits=N.bit_length(),p=p1,q=p2,original_ranks=rs,original_Ks=ks,
        rank_factorizations=[[[int(q),int(e)] for q,e in f.items()] for f in fs],
        largest_prime_factors=rough,status=z['status'] if z else raw['status'],stages=srows,
        wall_s=raw['wall_s'],peak_kib=raw['peak_kib'])
    rows.append(row)
    print('PASS',c['id'],row['status'],srows,flush=True)
(p/'post_run_audit.json').write_text(json.dumps(rows,indent=2)+'\n')
