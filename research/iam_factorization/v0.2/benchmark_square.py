from pathlib import Path
from benchmark_wheel import pair
from signed_square import search
from random import Random
from math import isqrt
import json,csv
def run():
    root=Path(__file__).parent
    jobs=[(x['k'],x['trial'],x['p'],x['q']) for x in json.loads((root/'wheel_benchmark.json').read_text()) if x['mode']=='wheel']
    rng=Random(20261208)
    for k in (26,28,30,32):
        for t in range(2):
            p,q=pair(k,rng);jobs.append((k,t,p,q))
    rows=[]
    for k,t,p,q in jobs:
        N=p*q
        for m in (1,30,120,1920):
            o=search(N,k,m,500000)
            assert all(a*b==N for a,b in o['factors'])
            if o['status']=='EXACT':assert o['factors']==[(p,q)],(k,t,p,q,m,o)
            row=dict(k=k,trial=t,N=N,p=p,q=q,modulus=m,**{a:b for a,b in o.items() if a not in ('modulus','trace')})
            rows.append(row)
            print(f'{k:2} {t} {N:21} M={m:4} {o["status"]:14} span={o["possible"]:12} checks={o["checks"]:7} slots={o["phase_slots"]:4} seconds={o["elapsed_s"]:.4f}',flush=True)
        (root/'square_benchmark.json').write_text(json.dumps(rows,indent=2)+'\n')
        cols=sorted(set().union(*(i.keys() for i in rows)))
        with (root/'square_benchmark.csv').open('w',newline='') as f:
            wr=csv.DictWriter(f,fieldnames=cols);wr.writeheader();wr.writerows(rows)
if __name__=='__main__':run()
