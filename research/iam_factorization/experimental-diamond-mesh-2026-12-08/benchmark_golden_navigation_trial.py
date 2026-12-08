#!/usr/bin/env python3
import json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
seen=set()
for s in open(P/'golden_navigation_holdout_bench.jsonl'):
    a=json.loads(s);N=a['N']
    if N in seen:continue
    seen.add(N);z=subprocess.check_output([str(P/'golden_shadow_inverse'),str(N),'trial'],text=True).split()
    d=int(z[1]);assert 1<d<N and N%d==0
    print(json.dumps(dict(bits=a['bits'],N=N,mode='trial',factor=d,wall=float(z[5]),sites=int(z[2]))),flush=True)
