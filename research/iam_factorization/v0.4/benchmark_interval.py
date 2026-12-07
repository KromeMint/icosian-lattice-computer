from pathlib import Path
from random import Random
from math import isqrt
from compressed_phase import search as old_search
from interval_join import search as join_search
from lane_index import search as lane_search
from first_factor_comparison import rho
from benchmark_compression import PRIMES
from benchmark_wheel import pair
import json,csv
ROOT=Path(__file__).parent
def write(rows,name):
    (ROOT/(name+'.json')).write_text(json.dumps(rows,indent=2)+'\n')
    with (ROOT/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=sorted(set().union(*(r.keys() for r in rows))));w.writeheader();w.writerows(rows)

def matched():
    jobs=[r for r in json.loads((ROOT/'compression_benchmark.json').read_text()) if r['mode']=='segmented16']
    rows=[]
    for r in jobs:
        k,N,p,q,first=[r[z] for z in ('k','N','p','q','first')]
        cap=1<<35
        ref=None
        for mode in ('v03','join','lane0','lane2'):
            if mode=='v03':a=old_search(N,k,64,PRIMES,max_span=cap,first=first,trace=True)
            elif mode=='join':a=join_search(N,k,64,PRIMES,max_span=cap,first=first,trace=True)
            else:a=lane_search(N,k,64,PRIMES,max_span=cap,first=first,trace=True,fold=int(mode[-1]))
            if mode=='v03':ref=a
            assert (a['status'],a['factors'],a['checks'],a['trace'])==(ref['status'],ref['factors'],ref['checks'],ref['trace']),(N,k,mode,a,ref)
            assert a['factors']==[(p,q)],(N,k,mode,a)
            row=dict(k=k,N=N,p=p,q=q,first=first,mode=mode,**{z:v for z,v in a.items() if z!='trace'})
            rows.append(row)
            print(f'{k} {int(first)} {N} {mode} {a["status"]} checks={a["checks"]} span={a.get("scanned",a.get("covered_span"))} physical_index_or_emits={a.get("indexed_span",a.get("emitted",a.get("scanned")))} time={a["elapsed_s"]:.6f}',flush=True)
        write(rows,'matched_benchmark')
def fresh():
    rng=Random(2026120704);rows=[]
    for k,t in [(44,0),(44,1),(44,2)]:
        p,q=pair(k,rng);N=p*q;cap=1<<38
        print('GENERATED',k,t,N,p,q,flush=True)
        for mode in ('lane2','rho'):
            a=lane_search(N,k,64,PRIMES,max_span=cap,first=True,fold=2) if mode=='lane2' else rho(N)
            if a['status']=='FOUND':assert [tuple(x) for x in a['factors']]==[(p,q)]
            row=dict(k=k,trial=t,N=N,p=p,q=q,first=True,mode=mode,span_cap=cap,**{z:v for z,v in a.items() if z!='trace'})
            rows.append(row);write(rows,'fresh_benchmark')
            print(k,t,mode,a['status'],a.get('checks',a.get('steps')),a.get('covered_span'),a.get('indexed_span'),a['elapsed_s'],flush=True)
if __name__=='__main__':
    import sys
    (fresh if '--fresh' in sys.argv else matched)()
