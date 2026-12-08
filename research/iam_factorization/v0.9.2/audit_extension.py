"""Post-run check of expanded 99-bit coverage and 79-bit control."""
import json
from math import gcd
from golden import fib_pair
from pathlib import Path
def load(name):return json.loads(Path(name+'.json').read_text())
c=load('extension_input');r=load('rough_50x50_extended')
truth=load('post_run_audit')[-1];L=truth['first_rank'];N=c['N']
assert N==truth['N']
if 'result' in r:
    z=r['result']
    assert z['examined_prefix']<=L-1
    if z['status']=='UNKNOWN_GAP_BUDGET':
        assert z['examined_prefix']==c['max_gaps']<L
    elif z['status']=='FACTOR':
        assert sorted((z['factor'],z['cofactor']))==sorted((truth['p'],truth['q']))
        assert z['witness_gap']==L
        assert gcd(fib_pair(L,N)[0],N)==z['factor']
    else:raise AssertionError(z)
print('PASS expanded 99-bit audit;',r.get('result',{}).get('status',r.get('status')))
z=load('known79_narrow')['result'];N=z['N']
assert z['status']=='FACTOR' and z['factor']*z['cofactor']==N
assert z['witness_gap']==289264429309
assert gcd(fib_pair(z['witness_gap'],N)[0],N)==z['factor']
assert z['tiles']==5 and z['examined_prefix']>4*z['width']**2
print('PASS exact known79 witness and coverage beyond four width-squared blocks')
