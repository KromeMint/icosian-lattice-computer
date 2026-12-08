"""Complete the W=4096,L=1024 sweep on remaining matched failures."""
from pathlib import Path
import json,time
from coupled import run
from independent_coupled import verify
from copy import deepcopy
rows=json.loads(Path('failed_replay.json').read_text())
prior=json.loads(Path('wide_target.json').read_text())
out=[prior]
for x in rows:
 if x['result']['status']!='UNRESOLVED' or x['N']==prior['N']:continue
 n=x['N'];t=time.perf_counter();r=run(n,fold_budget=(4096,1024));seconds=time.perf_counter()-t
 assert r['status'] in ('PRIME','UNRESOLVED')
 if r['status']=='PRIME':
  assert verify(r['certificate'])
  c=deepcopy(r['certificate']);c['groups'][0]+=1;assert not verify(c)
 out.append(dict(N=n,bits=x['bits'],result=r,seconds=seconds))
 print(x['bits'],str(n)[:10],r['status'],round(seconds,4),'folds',[(f['N'].bit_length(),f['status'],f['factor'].bit_length() if f['factor'] else None) for f in r['folds']],flush=True)
 Path('wide_sweep.json').write_text(json.dumps(out,separators=(',',':')))
