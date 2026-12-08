"""Post-run exploratory same-input comparison. No witness input."""
import json
from pathlib import Path
from cross_phase import solve,pairs
P=Path(__file__).resolve().parent
pub=json.loads((P/'inputs.json').read_text());rows=[]
for c in pub['samples'][:-1]:
    r=solve(c['N'],lift_width=c['lift_width'],max_gaps=c['max_gaps'])
    rows.append(dict(id=c['id'],**{k:v for k,v in r.items() if k!='ledger'},queries=len(r['ledger'])))
(P/'cross_small.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
print('cross',len(pairs()),'pairs,',sum(x['status']=='FACTOR' for x in rows),'of',len(rows),'seconds',sum(x['seconds'] for x in rows),flush=True)
c=pub['known_controls'][-1]
r=solve(c['N'],lift_width=2**16,max_gaps=2**16)
(P/'cross_known192.json').write_text(json.dumps(r,separators=(',',':'))+'\n')
print('known192 cross',r['status'],r['seconds'],'queries',len(r['ledger']),flush=True)
