"""Replay unresolved neighbor residuals with full channel ledgers."""
import json, collections
from pathlib import Path
from sewn_solver import solve
a=json.loads(Path('../v0.9.14-coupled-proof/wide_sweep.json').read_text())
out=[]
for x in a:
 r=x['result']
 if r['status']!='UNRESOLVED':continue
 n=x['N']
 for d in r['dependencies']:
  if d['parent']!=n or d['remainder']==1:continue
  q=d['remainder']
  f=solve(q,lift_width=4096,max_width=1024)
  counts=collections.Counter((r['kind'],r['status']) for r in f['ledger'])
  print('N',str(n)[:10], 'neighbor',d['E']-n,'residual',q.bit_length(),f['status'],dict(counts),'s',round(f['seconds'],3),flush=True)
  out.append(dict(parent=n,neighbor=d['E'],residual=q,result=f))
  Path('full_failure_ledgers.json').write_text(json.dumps(out,separators=(',',':')))
