#!/usr/bin/env python3
"""Deterministic benchmark; count and resource growth, with independent references."""
from random import Random
from functools import lru_cache
from pathlib import Path
import csv,json
from solver import solve, brute_count, Limits, witness_ok

def fib(n):
    a,b=0,1
    for i in range(n):a,b=b,a+b
    return a

def chain_nae(n):
    return [c for k in range(1,n-1) for c in ((k,k+1,k+2),(-k,-k-1,-k-2))]

def random_3cnf(r,n,m):
    return [tuple(v if r.randrange(2) else -v for v in r.sample(range(1,n+1),3)) for _ in range(m)]

def reference_dpll(n,clauses):
    """Independent exact reference: literal assignment and unit propagation.

    Not used by solver.py; used only to check benchmark answers.
    """
    def reduce(cs,lit):
        return tuple(sorted(set(tuple(x for x in c if x!=-lit) for c in cs if lit not in c)))
    @lru_cache(maxsize=None)
    def count(cs,remaining):
        if not cs:return 1<<len(remaining)
        if () in cs:return 0
        unit=next((c[0] for c in cs if len(c)==1),None)
        if unit is not None:return count(reduce(cs,unit),remaining-{abs(unit)})
        freq={}
        for c in cs:
            for v in c:freq[abs(v)]=freq.get(abs(v),0)+1
        v=max(freq,key=freq.get)
        rest=remaining-{v}
        return count(reduce(cs,v),rest)+count(reduce(cs,-v),rest)
    cs=tuple(sorted(set(tuple(sorted(set(c))) for c in clauses if not any(-v in c for v in c))))
    return count(cs,frozenset(range(1,n+1)))

def run(out_dir,kernel="hybrid"):

    out_dir=Path(out_dir);out_dir.mkdir(parents=True,exist_ok=True)
    rows=[]; details=[]
    limits=Limits(max_products=2_000_000,max_terms=131072,max_frontier=24)
    r=Random(120261207)
    jobs=[]
    for n in (16,32,64,128,256,512):
        jobs.append(("nae_chain",n,chain_nae(n),2*fib(n+1)))
    for n in (8,10,12,14,16,18,20,22,24):
        for trial in range(3):
            cs=random_3cnf(r,n,round(4.25*n))
            expected=reference_dpll(n,cs)
            if n<=14:assert expected==brute_count(n,cs)
            jobs.append((f"random_3cnf_{trial}",n,cs,expected))
    for name,n,cs,expected in jobs:
        out=solve(n,cs,limits=limits,kernel=kernel)
        if expected is not None and out.status!="UNKNOWN_BUDGET": assert out.count==expected
        if out.status=="SAT": assert witness_ok(cs,out.witness)
        if name=="nae_chain": assert out.count==expected
        s=out.stats
        row=dict(kernel=kernel,case=name,variables=n,clauses=len(cs),status=out.status,count=out.count,oracle_count=expected,
            frontier=s.max_frontier,peak_local_terms=s.peak_local_terms,peak_resident_factor_terms=s.peak_resident_factor_terms,
            pair_products=s.pair_products,transform_products=s.transform_products,transform_butterflies=s.transform_butterflies,transform_joins=s.transform_joins,peak_transform_slots=s.peak_transform_slots,numerator_bits=s.peak_numerator_bits,denominator_exponent=s.peak_denominator_exponent,
            differential_joins=s.differential_channels_used,native_clauses=s.native_clauses,generic_clauses=s.generic_clauses,elapsed_ms=s.elapsed_ms,reason=out.reason)
        rows.append(row);details.append(dict(kernel=kernel,limits=limits.__dict__,case=name,n=n,clauses=cs,reference=expected,result=out.as_dict()))
        print(f"{name:17s} n={n:3d} m={len(cs):4d} {out.status:14s} count={str(out.count):>5s} frontier={s.max_frontier:2d} terms={s.peak_local_terms:5d} products={s.pair_products+s.transform_products:8d} butterflies={s.transform_butterflies:9d} ms={s.elapsed_ms:9.3f}",flush=True)
    with (out_dir/"benchmark.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=tuple(rows[0]));w.writeheader();w.writerows(rows)
    (out_dir/"benchmark.json").write_text(json.dumps(details,indent=2)+"\n")
    print("BENCHMARK COMPLETE: unknown/budget cases are retained, not classified as UNSAT.")

if __name__=="__main__":run(Path(__file__).resolve().parent/"results")
