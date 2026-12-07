"""Compare exact folded DAG on the identical v0.1 benchmark suite, then extend."""
import json,csv
from pathlib import Path
from random import Random
from time import perf_counter
from collections import Counter
from fold_dag import solve_dag,DAGLimits
from bench import random_3cnf,reference_dpll
from solver import witness_ok

def run(gc_threshold=75000,tag="dag_fused",extended=True,join="fused"):
    root=Path(__file__).parent
    baseline=root/'results'/'baseline_hybrid.json'
    jobs=json.loads(baseline.read_text())
    r=Random(20261207)
    for n in ((26,28,30,32,36,40,48,56,64) if extended else ()):
        for trial in range(3):
            c=random_3cnf(r,n,round(4.25*n))
            jobs.append(dict(case=f"extended_random_{trial}",n=n,clauses=c,reference=None))
    results=[];rows=[]
    lim=DAGLimits(max_nodes=300000,max_work=3000000,max_cache=500000,gc_threshold=gc_threshold)
    for j in jobs:
        name,n,cs,expected=(j[k] for k in ('case','n','clauses','reference'))
        if expected is None:expected=reference_dpll(n,cs)
        out=solve_dag(n,cs,limits=lim,join=join)
        if out.status!='UNKNOWN_BUDGET':assert out.count==expected,(name,n,out,expected)
        if out.status=='SAT':assert witness_ok(cs,out.witness)
        s=out.stats
        res=dict(case=name,n=n,clauses=cs,reference=expected,result=out.as_dict(),join=join,baseline_status=j.get('result',{}).get('status'),limits=lim.__dict__)
        results.append(res)
        row=dict(case=name,n=n,clauses=len(cs),status=out.status,count=out.count,reference=expected,baseline_status=res['baseline_status'],
                 frontier=s.peak_frontier,nodes=s.nodes_created,arena=s.peak_arena_nodes,reclaimed=s.reclaimed_nodes,collections=s.collections,gc_node_visits=s.gc_node_visits,reachable=s.peak_reachable_nodes,bucket_nodes=s.peak_reachable_bucket_nodes,cache=s.peak_cache_entries,
                 calls=s.apply_calls,fused_calls=s.fused_calls,fused_hits=s.fused_cache_hits,fused_zero_terms=s.fused_zero_terms,cache_key_slots=s.peak_cache_key_slots,unique_hits=s.unique_hits,cache_hits=s.mul_cache_hits+s.add_cache_hits,gcd_folds=s.gcd_folds,equal_branches=s.equal_branches,weight_bits=s.peak_weight_bits,elapsed_ms=s.elapsed_ms,reason=out.reason)
        rows.append(row)
        print(f"{name:21s} n={n:3} {out.status:14} frontier={s.peak_frontier:2} arena={s.peak_arena_nodes:7} total={s.nodes_created:7} reachable={s.peak_reachable_nodes:7} calls={s.apply_calls:8} ms={s.elapsed_ms:9.1f} reference={str(expected)[:18]} {out.reason or ''}",flush=True)
        (root/'results'/(tag+'_benchmark.json')).write_text(json.dumps(results,indent=2)+'\n')
        with (root/'results'/(tag+'_benchmark.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=tuple(rows[0]));w.writeheader();w.writerows(rows)
    print('COMPLETE',Counter(r['status'] for r in rows))

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--gc-threshold',type=int,default=75000)
    p.add_argument('--tag',default='dag_fused')
    p.add_argument('--join',choices=('fused','pairwise'),default='fused')
    p.add_argument('--baseline-only',action='store_true')
    a=p.parse_args();run(a.gc_threshold,a.tag,not a.baseline_only,a.join)
