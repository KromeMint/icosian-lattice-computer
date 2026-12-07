"""GOAL back-projection: preserve the circuit definitions, demand only the
native output phase. Compare circuitized arbitrary CNF and 19 structured cases."""
import json
from pathlib import Path
from differential import solve_differential,Limits
def run():
    root=Path(__file__).parent/'results'
    jobs=[(r['case'],r['n'],r['clauses'],r['reference']) for r in json.loads((root/'nonlinear_benchmark.json').read_text())[:19]]
    for r in json.loads((root/'circuitization_benchmark.json').read_text()):
        jobs.append((f"circuitized_{r['original_n']}",r['result']['n'],r['clauses'],r['reference']))
    rows=[]
    for name,n,cs,ref in jobs:
        for mode in ('fused','goals'):
            lim=Limits(max_work=500000,max_nodes=100000,max_cache=100000)
            o=solve_differential(n,cs,limits=lim,goals=mode=='goals')
            assert o.count is None or o.count==ref,(name,n,o)
            rows.append(dict(case=name,n=n,mode=mode,reference=ref,result=o.as_dict(),limits=lim.__dict__))
            s=o.stats
            print(f"{name:22} n={n:4} {mode:5} {o.status:14} work={s.work:7} nodes={s.bdd_created:6} rewrites={s.goal_rewrites:5} residual={s.goal_clauses:4}",flush=True)
    (root/'goal_benchmark.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':run()
