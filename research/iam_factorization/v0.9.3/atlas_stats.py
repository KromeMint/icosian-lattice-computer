from lift_atlas import *
from statistics import median
from pathlib import Path
import json
ps=primes(2000)
rows={}
for name in ('clock30','prime200'):
    m,_=scale(name);cs=[];ones=0
    for p in ps[200:]:
        L=rank_small(p);e=gcd(L,m);cs.append(e);ones+=L==e
    rows[name]=dict(test_primes=len(cs),min_prime=ps[200],max_prime=ps[-1],median_contraction=median(cs),no_contraction=sum(e==1 for e in cs),lifted_period_one=ones,ge_10=sum(e>=10 for e in cs),ge_100=sum(e>=100 for e in cs))
print(json.dumps(rows,indent=2))
Path('atlas_out_of_sample.json').write_text(json.dumps(rows,indent=2)+'\n')
