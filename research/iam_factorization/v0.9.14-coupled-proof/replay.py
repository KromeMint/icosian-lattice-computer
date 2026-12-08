import json,time,math
from pathlib import Path
from collections import Counter
from coupled import run
from independent_coupled import verify
from copy import deepcopy
a=json.loads(Path('../v0.9.13-phase-proof/fresh_results.json').read_text())
out=[]
for x in a:
 if not x['truth'] or x['result']['status']!='UNRESOLVED':continue
 n=x['N'];start=time.perf_counter();r=run(n,fold_budget=(1024,256))
 assert r['status'] in ('PRIME','UNRESOLVED')
 if r['status']=='PRIME':
  assert verify(r['certificate'])
  bad=deepcopy(r['certificate']);bad['groups'][0]+=1;assert not verify(bad)
 old=x['result'];oldM=math.prod(q**e for q,e in old['witnessed_powers'])
 gs=r['certificate']['groups'] if r['status']=='PRIME' else r['groups']
 print('root',x['bits'],n,'oldMbits',oldM.bit_length(),'newMbits',math.prod(gs).bit_length(),'groups',len(gs),'out',r['status'],'s',round(time.perf_counter()-start,3),flush=True)
 out.append(dict(bits=x['bits'],N=n,result=r,seconds=time.perf_counter()-start))
 Path('failed_replay.json').write_text(json.dumps(out,separators=(',',':')))
