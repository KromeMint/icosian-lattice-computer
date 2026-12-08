#!/usr/bin/env python3
from benchmark_golden_navigation import run,fixture
from random import Random
from math import isqrt
rng=Random(202612081199)
for bits in (12,16,20,24,28,32):
    for _ in range(20):
        N,p,q=fixture(bits,rng)
        for mode in ('flat','phase','coarse'):
            a=run(N,p,q,mode);assert a['factor'] in (p,q)
        args=(isqrt(N)*16,100,8,2)
        a=run(N,p,q,'thin',args);b=run(N,p,q,'thin_gmp',args)
        assert a['factor']==b['factor'] and a['stats']==b['stats'] and a['witness']==b['witness']
print('120 blind small square-mode cases; 120 exact fixed-width/GMP thin-mode comparisons',flush=True)
