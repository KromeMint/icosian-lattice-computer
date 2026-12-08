"""Fixed full-E vs phase-preserving seed schedule on earlier unstructured benchmarks.
No truth-factor data enters the solver. All manifest composites are retained.
"""
from branch_lift import E,V2,V3,REL,traces,mod
from twin_fold import Ring
from cross_phase import tpower
from math import gcd,prod
from time import perf_counter
from collections import Counter
from pathlib import Path
import json,multiprocessing as mp
def run(x):
    n=x['N'];G=Ring(n,(0,0));start=perf_counter();cache={};ledger=[];full=[];branch=[]
    def powered(t,p):
        k=E//p**(V2 if p==2 else V3);key=(t,p)
        if key in cache:return cache[key]
        seq=[tpower(G,mod(t,n),k)]
        for _ in range(V2 if p==2 else V3):seq.append(tpower(G,seq[-1],p))
        cache[key]=seq;return seq
    def test(i,label,k,a,b):
        vals={'t_minus_2':G.ks(a,(2,0)),'t_plus_2':G.ka(a,(2,0)),
                  'u_minus_2':G.ks(b,(2,0)),'u_plus_2':G.ka(b,(2,0)),
                  'difference':G.ks(a,b),'sum':G.ka(a,b)}
        ds={name:[G.kgcd(z),gcd(gcd(*z),n)] for name,z in vals.items()}
        ledger.append(dict(relation=i,stage=label,exponent_divisor=E//k,checks=ds))
        for name,gg in ds.items():
            for g,d in zip(('norm','content'),gg):
                if 1<d<n:
                    assert n%d==0
                    hit=dict(relation=i,stage=label,exponent_divisor=E//k,expression=name,gcd_kind=g,factor=d)
                    (full if k==E else branch).append(hit)
    for i,r in enumerate(REL):
        t,u=traces(r);d=gcd(prod(v.denominator for z in (t,u) for v in z)*10,n)
        if 1<d<n:
            full.append(dict(relation=i,method='denominator',factor=d));continue
        if d==n:continue
        for p,v in ((2,V2),(3,V3)):
            a,b=powered(t,p),powered(u,p)
            for j in range(v+(p==2)):
                k=E//p**(v-j);test(i,f'{p}^{j}',k,a[j],b[j])
    return x|dict(full_hits=full,branch_hits=branch,full_recovered=bool(full),branch_recovered=bool(branch),seconds=perf_counter()-start,ledger=ledger)
if __name__=='__main__':
    a=json.loads(Path('../baseline/inputs.json').read_text())['samples']
    b=json.loads(Path('../v0.9.13-phase-proof/fresh_manifest.json').read_text())
    d=[dict(group='rough',id=x['id'],N=x['N'],bits=x['bits']) for x in a]+[dict(group='fresh_composite',id='fresh_'+str(i),N=x['N'],bits=x['bits']) for i,x in enumerate(b) if not x['truth']]
    print('manifest sizes',dict(Counter((x['group'],x['bits']) for x in d)),flush=True)
    t=perf_counter();out=[]
    with mp.get_context('fork').Pool(8) as pool:
        for x in pool.imap_unordered(run,d):
            out.append(x)
            if len(out)%8==0 or x['group']=='fresh_composite' or (x['branch_recovered'] and not x['full_recovered']):
                print('complete',len(out),x['id'],x['bits'],'full',x['full_recovered'],'branch',x['branch_recovered'],'s',round(x['seconds'],3),flush=True)
            Path('branch_replay_results.json').write_text(json.dumps(out,separators=(',',':')))
    for g in set(x['group'] for x in out):
        rows=[x for x in out if x['group']==g];print(g,'results',dict(Counter((x['full_recovered'],x['branch_recovered']) for x in rows)),flush=True)
    print('wall seconds',perf_counter()-t,flush=True)
