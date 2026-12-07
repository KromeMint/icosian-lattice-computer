"""Matched previous inputs and exact new random semiprimes.
Weights scheduled from known N and k only. Prior v0.4 timings retained
for context; all v0.5 rows are new sequential measurements.
"""
from pathlib import Path
import json,csv
from random import Random
from weighted_factor import search
from lane_index import search as unweighted
from benchmark_compression import PRIMES
from benchmark_wheel import pair
from brent_control import brent
ROOT=Path(__file__).parent
P20=PRIMES+(71,73,79,83)

def dump(rows,name):
    (ROOT/(name+'.json')).write_text(json.dumps(rows,indent=2)+'\n')
    with (ROOT/(name+'.csv')).open('w',newline='') as f:
        fields=sorted(set().union(*(r.keys() for r in rows))-{'records','trace','plan_estimates'})
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)

def jobs():
    a=[r for r in json.loads((ROOT/'matched_benchmark.json').read_text()) if r['first'] and r['mode']=='lane2']
    a += [r for r in json.loads((ROOT/'fresh_benchmark.json').read_text()) if r['mode']=='lane2']
    a += [r for r in json.loads((ROOT/'extended_benchmark.json').read_text()) if r['mode']=='lane3']
    assert len(a)==39 and len({r['N'] for r in a})==39
    return a

def matched():
    rows=[]
    for r in jobs():
        N,k,p,q=[r[z] for z in ('N','k','p','q')]
        ps=P20 if k>=48 else PRIMES;fold=3 if k>=48 else 2;cap=1<<(35 if k<=40 else 38 if k<=44 else 43)
        for mode in ('unweighted','Q7','Q15','auto15'):
            if mode=='unweighted':
                a=unweighted(N,k,e=64,primes=ps,max_span=cap,first=True,fold=fold)
            else:
                a=search(N,k,Q=7 if mode=='Q7' else 15,primes=ps,fold=fold,
                         max_total_span=cap,auto=mode=='auto15')
            if a['status']=='FOUND':assert [tuple(z) for z in a['factors']]==[(p,q)],(N,k,mode,a)
            row=dict(k=k,N=N,p=p,q=q,mode=mode,span_cap=cap,**{z:v for z,v in a.items() if z!='trace'})
            rows.append(row)
            print(k,N,mode,a['status'],'Q',a.get('Q'),'cells',a.get('cells_searched'),'checks',a['checks'],'indices',a['indexed_span'],'time',round(a['elapsed_s'],6),flush=True)
        dump(rows,'weighted_benchmark')
def exhaustive():
    rows=[]
    for r in jobs()[:28]:
        N,k,p,q=[r[z] for z in ('N','k','p','q')]
        a=search(N,k,Q=7,primes=PRIMES,fold=2,first=False,max_total_span=1<<35)
        assert a['status']=='EXACT' and a['factors']==[(p,q)],(N,a)
        rows.append(dict(k=k,N=N,p=p,q=q,**{z:v for z,v in a.items() if z!='trace'}))
        print(k,N,a['status'],a['cells_searched'],a['checks'],a['elapsed_s'],flush=True)
        dump(rows,'weighted_exhaustive')
if __name__=='__main__':
    import sys
    (exhaustive if '--all' in sys.argv else matched)()
