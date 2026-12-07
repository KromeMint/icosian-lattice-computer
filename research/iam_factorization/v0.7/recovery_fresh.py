"""Separate denser-atlas recovery of the unresolved 52-bit trial.
Q=63 chosen from the fixed candidate set 7,15,23,31,47,63 by
least total estimated support (input N,k only); no identity stream.
"""
from pathlib import Path
from progressive import search
from benchmark_fresh import P24,dump
from weighted_factor import plan
from brent_control import brent
import json
ROOT=Path(__file__).parent
def run():
    rows=[]
    for r in json.loads((ROOT/'fresh_weighted.json').read_text()):
        if r['mode']!='progressive15' or r['status']=='FOUND':continue
        N,k,p,q=[r[z] for z in ('N','k','p','q')]
        plans=[(sum(z[0] for z in plan(N,k,Q,P24,fold=4)),Q) for Q in (7,15,23,31,47,63)]
        _,Q=min(plans)
        a=search(N,k,Q=Q,primes=P24,fold=4,base_index=1<<10,max_total_span=1<<44,index_cap=1<<35,identity=False)
        if a['status']=='FOUND':assert [tuple(z) for z in a['factors']]==[(p,q)]
        rows.append(dict(k=k,N=N,p=p,q=q,mode='dense_recovery',**{z:v for z,v in a.items() if z!='trace'}))
        dump(rows,'fresh_recovery')
        print(N,Q,a['status'],a['checks'],a['indexed_span'],a['elapsed_s'],flush=True)
if __name__=='__main__':run()
