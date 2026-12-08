from math import isqrt
from random import Random
from ratio_atlas import atlas
import json
from pathlib import Path
r=Random(5608)
cases=[(a*b,k,Q) for k,Q in [(8,3),(10,7),(14,15),(18,31)] for _ in range(25) for a,b in [(r.randrange(1<<(k-1),1<<k)|1,r.randrange(1<<(k-1),1<<k)|1)]]
d=json.loads(Path('blind_input.json').read_text())
cases += [(d['N'],d['k'],Q) for Q in (127,191,255,383,511)]
count=0
for N,k,Q in cases:
    root=isqrt(N)+1
    cs=atlas(N,k,Q)
    for c in cs:
        if c.span:
            assert (c.span-1)*4*c.scale*c.n*(Q+1)**2<=root
            count+=1
    span=sum(c.span for c in cs)
    assert 4*(Q+1)*span<=4*(Q+1)*(1+Q*(Q+1)//2)+root
print('PASS',len(cases),'atlases;',count,'nonempty cell bounds; all aggregate bounds')
