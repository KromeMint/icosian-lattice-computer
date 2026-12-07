"""Revisit unresolved large random cases under bounded memo eviction."""
import json,csv
from pathlib import Path
from fold_dag import solve_dag,DAGLimits
from collections import Counter

def run():
    root=Path(__file__).parent/'results'
    jobs=json.loads((root/'dag_gc_benchmark.json').read_text())
    rows=[];results=[]
    for j in jobs:
        if j['result']['status']!='UNKNOWN_BUDGET':continue
        limits=DAGLimits(max_nodes=300000,max_work=3000000,max_cache=500000,gc_threshold=75000)
        out=solve_dag(j['n'],j['clauses'],limits=limits,join='pairwise',cache_policy='evict')
        if out.status!='UNKNOWN_BUDGET':assert out.count==j['reference']
        s=out.stats
        row=dict(case=j['case'],n=j['n'],status=out.status,count=out.count,reference=j['reference'],reason=out.reason,arena=s.peak_arena_nodes,cache_flushes=s.cache_flushes,cache_entries_evicted=s.cache_entries_evicted,calls=s.apply_calls,elapsed_ms=s.elapsed_ms)
        rows.append(row);results.append(dict(case=j['case'],n=j['n'],clauses=j['clauses'],reference=j['reference'],result=out.as_dict(),limits=limits.__dict__,join='pairwise',cache_policy='evict'))
        print(row,flush=True)
        (root/'cache_recovery.json').write_text(json.dumps(results,indent=2)+'\n')
        with (root/'cache_recovery.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=tuple(rows[0]));w.writeheader();w.writerows(rows)
    print('COMPLETE',Counter(r['status'] for r in rows))

if __name__=='__main__':run()
