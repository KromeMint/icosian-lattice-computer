import random,json,time,sys
from collections import Counter
from sympy import nextprime,isprime
from prime_kernel import run as old
from phase_proof import run,verify_certificate
from pathlib import Path
rng=random.Random(20261208)
data=[]
for bits in (48,64,96,128,192,256):
 for i in range(12):
  n=int(nextprime(rng.getrandbits(bits-1)|(1<<(bits-1))))
  p=int(nextprime(rng.getrandbits(bits//2-1)|(1<<(bits//2-1))))
  q=int(nextprime(rng.getrandbits(bits//2-1)|(1<<(bits//2-1))))
  for truth,x in ((True,n),(False,p*q)):data.append((bits,truth,x))
out=[]
for bits,truth,n in data:
 row=dict(bits=bits,truth=truth,N=n)
 for name,fn in [('old',old),('crt',lambda x:run(x,recursive=False)),('recursive',run)]:
  a=time.perf_counter();r=fn(n);elapsed=time.perf_counter()-a
  assert r['status'] not in ('PRIME','FACTOR','COMPOSITE_WITNESS') or (r['status']=='PRIME')==truth,(name,n,r)
  if r['status']=='PRIME' and name!='old':assert verify_certificate(r['certificate'],cap=r['limits']['cap'],base_limit=r['limits']['base_limit'])
  if r['status']=='FACTOR':assert 1<r['factor']<n and n%r['factor']==0
  row[name]=dict(result=r,seconds=elapsed)
 out.append(row)
 if len(out)%24==0:
  print(bits,{name:dict(Counter(x[name]['result']['status'] for x in out[-24:] if x['truth'])) for name in ('old','crt','recursive')},'seconds',round(sum(x['recursive']['seconds'] for x in out[-24:]),2),flush=True)
  Path('results.json').write_text(json.dumps(out,indent=2))
print('ALL VALID:',len(out),flush=True)
