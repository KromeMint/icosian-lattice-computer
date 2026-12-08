from math import isqrt,gcd
from random import Random
from engine import solve
from collections import Counter
from golden import fib_pair

def oracle(n):
    return all(n%d for d in range(2,isqrt(n)+1))
def check(z):
    n=z["N"];truth=oracle(n)
    if z["status"]=="FACTOR":
        assert not truth and 1<z["factor"]<n and z["factor"]*z["cofactor"]==n
        if "witness_gap" in z:assert gcd(fib_pair(z["witness_gap"],n)[0],n)==z["factor"]
    elif z["status"]=="PRIME":assert truth
    else:assert z["status"] in ("UNKNOWN_GAP_BUDGET","UNKNOWN_FAMILY_BUDGET")
    a,b=0,1
    for i in range(z["examined_prefix"]):
        a,b=b,(a+b)%n
        assert gcd(a,n)==1
    if "common_rank" in z:assert z["examined_prefix"]==z["common_rank"]-1 and fib_pair(z["common_rank"],n)[0]==0
counts=Counter()
for n in range(2,20001):
    z=solve(n);check(z);assert z["status"] in ("PRIME","FACTOR")
    counts[z["status"]]+=1
print("PASS all 19999 complete integer classifications:",dict(counts))
rng=Random(20261208)
for i in range(2500):
    n=rng.randrange(2,20001)
    check(solve(n,max_width=rng.randrange(1,8),max_gaps=rng.randrange(1,30),max_family_checks=rng.randrange(0,4)))
print("PASS 2500 bounded classification variants")
for n in (4181,5777,10877,13201,15251,64079,64681,67861,75077,97921):
    z=solve(n);assert z["status"]=="FACTOR" and z["method"]=="common_family_divisor",z
assert solve(4181,max_family_checks=0)["status"]=="UNKNOWN_FAMILY_BUDGET"
print("PASS all 10 same-family composites; explicit family-budget stop")
