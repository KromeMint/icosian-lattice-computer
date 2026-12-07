from random import Random
from weighted_scan_cached import fold_lanes,index_bounds
from compressed_phase import Lane
from fold_model import model
from ratio_atlas import atlas
from paired_projection import lanes_for
from field_masks import masks
from benchmark_fresh import P24
from pathlib import Path
from time import perf_counter
import json
rng=Random(2026120756)
for i in range(300):
    L=rng.randrange(1,20000);H=L+rng.randrange(1,500000)
    lanes=tuple(Lane(r,120) for r in rng.sample(range(120),rng.randrange(1,8)))
    ps=tuple((p,frozenset(rng.sample(range(p),rng.randrange(1,p+1)))) for p in (7,11,13,17))
    depth=rng.randrange(1,5);minimum=rng.randrange(1,1000)
    a,b,c,d=model(lanes,ps,L,H,depth,minimum)
    exact,n=fold_lanes(lanes,ps,L,H,depth,minimum)
    total=sum(v-u+1 for r,h,j in exact for u,v in [index_bounds(r,h,L,H)])
    assert a<=total<=b and c<=len(exact)<=d,(a,total,b,c,len(exact),d)
print('PASS 300 exact fold-tree bound checks')
r=json.loads(Path('blind_input.json').read_text());N,k=r['N'],r['k'];ps=P24+(107,109,113,127)
out=[]
for Q in (63,95,127,191):
    s=perf_counter();a=[0,0,0,0];nc=0;span=0
    for cell in atlas(N,k,Q):
        if not cell.span:continue
        ls=lanes_for(N,k,cell,64,False);M=masks(N,k,cell,ps,False)
        B=model(ls,tuple(sorted(M)),cell.lo,cell.hi,7,16384)
        for j in range(4):a[j]+=B[j]
        nc+=1;span+=cell.span
    row=dict(Q=Q,cells=nc,span=span,index_lower=a[0],index_upper=a[1],leaf_lower=a[2],leaf_upper=a[3],elapsed_s=perf_counter()-s)
    out.append(row);print(row,flush=True)
Path('fold_model.json').write_text(json.dumps(out,indent=2)+'\n')
