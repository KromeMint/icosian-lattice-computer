from benchmark import run_case
from pathlib import Path
import json
c=json.loads(Path('extension_input.json').read_text())
p=Path(c['id']+'.json')
if p.exists():raise SystemExit('refusing to overwrite')
r=run_case(c);p.write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r),flush=True)
