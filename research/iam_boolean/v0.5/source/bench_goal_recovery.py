"""Increase resource limit for the largest circuitization adversarial control."""
import json
from pathlib import Path
from differential import solve_differential,Limits

def run():
    root=Path(__file__).parent/'results'
    r=json.loads((root/'circuitization_benchmark.json').read_text())[-1]
    lim=Limits(max_work=30000000,max_nodes=100000,max_cache=500000)
    o=solve_differential(r['result']['n'],r['clauses'],limits=lim,goals=True)
    assert o.count is None or o.count==r['reference']
    row=dict(reference=r['reference'],original_n=r['original_n'],result=o.as_dict(),limits=lim.__dict__)
    print(json.dumps(row,indent=2))
    (root/'goal_recovery.json').write_text(json.dumps(row,indent=2)+'\n')
if __name__=='__main__':run()
