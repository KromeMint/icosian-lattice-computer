"""Replay known v0.9 public input(s); never reads witnesses."""
import argparse,json,resource
from math import isqrt
from pathlib import Path
from golden_fold import first_nonunit
p=argparse.ArgumentParser()
p.add_argument('id')
p.add_argument('--manifest',default='../v0.9/blind_inputs.json')
p.add_argument('--full-public-bound',action='store_true')
p.add_argument('--backend',choices=['python','gmp'],default='gmp')
a=p.parse_args()
m=json.loads(Path(a.manifest).read_text())
s=next(z for z in m['samples']+m['known_controls'] if z['id']==a.id)
N=s['N'];H=isqrt(N)+1
B=H if a.full_public_bound else min(H,s['max_width']**2)
r=first_nonunit(N,B,a.backend)
if r['status']=='FACTOR':
    assert 1<r['gcd']<N and N%r['gcd']==0
    r['cofactor']=N//r['gcd']
print(json.dumps(dict(id=a.id,full_public_bound=H,gap_bound=B,
                      peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,result=r)))
