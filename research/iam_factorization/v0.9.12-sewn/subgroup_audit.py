from sewn_geometry import *
from carrier import h24,co
from collections import Counter
import json
V=vertices();H=h24();subs=tuple(sorted({tuple(sorted(co(g,q) for q in H)) for g in V}))
assert len(subs)==5
rational=subs.index(tuple(sorted(H)));out=[]
for s in sewings():
    perm=tuple(subs.index(tuple(sorted(tau(q,*s) for q in h))) for h in subs)
    assert perm[rational]==rational and all(perm[perm[i]]==i for i in range(5))
    moved=[i for i,p in enumerate(perm) if i!=p];assert len(moved)==2
    out.append(dict(sewing=s,permutation=perm,swapped=moved))
assert len({tuple(x['swapped']) for x in out})==6
json.dump(dict(rational_group=rational,rows=out),open('subgroup_atlas.json','w'),indent=2)
print('PASS six sewings realize the six transpositions of the four non-rational H24 groups')
