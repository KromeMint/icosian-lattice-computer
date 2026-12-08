"""Exploratory post-run replay of same public inputs, not a new blind sample."""
import json,time
from pathlib import Path
from terminal_lazy import solve
from benchmark import summary
P=Path(__file__).resolve().parent
pub=json.loads((P/'inputs.json').read_text())
rows=[]
for c in pub['samples'][:100]:
    r=solve(c['N'],lift_width=c['lift_width'],fold_width=c['fold_width'],max_gaps=c['max_gaps'])
    rows.append(dict(id=c['id'],**summary(r)))
(P/'small_lazy_all.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
print('lazy small',sum(r['status']=='FACTOR' for r in rows),sum(r['seconds'] for r in rows),flush=True)
c=pub['samples'][-1];r=solve(c['N'],lift_width=c['lift_width'],fold_width=c['fold_width'],max_gaps=c['max_gaps'])
(P/'rough64_000_lazy_all.json').write_text(json.dumps(dict(result=r),separators=(',',':'))+'\n')
print('lazy wide',summary(r),flush=True)
