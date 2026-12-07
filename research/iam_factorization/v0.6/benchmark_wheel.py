from random import Random
from math import isqrt,gcd
from pathlib import Path
import json,csv
from paired_wheel import solve,wheel_trial

def prime(n):
    if n<2:return False
    if n%2==0:return n==2
    return all(n%d for d in range(3,isqrt(n)+1,2))
def pair(k,rng):
    ps=[]
    while len(ps)<2:
        p=rng.randrange(1<<(k-1),1<<k)|1
        if p not in ps and prime(p):ps.append(p)
    return tuple(sorted(ps))
def run():
    rng=Random(20261207);jobs=[]
    # Same prior probes (not used to tune recurrence) and independent new random widths.
    for k,p,q in ((9,281,487),(12,2437,3413),(13,0,0),(16,0,0),(18,0,0),(20,0,0),(22,0,0),(24,0,0)):
        for trial in range(1 if p else 3):
            a,b=(p,q) if p else pair(k,rng);jobs.append((k,trial,a,b))
    rows=[]
    for k,trial,p,q in jobs:
        N=p*q
        modes=[('binary',dict(wheel=False,exchange=True,hull=True)),
               ('wheel',dict(wheel=True,exchange=True,hull=True))]
        if k<=16:
            modes += [('wheel-ordered',dict(wheel=True,exchange=False,hull=True)),('wheel-no-hull',dict(wheel=True,exchange=True,hull=False))]
        for m,kw in modes:
            o=solve(N,k,max_states=500000,**kw)
            if o['status']=='EXACT':
                expected=[(p,q),(q,p)] if m=='wheel-ordered' else [(p,q)]
                assert sorted(o['factors'])==expected,(k,trial,m,o)
            else:assert all(a*b==N for a,b in o['factors'])
            row=dict(k=k,N=N,trial=trial,p=p,q=q,mode=m,status=o['status'],factors=o['factors'],**o['stats'])
            rows.append(row);print(f'{k:2} {trial} {N:15} {m:14} {o["status"]:14} states={o["stats"]["states"]:7} tests={o["stats"]["singleton_tests"]:7} seconds={o["stats"]["elapsed_s"]:.4f}',flush=True)
        w=wheel_trial(N,k,500000)
        if w['status']=='EXACT':assert w['factors']==[(p,q)]
        rows.append(dict(k=k,N=N,trial=trial,p=p,q=q,mode='wheel-trial',status=w['status'],factors=w['factors'],states=None,singleton_tests=w['tests'],elapsed_s=w['elapsed_s']))
        print(f'{k:2} {trial} {N:15} {"wheel-trial":14} {w["status"]:14} tests={w["tests"]:7} seconds={w["elapsed_s"]:.4f}',flush=True)
        Path(__file__).with_name('wheel_benchmark.json').write_text(json.dumps(rows,indent=2)+'\n')
        cols=sorted(set().union(*(i.keys() for i in rows)))
        with Path(__file__).with_name('wheel_benchmark.csv').open('w',newline='') as f:
            wr=csv.DictWriter(f,fieldnames=cols);wr.writeheader();wr.writerows(rows)
if __name__=='__main__':run()
