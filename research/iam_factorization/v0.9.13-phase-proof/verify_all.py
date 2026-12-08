from phase_proof import run
from independent_verify import verify
from math import isqrt
from collections import Counter
from copy import deepcopy
from pathlib import Path
import json
def check(r,truth):
    assert r['status']=='UNRESOLVED' or (r['status']=='PRIME')==truth
    if r['status']=='PRIME':
        assert verify(r['certificate'])
        if r['certificate']['kind']=='phase_crt':
            bad=deepcopy(r['certificate']);bad['exclusion']['modulus']+=1
            assert not verify(bad)
    if r['status']=='FACTOR':assert 1<r['factor']<r['N'] and r['N']%r['factor']==0
counts=Counter()
for n in range(2,10001):
    truth=all(n%d for d in range(2,isqrt(n)+1))
    r=run(n,recursive=False);check(r,truth);counts[truth,r['status']]+=1
print('EXHAUSTIVE',counts)
for file,tag in [('results.json','crt'),('results.json','recursive'),('fold_results.json',None),('fresh_results.json',None)]:
    rows=json.loads(Path(file).read_text());ok=0
    for x in rows:
        r=x[tag]['result'] if tag else x['result'];check(r,x.get('truth',True))
        ok+=r['status']=='PRIME'
    print(file,tag,'valid prime certificates',ok)
