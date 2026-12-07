from pathlib import Path
from random import Random
from benchmark_wheel import pair
from benchmark_compression import PRIMES
from benchmark_interval import write
from lane_index import search
from brent_control import brent
from first_factor_comparison import rho
import json
ROOT=Path(__file__).parent
def run():
    rows=[];rng=Random(20261207048);ps=PRIMES+(71,73,79,83)
    # Fixed configurations chosen without knowledge of sampled factors.
    for t in range(2):
        p,q=pair(48,rng);N=p*q
        print('GENERATED',48,t,N,p,q,flush=True)
        for mode in ('lane3','brent'):
            a=search(N,48,64,ps,max_span=1<<41,fold=3,first=True) if mode=='lane3' else brent(N,20_000_000)
            if a['status']=='FOUND':assert [tuple(z) for z in a['factors']]==[(p,q)]
            rows.append(dict(k=48,trial=t,N=N,p=p,q=q,mode=mode,first=True,span_cap=1<<41,**{z:v for z,v in a.items() if z!='trace'}))
            write(rows,'extended_benchmark')
            print(48,t,mode,a['status'],a.get('checks',a.get('steps')),a.get('covered_span'),a.get('indexed_span'),a['elapsed_s'],flush=True)
def brent_matched():
    jobs=[r for r in json.loads((ROOT/'matched_benchmark.json').read_text()) if r['first'] and r['mode']=='lane2' and r['k']>=20]
    jobs += [r for r in json.loads((ROOT/'fresh_benchmark.json').read_text()) if r['mode']=='lane2']
    rows=[]
    for r in jobs:
        N,k,p,q=[r[z] for z in ('N','k','p','q')]
        for mode in ('lane2','brent'):
            a=search(N,k,64,PRIMES,max_span=1<<(35 if k<=40 else 38),first=True,fold=2) if mode=='lane2' else brent(N)
            if a['status']=='FOUND':assert [tuple(z) for z in a['factors']]==[(p,q)]
            rows.append(dict(k=k,N=N,p=p,q=q,mode=mode,**{z:v for z,v in a.items() if z!='trace'}))
            write(rows,'brent_benchmark')
            print(k,N,mode,a['status'],a.get('checks',a.get('steps')),a['elapsed_s'],flush=True)
if __name__=='__main__':
    import sys
    (brent_matched if '--matched' in sys.argv else run)()
