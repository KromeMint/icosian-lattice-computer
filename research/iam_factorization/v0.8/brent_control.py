"""Independent batched-GCD Pollard-Brent rho control.
No known factors or equal-width assumptions supplied.
"""
from math import gcd
from random import Random
from time import perf_counter

def brent(N,limit=20_000_000,batch=128):
    if N<4 or limit<0 or batch<=0:raise ValueError('invalid input')
    start=perf_counter();steps=0;gcds=0;rng=Random(N+193)
    def result(d):
        return dict(status='FOUND' if 1<d<N else 'UNKNOWN_BUDGET',
                    factors=[tuple(sorted((d,N//d)))] if 1<d<N else [],
                    steps=steps,gcds=gcds,elapsed_s=perf_counter()-start)
    if N%2==0:return result(2)
    while steps<limit:
        y=rng.randrange(1,N);c=rng.randrange(1,N);r=1;g=1
        while g==1 and steps<limit:
            x=y
            for _ in range(min(r,limit-steps)):
                y=(y*y+c)%N;steps+=1
            k=0
            while k<r and g==1 and steps<limit:
                ys=y;Q=1
                for _ in range(min(batch,r-k,limit-steps)):
                    y=(y*y+c)%N;steps+=1;Q=Q*abs(x-y)%N
                g=gcd(Q,N);gcds+=1;k+=batch
            r*=2
        if g==N:
            # Recover the individual collision from the final batch.
            g=1
            while g==1 and steps<limit:
                ys=(ys*ys+c)%N;steps+=1
                g=gcd(abs(x-ys),N);gcds+=1
        if 1<g<N:return result(g)
    return result(0)
