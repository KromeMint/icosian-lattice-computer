"""After the blind run only: certify location/coverage of the recovered pair."""
from fractions import Fraction
from pathlib import Path
import json
from paired_projection import plan
from benchmark_fresh import P24
from lane_index import ceildiv
r=json.loads(Path('paired_result.json').read_text());N,k=r['N'],r['k']
p,q=json.loads(Path('brent_result.json').read_text())['factors'][0]
assert p*q==N and r['status']=='UNKNOWN_INDEX_BUDGET' and r['factors']==[]
t=Fraction(q,p);P=plan(N,k,127,P24+(107,109,113,127),64,7,False)
C=[(j,c,idx) for j,(_,c,ls,idx) in enumerate(P,1) if c.ratio_lo<=t<=c.ratio_hi]
assert len(C)==1
rank,c,idx=C[0];m,n,s=c.m,c.n,c.scale
x=(m*p+n*q)//s;y=(m*p-n*q)//s
assert s*x==m*p+n*q and s*y==m*p-n*q and x*x-y*y==c.radicand
assert c.lo<=x<=c.hi
base=max(1,ceildiv(1024*c.span,idx));lo=c.lo;step=base;wave=1
while x>min(c.hi,lo+step-1):
    lo+=step;step*=2;wave+=1
records=[a for a in r['records'] if (a['m'],a['n'],a['scale'])==(m,n,s)]
assert all(not a['lo']<=x<=a['hi'] for a in records)
assert wave>r['waves']
d=dict(m=m,n=n,scale=s,x=x,y=y,cell_lo=c.lo,cell_hi=c.hi,cell_span=c.span,base_step=base,plan_rank=rank,
       planned_wave=wave,actual_wave=r['waves'],last_cell_window=records[-1],certificate='true coordinate outside every recorded window of its unique admissible ratio cell')
print(json.dumps(d,indent=2))
