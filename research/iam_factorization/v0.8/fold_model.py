"""Rigorous lower/upper bounds on retained indices and leaf count.
For each parent index interval of t consecutive integers, every allowed
residue class modulo p receives either floor(t/p) or ceil(t/p) indices.
The bounds use only t and mask cardinalities, not factors.
"""
from functools import lru_cache

@lru_cache(maxsize=262144)
def bounds(t,counts,depth,minimum):
    if t<=0:return (0,0,0,0)
    if depth==0 or not counts or t<minimum:return t,t,1,1
    p,c=counts[0];lo=t//p;hi=(t+p-1)//p
    a=bounds(lo,counts[1:],depth-1,minimum)
    b=bounds(hi,counts[1:],depth-1,minimum)
    # Near a fold threshold, index count can decrease when t increases.
    # Instead of assuming monotonicity, take min and max of BOTH endpoints.
    # Every allowed child has one of these two exact lengths.
    return c*min(a[0],b[0]),c*max(a[1],b[1]),c*min(a[2],b[2]),c*max(a[3],b[3])

def model(lanes,prime_sets,L,H,depth,minimum):
    counts=tuple((p,len(S)) for p,S in prime_sets);out=[0,0,0,0]
    for lane in lanes:
        r,h=lane.residue,lane.period
        t=max(0,(H-r)//h+(r-L)//h+1)
        B=bounds(t,counts,depth,minimum)
        for j in range(4):out[j]+=B[j]
    return tuple(out)
