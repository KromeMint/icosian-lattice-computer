"""Focused continuation: closest remaining 256-bit root by certified modulus."""
from pathlib import Path
import json,time,math
from coupled import run
from independent_coupled import verify
rows=json.loads(Path('failed_replay.json').read_text())
x=max((r for r in rows if r['bits']==256 and r['result']['status']=='UNRESOLVED'), key=lambda r:math.prod(r['result']['groups']))
n=x['N'];print('target',n,'prior modulus bit length',math.prod(x['result']['groups']).bit_length(),flush=True)
t=time.perf_counter();r=run(n,fold_budget=(4096,1024));seconds=time.perf_counter()-t
if r['status']=='PRIME':assert verify(r['certificate'])
print(r['status'],'seconds',seconds,'folds',[(f['N'].bit_length(),f['status'],f['factor'].bit_length() if f['factor'] else None,f['seconds']) for f in r['folds']],flush=True)
Path('wide_target.json').write_text(json.dumps(dict(N=n,bits=256,result=r,seconds=seconds),separators=(',',':')))
