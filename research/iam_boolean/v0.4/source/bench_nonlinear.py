"""Structured positive controls and exact prior random-corpus ablation."""
import csv,json
from pathlib import Path
from random import Random
from itertools import product
from collections import Counter
from nonlinear import solve_nonlinear,Limits,value,anf
from verify_nonlinear import gate_clauses
from solver import witness_ok

def chain(n,seed=11):
    r=Random(seed);g=[];cs=[]
    for i in range(3,n+1):
        m=r.choice([m for m in range(16) if anf(m)[3]])
        g.append((i,i-2,i-1,m));cs+=gate_clauses(*g[-1])
    residual=[(n,-(n-3),2),(-n,n//2)]
    count=0
    for x,y in product((0,1),repeat=2):
        v=[x,y]
        for _,a,b,m in g:v.append(value(m,v[a-1],v[b-1]))
        count+=witness_ok(residual,v)
    return cs+residual,count

def wide(k,kind,compact=False):
    # k seeds, k-1 read-once accumulator gates, then assert output.
    cs=[];v=1;c=[1,1]
    for seed in range(2,k+1):
        y=k+seed-1;m=8 if kind=='and' else 14 if kind=='or' else (8 if seed%2 else 14)
        cs+=([(-v,-seed,y),(v,-y),(seed,-y)] if m==8 else [(v,seed,-y),(-v,y),(-seed,y)]) if compact else gate_clauses(y,v,seed,m)
        v=y
        next_count=[0,0]
        for a,b in product((0,1),repeat=2):next_count[value(m,a,b)]+=c[a]
        c=next_count
    return 2*k-1,cs+[(v,)],c[1]

def planted(n,d,seed):
    r=Random(seed);g=[];cs=[]
    for i in range(d+1,n+1):
        a,b=r.sample(range(1,i),2)
        g.append((i,a,b,r.randrange(16)));cs+=gate_clauses(*g[-1])
    residual=[tuple(v*r.choice((-1,1)) for v in r.sample(range(1,n+1),3)) for _ in range(5)]
    count=0
    for w in product((0,1),repeat=d):
        v=list(w)
        for _,a,b,m in g:v.append(value(m,v[a-1],v[b-1]))
        count+=witness_ok(residual,v)
    return cs+residual,count

def run():
    root=Path(__file__).parent/'results'
    jobs=[]
    for n in (64,256,1024):
        cs,ref=chain(n);jobs.append((f'nonlinear_chain',n,cs,ref))
    for k in (64,256,512):
        for kind in ('and','or','alternating'):
            n,cs,ref=wide(k,kind);jobs.append((f'wide_{kind}',n,cs,ref))
    for kind in ('and','or','alternating'):
        n,cs,ref=wide(512,kind,compact=True);jobs.append((f'tseitin_{kind}',n,cs,ref))
    for n,d in ((64,6),(256,8),(1024,10)):
        cs,ref=planted(n,d,25+n);jobs.append(('planted_circuit',n,cs,ref))
    # 128 disconnected 8-variable circuits, independent oracle product.
    cs,ref=chain(8);jobs.append(('nonlinear_replicas',1024,[tuple((abs(v)+8*j)*(1 if v>0 else -1) for v in c) for j in range(128) for c in cs],ref**128))
    extra=json.loads((root/'reference128.json').read_text())
    refs={(r['case'],r['n']):r['reference'] for r in extra}
    for j in json.loads((root/'orbit_benchmark.json').read_text()):
        if j['kernel']=='raw':
            jobs.append((j['case'],j['n'],j['clauses'],j['reference'] if j['reference'] is not None else refs.get((j['case'],j['n']))))
    results=[];rows=[]
    for i,(label,n,cs,ref) in enumerate(jobs):
        limits=Limits(max_work=500000,max_nodes=100000,max_cache=100000)
        out=solve_nonlinear(n,cs,limits=limits)
        assert out.status=='UNKNOWN_BUDGET' or ref is None or out.count==ref,(label,n,ref,out)
        verified=out.status!='UNKNOWN_BUDGET' and ref is not None
        row=dict(case=label,n=n,clauses=len(cs),status=out.status,verified=verified,count=out.count,reference=ref,**out.stats.__dict__,reason=out.reason)
        rows.append(row);results.append(dict(case=label,n=n,clauses=cs,reference=ref,result=out.as_dict(),limits=limits.__dict__))
        s=out.stats
        print(f'{label:24} n={n:4} {out.status:14} selected={s.selected:4} nonlinear={s.nonlinear:4} seeds={s.free_seeds:4} width={s.max_component_width:4} nodes={s.bdd_created:6} live={s.bdd_reachable:4} work={s.work:7} verified={verified}',flush=True)
    (root/'nonlinear_benchmark.json').write_text(json.dumps(results,indent=2)+'\n')
    with (root/'nonlinear_benchmark.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=tuple(rows[0]));w.writeheader();w.writerows(rows)
    print('COMPLETE',Counter((r['status'],r['verified']) for r in rows),flush=True)

if __name__=='__main__':run()
