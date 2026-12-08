"""Apply the same streaming power optimization to the scalar control."""
import json
from pathlib import Path
import scheduler
from terminal_lazy import StreamQuery
P=Path(__file__).resolve().parent
scheduler.Query=StreamQuery
c=json.loads((P/'inputs.json').read_text())['samples'][-1]
r=scheduler.solve(c['N'],lift_width=c['lift_width'],fold_width=c['fold_width'],
                  max_gaps=c['max_gaps']*8,mode='terminal',policy='scalar')
(P/'rough64_000_stream_scalar.json').write_text(json.dumps(dict(result=r),separators=(',',':'))+'\n')
print(r['status'],r.get('factor'),r.get('gap'),r['seconds'],flush=True)
