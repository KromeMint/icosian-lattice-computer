"""Known 79-bit control, full public bound at a deliberately narrower width.
Not a blind recovery; no witness supplied to solver."""
from benchmark import run_case
from math import isqrt
import json
from pathlib import Path
N=328331064839061196352267
c=dict(id='known79_narrow',N=N,max_width=2**18,max_gaps=isqrt(N)+1,
       tile_rows=2**18,timeout_s=120,backend='gmp',max_family_checks=100000)
r=run_case(c)
Path('known79_narrow.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r),flush=True)
