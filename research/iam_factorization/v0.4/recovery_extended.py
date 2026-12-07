"""Separate, explicitly enlarged budgets; no use of known factor distance."""
from pathlib import Path
from lane_index import search
from brent_control import brent
from benchmark_compression import PRIMES
from benchmark_interval import write
import json
ROOT=Path(__file__).parent
def run():
    rows=[]
    for r in json.loads((ROOT/'extended_benchmark.json').read_text()):
        if r['status']=='FOUND':continue
        N,p,q,k=[r[z] for z in ('N','p','q','k')]
        mode=r['mode']
        a=search(N,k,64,PRIMES+(71,73,79,83),max_span=1<<43,fold=3,first=True) if mode=='lane3' else brent(N,80_000_000)
        if a['status']=='FOUND':assert [tuple(z) for z in a['factors']]==[(p,q)]
        rows.append(dict(N=N,p=p,q=q,k=k,mode=mode,trial=r['trial'],span_cap=1<<43,brent_cap=80_000_000,**{z:v for z,v in a.items() if z!='trace'}))
        write(rows,'extended_recovery')
        print(N,mode,a['status'],a.get('checks',a.get('steps')),a.get('covered_span'),a.get('indexed_span'),a['elapsed_s'],flush=True)
if __name__=='__main__':run()
