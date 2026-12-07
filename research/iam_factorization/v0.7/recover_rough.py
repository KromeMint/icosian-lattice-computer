"""Separate bounded recovery for every failed blind paired run.
Choose Q by projected support plus explicit per-cell allowance. Never reads witnesses."""
from pathlib import Path
from paired_projection import plan
from progressive_projection import search
from benchmark_fresh import P24
import json
if __name__=='__main__':
    rows=[]
    for r in json.loads(Path('paired_results.json').read_text()):
        if r['status']=='FOUND':continue
        N,k=r['N'],r['k']
        estimates=[]
        for Q in (63,95,127):
            P=plan(N,k,Q,P24,64,5,False)
            active=sum(bool(z[3]) for z in P)
            ix=sum(z[0] for z in P)
            score=ix+active*100_000
            estimates.append((score,Q,active,ix))
        _,Q,_,_=min(estimates)
        estimates=[dict(Q=q,active=a,estimated_indices=str(ix),score=str(s)) for s,q,a,ix in estimates]
        print('PLAN',estimates,'selected',Q,flush=True)
        a=search(N,k,Q=Q,primes=P24,fold=5,fold_min=50_000,base_index=1<<10,max_total_span=1<<44,index_cap=1<<35,identity=False)
        rows.append(dict(N=N,k=k,trial=r['trial'],mode='recovery',estimates=estimates,**a))
        Path('recovery_results.json').write_text(json.dumps(rows,indent=2)+'\n')
        print('RECOVERY',a['status'],a['checks'],a['indexed_span'],a['elapsed_s'],flush=True)
