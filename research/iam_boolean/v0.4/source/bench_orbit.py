"""Reproducible ablation sweep: identical residual inputs, no selected results."""
import json,csv
from pathlib import Path
from random import Random
from collections import Counter
from orbit_stream import solve_orbit,OrbitLimits
from bench import random_3cnf,reference_dpll,brute_count
from solver import witness_ok
from symmetry import validate_carrier

def parity_clauses(vs,rhs):
    # exclude every local word whose parity differs from rhs
    k=len(vs)
    return [tuple(-v if word>>i&1 else v for i,v in enumerate(vs))
            for word in range(1<<k) if word.bit_count()%2!=rhs]

def parity_chain(n,seed=37):
    r=Random(seed)
    return [c for i in range(1,n-1) for c in parity_clauses((i,i+1,i+2),r.randrange(2))]

def equality_mixed(n):
    return [c for i in range(1,n) for c in parity_clauses((i,i+1),0)]+[(1,2,3)]

def replicated(k,seed=70):
    r=Random(seed);n=8
    # deliberately structured: one planted component with signed relabelings
    # and disjoint support. All inputs retained for reproducibility.
    base=[]
    for _ in range(22):
        vs=r.sample(range(1,n+1),3)
        signs=[r.choice((-1,1)) for v in vs]
        if all(s==1 for s in signs):signs[0]=-1 # all-zero witness
        base.append(tuple(s*v for s,v in zip(signs,vs)))
    expected=brute_count(n,base)
    out=[]
    for j in range(k):
        perm=list(range(j*n+1,(j+1)*n+1));r.shuffle(perm)
        flips=[r.choice((-1,1)) for _ in range(n)]
        out.extend(tuple((1 if v>0 else -1)*flips[abs(v)-1]*perm[abs(v)-1] for v in c) for c in base)
    return n*k,out,expected**k

def _oracle_worker(n,cs,q):
    q.put(reference_dpll(n,cs))

def run():
    root=Path(__file__).parent/'results'
    jobs=json.loads((root/'stream_benchmark.json').read_text())
    for n in (96,112,128):
        r=Random(20261209+n)
        for trial in range(3):
            cs=random_3cnf(r,n,round(4.25*n))
            # Oracle computed separately in stage two; reference value must be present
            # for a case to count as externally verified.
            jobs.append(dict(case=f'random_extended_{trial}',n=n,clauses=cs,reference=None))
    for n in (64,256,512,1024):
        jobs.append(dict(case='affine_parity_chain',n=n,clauses=parity_chain(n),reference=4))
        jobs.append(dict(case='mixed_equality_chain',n=n,clauses=equality_mixed(n),reference=1))
    for k in (8,32,128):
        n,cs,ref=replicated(k)
        jobs.append(dict(case='signed_replicas',n=n,clauses=cs,reference=ref))
    limits=OrbitLimits(max_work=30_000_000,max_cache=500000,orbit_width=24,refine_rounds=2)
    rows=[];details=[]
    print('CARRIER TRANSPORT',validate_carrier(),flush=True)
    for j in jobs:
        n,cs,ref=(j[x] for x in ('n','clauses','reference'))
        # External references for extended random cases are evaluated with
        # an isolated, independently implemented DPLL oracle (up to 30s).
        if ref is None:
            from multiprocessing import Process,Queue
            q=Queue()
            p=Process(target=_oracle_worker,args=(n,cs,q));p.start();p.join(30)
            if p.is_alive():p.terminate();p.join()
            elif p.exitcode==0:ref=q.get(timeout=2)
        for name,orbit,linear in [('raw',False,False),('linear',False,True),('orbit',True,True)]:
            out=solve_orbit(n,cs,limits=limits,orbit=orbit,linear=linear)
            if out.status!='UNKNOWN_BUDGET' and ref is not None:assert out.count==ref,(j,out)
            if out.status=='SAT':assert witness_ok(cs,out.witness)
            s=out.stats
            row=dict(case=j['case'],n=n,clauses=len(cs),kernel=name,status=out.status,count=out.count,reference=ref,verified=ref is not None and out.status!='UNKNOWN_BUDGET',work=s.work,states=s.states_expanded,cache_hits=s.cache_hits,orbit_hits=s.orbit_hits,canon_work=s.canon_work,relation_folds=s.relation_folds,identified=s.variables_identified,affine_components=s.affine_components,affine_rank=s.affine_rank,memo=s.peak_memo_entries,key_slots=s.peak_memo_key_slots,elapsed_ms=s.elapsed_ms,reason=out.reason)
            rows.append(row);details.append(dict(case=j['case'],n=n,clauses=cs,reference=ref,kernel=name,result=out.as_dict(),limits=limits.__dict__))
            print(f"{j['case']:22} n={n:4} {name:6} {out.status:14} states={s.states_expanded:7} orbit_hits={s.orbit_hits:5} affine={s.affine_components:4} relation={s.relation_folds:4} work={s.work:10} ms={s.elapsed_ms:9.2f} verified={row['verified']} {out.reason or ''}",flush=True)
            (root/'orbit_benchmark.json').write_text(json.dumps(details,indent=2)+'\n')
            with (root/'orbit_benchmark.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=tuple(rows[0]));w.writeheader();w.writerows(rows)
    print("COMPLETE",Counter((r['kernel'],r['status'],r['verified']) for r in rows),flush=True)

if __name__=='__main__':run()
