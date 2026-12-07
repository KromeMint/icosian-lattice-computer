"""Independent literal-tuple model counter for timed-out reference cases.

Uses ordinary CNFs, batch unit propagation and a different occurrence
branch heuristic. Does not import carrier, orbit, spectral or DAG code.
Exponential in general; used only as a validation reference.
"""
from functools import lru_cache

def exact_count(n,clauses,limit=400_000):
    cs=tuple(sorted(set(tuple(sorted(set(c))) for c in clauses if not any(-v in c for v in c))))
    def support(rows):return {abs(l) for c in rows for l in c}
    def simplify(rows,truth):
        false={-l for l in truth};out=set()
        for c in rows:
            if any(l in truth for l in c):continue
            d=tuple(l for l in c if l not in false)
            if not d:return None
            out.add(d)
        return tuple(sorted(out))
    states=0
    @lru_cache(maxsize=100_000)
    def rec(rows):
        nonlocal states
        if not rows:return 1
        if () in rows:return 0
        states+=1
        if states>limit:raise TimeoutError('reference state budget')
        before=support(rows)
        units={c[0] for c in rows if len(c)==1}
        if units:
            if any(-v in units for v in units):return 0
            child=simplify(rows,units)
            if child is None:return 0
            return rec(child)<<(len(before-{abs(v) for v in units}-support(child)))
        # Different deterministic heuristic: largest total literal degree,
        # then largest binary degree, then largest variable number.
        scores={v:[0,0] for v in before}
        for c in rows:
            for l in c:
                q=scores[abs(l)];q[0]+=1;q[1]+=len(c)==2
        v=max(before,key=lambda j:(scores[j][0],scores[j][1],j))
        ans=0
        for lit in (v,-v):
            child=simplify(rows,{lit})
            if child is not None:ans+=rec(child)<<(len(before-{v}-support(child)))
        return ans
    if () in cs:return 0,0
    return rec(cs)<<(n-len(support(cs))),states

if __name__=='__main__':
    import json
    from pathlib import Path
    from time import perf_counter
    from random import Random
    from solver import brute_count
    r=Random(943)
    for n in range(1,9):
        for _ in range(30):
            cs=[tuple(r.choice((-1,1))*r.randrange(1,n+1) for _ in range(r.randrange(1,5))) for _ in range(r.randrange(1,20))]
            assert exact_count(n,cs)[0]==brute_count(n,cs)
    print('PASS 240 independent literal reference checks',flush=True)
    root=Path(__file__).parent/'results'
    jobs=[j for j in json.loads((root/'orbit_benchmark.json').read_text()) if j['n']==128 and j['case'].startswith('random_extended') and j['kernel']=='raw']
    out=[]
    for j in jobs:
        start=perf_counter()
        try:
            count,states=exact_count(j['n'],j['clauses'])
            assert count==j['result']['count']
            row=dict(case=j['case'],n=j['n'],reference=count,states=states,elapsed_ms=round(1000*(perf_counter()-start),3),verified=True)
        except TimeoutError as err:row=dict(case=j['case'],n=j['n'],reference=None,verified=False,reason=str(err))
        out.append(row);print(row,flush=True)
        (root/'reference128.json').write_text(json.dumps(out,indent=2)+'\n')
