import json,time
from pathlib import Path
from collections import Counter
from coupled import run
from independent_coupled import verify
from math import isqrt
from copy import deepcopy
def check(n,truth,r):
 assert r['status']=='UNRESOLVED' or (r['status']=='PRIME')==truth
 if r['status']=='PRIME':
  assert verify(r['certificate'])
  if r['certificate']['kind']=='coupled_crt':
   bad=deepcopy(r['certificate']);bad['groups'][0]+=1;assert not verify(bad)
 if r['status']=='FACTOR':assert 1<r['factor']<n and n%r['factor']==0
counts=Counter()
for n in range(2,10001):
 truth=all(n%d for d in range(2,isqrt(n)+1))
 r=run(n,recursive=False);check(n,truth,r);counts[truth,r['status']]+=1
print('EXHAUSTIVE',counts,flush=True)
rows=json.loads(Path('../v0.9.13-phase-proof/fresh_results.json').read_text())
out=[]
for x in rows:
 n=x['N'];t=time.perf_counter();r=run(n,fold_budget=(1024,256));elapsed=time.perf_counter()-t
 check(n,x['truth'],r);out.append(dict(bits=x['bits'],N=n,truth=x['truth'],result=r,seconds=elapsed))
 if len(out)%12==0:
  print(x['bits'],Counter((y['truth'],y['result']['status']) for y in out[-12:]),'s',sum(y['seconds'] for y in out[-12:]),flush=True)
  Path('full_replay.json').write_text(json.dumps(out,separators=(',',':')))
