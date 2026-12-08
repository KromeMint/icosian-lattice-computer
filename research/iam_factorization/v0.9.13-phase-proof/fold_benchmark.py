import json,time
from pathlib import Path
from collections import Counter
from phase_proof import run,verify_certificate
rows=json.loads(Path('results.json').read_text())
out=[]
for x in rows:
 if not x['truth']:continue
 r=run(x['N'],fold_budget=(256,64))
 assert r['status'] in ('PRIME','UNRESOLVED')
 if r['status']=='PRIME':assert verify_certificate(r['certificate'],cap=r['limits']['cap'],base_limit=r['limits']['base_limit'])
 out.append(dict(bits=x['bits'],N=x['N'],result=r))
 if len(out)%12==0:
  print(x['bits'],Counter(y['result']['status'] for y in out[-12:]),'folded',sum(len(y['result']['folds']) for y in out[-12:]),'seconds',round(sum(f['seconds'] for y in out[-12:] for f in y['result']['folds']),2),flush=True)
  Path('fold_results.json').write_text(json.dumps(out,indent=2))
