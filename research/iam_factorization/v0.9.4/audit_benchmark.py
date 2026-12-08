"""Post-run independent rank oracle and exact scale/carry audit."""
import json,hashlib,sys
from pathlib import Path
from math import gcd,isqrt
import sympy as sp
from golden import fib_pair,epsilon
from recursive_lift import carry_prefix,Atlas,plan
from generate_manifest import canonical,generate
if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
p=Path(__file__).resolve().parent
def load(name):return json.loads((p/(name+'.json')).read_text())
pub=load('blind_inputs');truth=load('witnesses');schedules=load('schedules')
assert hashlib.sha256(canonical(truth)).hexdigest()==pub['commitment']
assert generate(truth['seed'])==(pub,truth)
print('PASS precommitted seed and sample regeneration')
def rank(prime):
    r=prime-epsilon(prime)
    for a in sp.factorint(r):
        a=int(a)
        while r%a==0 and fib_pair(r//a,prime)[0]==0:r//=a
    assert fib_pair(r,prime)[0]==0
    assert all(fib_pair(r//int(a),prime)[0]!=0 for a in sp.factorint(r))
    return r
results=[]
def audit(c,p1,p2,rough):
    N=c['N'];assert p1*p2==N and sp.isprime(p1) and sp.isprime(p2)
    rs=[rank(p1),rank(p2)];ks=[(q-epsilon(q))//r for q,r in zip((p1,p2),rs)]
    raw=load(c['id']);z=raw.get('result')
    stages=[];ledger=[]
    if z:
        for s,t in zip(z['stages'],schedules[c['id']]):
            m=int(s['m_hex'],16);assert s['m_hex']==t['m_hex']
            assert s['carried_prefix']==min(s['budget'],carry_prefix(m,ledger))
            ds=[r//gcd(r,m) for r in rs];L=min(ds)
            assert s['examined_prefix']<L
            assert s['result']['prefix']==s['examined_prefix']
            if s['result']['status']=='NO_COLLISION':
                assert s['examined_prefix']==s['budget']<L
            else:
                assert s['lifted_gap']==L
                assert s['examined_prefix']==L-1
                assert gcd(fib_pair(m*L,N)[0],N)==s['result']['gcd']
            ledger.append((m,s['examined_prefix']))
            stages.append(dict(cycle=s['cycle'],atlas=s['atlas_count'],width=s['width'],planned_budget=s['budget'],
                               carry=s['carried_prefix'],examined=s['examined_prefix'],lifted_ranks=ds,
                               lifted_Ks=[k*gcd(r,m) for k,r in zip(ks,rs)],first_rank=L,
                               phase_s=s['atlas_s']+s['result']['seconds'],status=s['result']['status']))
        assert len(z['stages'])<=len(schedules[c['id']])
        if z['status']=='FACTOR':
            assert sorted((z['factor'],z['cofactor']))==[p1,p2]
            if 'witness_gap' in z:assert gcd(fib_pair(z['witness_gap'],N)[0],N)==z['factor']
        elif z['status']=='UNKNOWN_LIFT_BUDGET':
            assert len(stages)==len(schedules[c['id']])
            assert all(s['status']=='NO_COLLISION' for s in stages)
        else:assert z['status']=='UNKNOWN_FAMILY_BUDGET'
    row=dict(id=c['id'],bits=N.bit_length(),N=N,p=p1,q=p2,original_ranks=rs,original_Ks=ks,
             largest_prime_factors=rough,status=z['status'] if z else raw['status'],
             peak_kib=raw['peak_kib'],wall_s=raw['wall_s'],stages=stages)
    results.append(row)
    print('PASS',c['id'],row['status'],[(s['atlas'],s['first_rank'],s['examined']) for s in stages],flush=True)
audit(pub['known_controls'][0],39848737663631531,56158449353522177,None)
for c,w in zip(pub['samples'],truth['witnesses']):
    assert c['id']==w['id'];p1,p2=w['p'],w['q'];assert p1!=p2
    assert all(x.bit_length()==c['factor_bits'] for x in (p1,p2))
    assert w['quantities']==[p1-1,p1+1,p2-1,p2+1,p2-p1]
    rough=[]
    for x,fac in zip(w['quantities'],w['factorizations']):
        prod=1
        for a,b in fac:assert sp.isprime(a);prod*=a**b
        assert prod==x
        rough.append(max(a for a,b in fac))
    assert min(rough)>c['threshold']
    audit(c,p1,p2,rough)
(p/'post_run_audit.json').write_text(json.dumps(results,indent=2)+'\n')
