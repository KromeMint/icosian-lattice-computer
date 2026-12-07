"""Re-run all fused failures at 6x work, then all remaining at 60x."""
import json
from pathlib import Path
from differential import solve_differential,Limits
def run():
    root=Path(__file__).parent/'results'
    corpus=json.loads((root/'nonlinear_benchmark.json').read_text())
    old=json.loads((root/'differential_benchmark.json').read_text())
    pending=[r['index'] for r in old if r['mode']=='fused' and r['result']['status']=='UNKNOWN_BUDGET']
    rows=[]
    for work in (3000000,30000000):
        remaining=[]
        for i in pending:
            r=corpus[i];limit=Limits(max_work=work,max_nodes=100000,max_cache=500000)
            o=solve_differential(r['n'],r['clauses'],limits=limit)
            assert o.count is None or o.count==r['reference'],(i,o)
            if o.count is None:remaining.append(i)
            rows.append(dict(index=i,case=r['case'],n=r['n'],reference=r['reference'],result=o.as_dict(),limits=limit.__dict__))
            (root/'differential_recovery.json').write_text(json.dumps(rows,indent=2)+'\n')
            s=o.stats
            print(f"{i} n={r['n']} budget={work} {o.status} states={s.factor_states} nodes={s.bdd_created} work={s.work} s={s.seconds:.3f}",flush=True)
        pending=remaining
    print("remaining",pending,flush=True)
if __name__=='__main__':run()
