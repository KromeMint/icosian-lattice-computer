from pathlib import Path
from hashlib import sha256
from rough_inputs import verify_prime
from signed_overlap import native_pair
from carrier import clocks
import json,csv
root=Path('../iam-factorization-v0_6')
if not root.exists():root=Path('../v0.6')
def load_json(p,compressed=None):
    if p.exists():return json.loads(p.read_text())
    import lzma
    return json.loads(lzma.decompress(compressed.read_bytes()))
W=json.loads((root/'random_blind_52/witnesses.json').read_text())['rows']
Q=json.loads((root/'rough_inputs.json').read_text())
W.append(next(r for r in Q if r['N']==13800305700235776994878964548601))
O=[load_json(root/f'random_blind_52/paired_{i}.json',root/f'random_blind_52/paired_{i}.json.xz') for i in range(2)]
O.append(next(r for r in load_json(root/'paired_results.json',root/'logs/paired_results_v0_6.json.xz') if r['N']==W[-1]['N']))
rows=[]
for i,(w,o) in enumerate(zip(W,O)):
    a=load_json(Path(f'fold_{i}.json'),Path(f'logs/fold_{i}.json.xz'))
    p,q,N=w['p'],w['q'],w['N']
    assert a['status']=='FOUND' and a['N']==N==o['N']==p*q and a['factors']==[[p,q]]
    assert all(verify_prime(z,w['certificate'][str(z)]) for z in (p,q))
    assert a['promise']==False and a['indexed_span']<=1<<35
    assert a['indexed_span']==sum(z['indexed_span'] for z in a['records'])
    assert a['checks']==sum(z['checks'] for z in a['records'])
    f=a['records'][-1];m,n,s=f['m'],f['n'],f['scale']
    x=(m*p+n*q)//s;y=(m*p-n*q)//s
    assert x*x-y*y==f['radicand']==4*m*n*N//(s*s)
    assert (s*(x+y))//(2*m)==p and (s*(x-y))//(2*n)==q
    assert f['lo']<=x<=f['hi']
    c,j=divmod(x%120,30)
    rows.append(dict(trial=a['trial'],N=N,p=p,q=q,old_status=o['status'],old_index=o['indexed_span'],
                     new_status=a['status'],new_index=a['indexed_span'],reduction_pct=100*(1-a['indexed_span']/o['indexed_span']),
                     old_checks=o['checks'],new_checks=a['checks'],old_seconds=o['elapsed_s'],new_seconds=a['elapsed_s'],
                     m=m,n=n,s=s,x=x,y=y,clock=c,phase=j))
    print(rows[-1])
with open('results.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('PASS three blind factor certificates; original primality certificates, exact coordinate inversions and cumulative budgets verified')
