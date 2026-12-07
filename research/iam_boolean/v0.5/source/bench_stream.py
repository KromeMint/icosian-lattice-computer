"""Identical-input comparison of materialized DAG and scalar contraction."""
import json,csv
from pathlib import Path
from collections import Counter
from fold_stream import solve_stream,DAGLimits
from solver import witness_ok
from bench import random_3cnf,reference_dpll
from random import Random

def run():
    root=Path(__file__).parent/'results'
    jobs=json.loads((root/'dag_gc_benchmark.json').read_text())
    # Chain comparison plus matched random suite; add three 80-variable controls.
    r=Random(20261208)
    for trial in range(3):
        cs=random_3cnf(r,80,340)
        jobs.append(dict(case=f'stream80_random_{trial}',n=80,clauses=cs,reference=reference_dpll(80,cs)))
    lim=DAGLimits(max_nodes=300000,max_work=3000000,max_cache=500000)
    rows=[];results=[]
    for j in jobs:
        out=solve_stream(j['n'],j['clauses'],limits=lim)
        if out.status!='UNKNOWN_BUDGET':assert out.count==j['reference'],(j,out)
        if out.status=='SAT':assert witness_ok(j['clauses'],out.witness)
        s=out.stats
        row=dict(case=j['case'],n=j['n'],clauses=len(j['clauses']),status=out.status,count=out.count,reference=j['reference'],dag_status=j.get('result',{}).get('status'),work=s.work,states=s.states_expanded,arena_nodes=s.arena_nodes,memo=s.peak_memo_entries,memo_key_slots=s.peak_memo_key_slots,component_splits=s.independent_splits,elapsed_ms=s.elapsed_ms,reason=out.reason)
        rows.append(row);results.append(dict(case=j['case'],n=j['n'],clauses=j['clauses'],reference=j['reference'],result=out.as_dict(),limits=lim.__dict__))
        print(f"{row['case']:22} n={row['n']:3} {row['status']:14} nodes={s.arena_nodes:5} states={s.states_expanded:6} work={s.work:8} splits={s.independent_splits:5} ms={s.elapsed_ms:9.2f} {out.reason or ''}",flush=True)
        (root/'stream_benchmark.json').write_text(json.dumps(results,indent=2)+'\n')
        with (root/'stream_benchmark.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=tuple(rows[0]));w.writeheader();w.writerows(rows)
    print('COMPLETE',Counter(r['status'] for r in rows))

if __name__=='__main__':run()
