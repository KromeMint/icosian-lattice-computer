"""Fresh random 52-bit factors, verified by exact trial division.
Two fixed seeds/trials. No target factor information passed to solvers.
"""
from benchmark_weighted import P20,dump
from benchmark_wheel import pair
from random import Random
from pathlib import Path
from progressive import search
from brent_control import brent
import json
ROOT=Path(__file__).parent
P24=P20+(89,97,101,103)
def generate():
    rng=Random(2026120752);rows=[]
    for t in range(2):
        p,q=pair(52,rng);N=p*q
        rows.append(dict(k=52,trial=t,N=N,p=p,q=q))
        (ROOT/'fresh_inputs.json').write_text(json.dumps(rows,indent=2)+'\n')
        print('GENERATED',t,N,p,q,flush=True)
def run():
    rows=[]
    for r in json.loads((ROOT/'fresh_inputs.json').read_text()):
        N,k,p,q=[r[z] for z in ('N','k','p','q')]
        for mode in ('progressive15','brent'):
            a=search(N,k,Q=15,primes=P24,fold=3,base_index=1<<12,max_total_span=1<<44,index_cap=1<<36) if mode=='progressive15' else brent(N,80_000_000)
            if a['status']=='FOUND':assert [tuple(z) for z in a['factors']]==[(p,q)]
            rows.append(dict(**r,mode=mode,span_cap=1<<44,**{z:v for z,v in a.items() if z!='trace'}))
            dump(rows,'fresh_weighted')
            print(k,N,mode,a['status'],a.get('waves'),a.get('windows'),a.get('checks',a.get('steps')),a.get('indexed_span'),a['elapsed_s'],flush=True)
if __name__=='__main__':
    import sys
    (generate if '--generate' in sys.argv else run)()
