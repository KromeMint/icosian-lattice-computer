import random,json,time
from pathlib import Path
from collections import Counter
from sympy import nextprime,isprime
from phase_proof import run
from independent_verify import verify
from copy import deepcopy
rng=random.Random(2026120813)
manifest=[]
for bits in (128,192,256):
 for i in range(6):
  n=int(nextprime(rng.getrandbits(bits-1)|(1<<(bits-1))))
  p=int(nextprime(rng.getrandbits(bits//2-1)|(1<<(bits//2-1))))
  q=int(nextprime(rng.getrandbits(bits//2-1)|(1<<(bits//2-1))))
  manifest.extend([dict(bits=bits,N=n,truth=True),dict(bits=bits,N=p*q,truth=False)])
Path('fresh_manifest.json').write_text(json.dumps(manifest,indent=2))
out=[]
for x in manifest:
 n=x['N'];start=time.perf_counter();r=run(n,fold_budget=(1024,256))
 assert r['status']=='UNRESOLVED' or (r['status']=='PRIME')==x['truth']
 if r['status']=='PRIME':
  assert verify(r['certificate'])
  bad=deepcopy(r['certificate']);bad['exclusion']['tested']+=1;assert not verify(bad)
 if r['status']=='FACTOR':assert n%r['factor']==0 and 1<r['factor']<n
 out.append(x|dict(result=r,seconds=time.perf_counter()-start))
 if len(out)%12==0:
  print(x['bits'],Counter((y['truth'],y['result']['status']) for y in out[-12:]),'total s',round(sum(y['seconds'] for y in out[-12:]),2),flush=True)
  Path('fresh_results.json').write_text(json.dumps(out,indent=2))
print('ALL FRESH VALID',len(out),flush=True)
