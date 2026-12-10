#!/usr/bin/env python3
"""Full occupancy independent payload control for the V20 geometric pool."""
from pool_v20 import Pool
from random import Random
from collections import Counter


def controls():
    rng=Random(30030);checks=0
    for plates in (1,2):
        p=Pool(plates);p.active=plates
        for trial in range(12):
            owners=list(range(120));rng.shuffle(owners);records=[]
            # First fill one slice per anchor; then fill a second slice per anchor.
            for layer in range(plates):
                for x in owners:
                    owner=(layer,x);b=p.reserve(x,(1,),(owner,))[0]
                    assert b==(layer*120+x,)
                    digits=tuple(rng.randrange(-(1<<27),1<<27) for _ in range(8))
                    p.write(b,owner,(digits,));records.append((b,owner,digits))
            assert p.used==120*plates
            before=tuple(p.cells);assert p.reserve(0,(1,),(('extra',),)) is None
            assert tuple(p.cells)==before
            rng.shuffle(records)
            for b,owner,digits in records:
                assert p.read(b,owner)==(digits,);checks+=1
            for b,owner,digits in records:p.free(b,owner)
            p.check();assert not p.used
        print('FULL_POOL',plates,'plates',120*plates,'simultaneous cells',120*plates*224,'payload bits',12,'independent fill/read/drain cycles')
    p=Pool(1);support=[set(row) for row in p.order]
    print('OVERLAP',sorted(Counter(len(a&b) for a in support for b in support).items()))
    print('CHECKS',checks,'independent full-occupancy digit reads; no mismatches')
if __name__=='__main__':controls()
