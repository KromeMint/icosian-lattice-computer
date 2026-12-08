from terminal_lazy import StreamQuery
from scheduler import Query,SPECS
from random import Random
rng=Random(1137);ct=0
for z in SPECS:
    for i in range(100):
        n=rng.randrange(11,2**60)|1
        q=Query(n,z);q2=StreamQuery(n,z)
        e=rng.getrandbits(rng.randrange(0,2048))
        assert q.power(q.base,e)==q2.power(q2.base,e);ct+=1
print('PASS',ct,'stream power comparisons')
