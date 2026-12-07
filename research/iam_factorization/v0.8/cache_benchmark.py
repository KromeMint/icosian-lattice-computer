"""Sequential window replay, using previous v0.7 records only."""
from pathlib import Path
import sys,json,lzma
from statistics import median
from ratio_atlas import atlas
from paired_projection import lanes_for,masks
from benchmark_fresh import P24
from weighted_scan import scan as old
from weighted_scan_cached import scan as new
from weighted_factor import certificate
R=Path('../iam-factorization-v0_7')
if not R.exists():R=Path('../v0.7')
rows=[]
for i in range(3):
    raw=R/f'fold_{i}.json'
    r=json.loads(raw.read_text() if raw.exists() else lzma.decompress((R/f'logs/fold_{i}.json.xz').read_bytes()))
    N,k=r['N'],r['k'];cells={(c.m,c.n):c for c in atlas(N,k,63)}
    # Preselect the largest complete window (no factor hit).
    w=max((w for w in r['records'] if w['status']=='EXACT'),key=lambda w:w['indexed_span'])
    c=cells[w['m'],w['n']];ls=lanes_for(N,k,c,64,False);M=masks(N,k,c,P24,False)
    kw=dict(e=64,primes=P24,prime_masks=M,fold=6,fold_min=16384,window=0,index_cap=1<<35,trace=True,first=True)
    a=[];b=[]
    for j in range(3):
        for f,t in ((old,a),(new,b)) if j%2==0 else ((new,b),(old,a)):
            z=f(c.radicand,w['lo'],w['hi'],ls,lambda x,y:certificate(N,k,c,x,y),**kw)
            t.append(z)
        for key in ('status','factors','checks','indexed_span','covered_span','trace','fold_nodes','folded_classes'):
            assert a[-1][key]==b[-1][key]
    row=dict(trial=i,m=c.m,n=c.n,lo=w['lo'],hi=w['hi'],indexed_span=a[0]['indexed_span'],folded_classes=a[0]['folded_classes'],
             old_seconds=[z['elapsed_s'] for z in a],new_seconds=[z['elapsed_s'] for z in b],
             old_prep=[z['prep_s'] for z in a],new_prep=[z['prep_s'] for z in b])
    row['speedup']=median(row['old_seconds'])/median(row['new_seconds'])
    rows.append(row);print(row,flush=True)
Path('cache_benchmark.json').write_text(json.dumps(rows,indent=2)+'\n')
print('PASS all old/new counters and exact traces matched')
