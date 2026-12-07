"""Public-N-only full-cell scan bounds across wider atlases.
This does not change, restart or steer the preregistered progressive run.
"""
from pathlib import Path
from time import perf_counter
from ratio_atlas import atlas
from paired_projection import lanes_for
from field_masks import masks
from fold_model import model
from benchmark_fresh import P24
import json
r=json.loads(Path('blind_input.json').read_text());N,k=r['N'],r['k'];ps=P24+(107,109,113,127)
out=[]
for Q in (127,191,255,383,511):
    s=perf_counter();a=[0,0,0,0];nc=span=0;peak=0
    for c in atlas(N,k,Q):
        if not c.span:continue
        ls=lanes_for(N,k,c,64,False);M=masks(N,k,c,ps,False)
        B=model(ls,tuple(sorted(M)),c.lo,c.hi,7,16384)
        for j in range(4):a[j]+=B[j]
        nc+=1;span+=c.span;peak=max(peak,B[3])
    row=dict(Q=Q,cells=nc,span=span,index_lower=a[0],index_upper=a[1],leaf_lower=a[2],leaf_upper=a[3],peak_leaf_upper=peak,elapsed_s=perf_counter()-s)
    out.append(row);print(row,flush=True)
Path('wider_plan.json').write_text(json.dumps(out,indent=2)+'\n')
