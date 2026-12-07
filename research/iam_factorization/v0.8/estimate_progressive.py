"""Model preregistered progressive windows, independent of witnesses.
No factor checks; bounds represent hypothetical completion of all windows.
"""
from pathlib import Path
from time import perf_counter
from ratio_atlas import atlas
from paired_projection import plan
from field_masks import masks
from fold_model import model
from benchmark_fresh import P24
from lane_index import ceildiv
import json
r=json.loads(Path('blind_input.json').read_text());N,k=r['N'],r['k'];ps=P24+(107,109,113,127)
P=plan(N,k,127,ps,64,7,False)
T=[(c,ls,tuple(sorted(masks(N,k,c,ps,False))),c.lo,max(1,ceildiv(1024*c.span,idx))) for _,c,ls,idx in P if idx]
output=[];total=[0]*4;windows=0
for wave in range(1,100):
    if not T:break
    R=[]
    for c,ls,M,lo,step in T:
        hi=min(c.hi,lo+step-1); B=model(ls,M,lo,hi,7,16384)
        for j in range(4):total[j]+=B[j]
        windows+=1
        if hi<c.hi:R.append((c,ls,M,hi+1,step*2))
    T=R;row=dict(wave=wave,windows=windows,index_lower=total[0],index_upper=total[1],leaf_lower=total[2],leaf_upper=total[3],unfinished_cells=len(T))
    output.append(row);print(row,flush=True)
Path('progressive_model.json').write_text(json.dumps(output,indent=2)+'\n')
