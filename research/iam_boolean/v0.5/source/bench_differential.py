"""Matched v0.4 / signed quotient / signed fused comparisons."""
import json,csv
from pathlib import Path
from collections import Counter
from differential import solve_differential,Limits

def run():
    root=Path(__file__).parent/'results'
    old=json.loads((root/'nonlinear_benchmark.json').read_text())
    limits=Limits(max_work=500000,max_nodes=100000,max_cache=100000)
    result=[];rows=[]
    for i,r in enumerate(old):
        for mode in ('signed','fused'):
            o=solve_differential(r['n'],r['clauses'],limits=limits,fused=mode=='fused')
            assert o.count is None or o.count==r['reference'],(r['case'],r['n'],o)
            s=o.stats
            row=dict(case=r['case'],n=r['n'],mode=mode,reference=r['reference'],count=o.count,status=o.status,reason=o.reason,**s.__dict__)
            rows.append(row);result.append(dict(index=i,case=r['case'],n=r['n'],reference=r['reference'],mode=mode,baseline=r['result'],result=o.as_dict(),limits=limits.__dict__))
            print(f"{i:3} {r['case']:23} n={r['n']:4} {mode:6} {o.status:14} work={s.work:7} nodes={s.bdd_created:6} states={s.factor_states:5} hits={s.factor_hits:5} time={s.seconds:.3f}",flush=True)
    (root/'differential_benchmark.json').write_text(json.dumps(result,indent=2)+'\n')
    with (root/'differential_benchmark.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=tuple(rows[0]));w.writeheader();w.writerows(rows)
    print(Counter((r['mode'],r['status']) for r in rows),flush=True)
if __name__=='__main__':run()
