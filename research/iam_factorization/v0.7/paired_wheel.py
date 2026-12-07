"""Exact paired-residue lifting. Pure arithmetic; carrier addresses optional.
No external dependencies; bounded exhaustive search with explicit UNKNOWN.
"""
from dataclasses import dataclass,asdict
from math import gcd,isqrt
from time import perf_counter
from itertools import product
import argparse,json

def ceildiv(a,b):return -(-a//b)
def snap(lo,hi,r,m):
    a=lo+(r-lo)%m;b=hi-(hi-r)%m
    return (a,b) if a<=b else None

@dataclass
class Stats:
    states:int=0
    children:int=0
    max_depth:int=0
    exchange_duplicates:int=0
    hull_rejections:int=0
    singleton_tests:int=0
    solutions:int=0
    clock_transitions:int=0
    elapsed_s:float=0

def bounds(N,k):
    lo,hi=1<<(k-1),(1<<k)-1
    a=max(lo,ceildiv(N,hi));b=min(hi,isqrt(N))
    if a>b:return None
    c=max(lo,ceildiv(N,b));d=min(hi,N//a)
    return (a,b,c,d) if c<=d else None

def tighten(N,r,s,m,B,passes=2):
    """Sound interval hull, no assumptions about distribution of residues."""
    a,b,c,d=B
    for _ in range(passes):
        p=snap(max(a,ceildiv(N,d)),min(b,N//c),r,m)
        if p is None:return None
        a1,b1=p
        q=snap(max(c,ceildiv(N,b1)),min(d,N//a1),s,m)
        if q is None:return None
        c1,d1=q
        if a1*c1>N or b1*d1<N:return None
        if (a,b,c,d)==(a1,b1,c1,d1):break
        a,b,c,d=a1,b1,c1,d1
    return a,b,c,d

def lift(r,s,m,d,t):
    u=(d&1)^t
    z=d-t*s-u*r-t*u*m
    assert z%2==0
    return r+t*m,s+u*m,z//2,u

def solve(N,k,*,wheel=True,exchange=True,hull=True,max_states=1_000_000,trace=False):
    if k<2 or N<=0 or N%2==0:raise ValueError("odd positive N and k>=2 required")
    st=Stats();start=perf_counter();sol=set();trace_rows=[]
    m=30 if wheel else 2
    if gcd(N,m)!=1:raise ValueError("use trial small-prime handling before unit-wheel search")
    B=bounds(N,k)
    if B is None:return dict(status='EXACT',factors=[],stats=asdict(st),trace=[])
    Plo,Phi,Qlo,Qhi=B
    # Ordered baseline uses both full factor intervals; exchange constrains
    # the orientation only through an explicit check of BOTH residue mappings.
    orig=(1<<(k-1),(1<<k)-1,1<<(k-1),(1<<k)-1)
    stack=[];roots=set()
    for r in range(1,m):
        if gcd(r,m)!=1:continue
        s=N*pow(r,-1,m)%m;d=(N-r*s)//m
        if exchange and r>s:r,s=s,r
        key=(r,s,m,d,0)
        if key in roots:st.exchange_duplicates+=1;continue
        roots.add(key);stack.append(key)
    while stack:
        if st.states>=max_states:
            st.solutions=len(sol);st.elapsed_s=perf_counter()-start
            return dict(status='UNKNOWN_BUDGET',factors=sorted(sol),stats=asdict(st),trace=trace_rows)
        r,s,m,d,depth=stack.pop();st.states+=1;st.max_depth=max(st.max_depth,depth)
        if trace and len(trace_rows)<128:
            assert N==r*s+m*d
        # Test both orientations if canonical unordered residues are used.
        if exchange:
            pairs=((r,s),) if r==s else ((r,s),(s,r));R=B
        else:pairs=((r,s),);R=orig
        active=False;terminal=True
        for a,b in pairs:
            if hull:
                H=tighten(N,a,b,m,R)
            else:
                px=snap(R[0],R[1],a,m);qx=snap(R[2],R[3],b,m)
                H=(*px,*qx) if px and qx else None
            if H is None:continue
            active=True;pl,ph,ql,qh=H
            if pl==ph or ql==qh:
                st.singleton_tests+=1
                v=pl if pl==ph else ql
                z,rem=divmod(N,v)
                p,q=(v,z) if pl==ph else (z,v)
                if not rem and pl<=p<=ph and ql<=q<=qh and p%m==a and q%m==b:
                    sol.add(tuple(sorted((p,q))) if exchange else (p,q))
            else:terminal=False
        if not active:st.hull_rejections+=1;continue
        if terminal:continue
        children=set()
        for t in (0,1):
            a,b,e,u=lift(r,s,m,d,t)
            # Parent signed gap preserved under exchange.
            swapped=exchange and a>b
            if swapped:a,b=b,a
            child=(a,b,2*m,e,depth+1)
            if child in children:st.exchange_duplicates+=1;continue
            children.add(child);st.children+=1;st.clock_transitions+=1
            if trace and len(trace_rows)<128:
                trace_rows.append(dict(depth=depth,clock=2*t+u,phase=e%30,swapped=swapped,parity=d&1,old=[r,s,m,d],new=[a,b,2*m,e]))
        stack.extend(sorted(children,reverse=True))
    st.solutions=len(sol);st.elapsed_s=perf_counter()-start
    return dict(status='EXACT',factors=sorted(sol),stats=asdict(st),trace=trace_rows)

def wheel_trial(N,k,limit=1_000_000):
    B=bounds(N,k);start=perf_counter();tests=0;sol=[]
    if B:
        lo,hi,_,_=B
        for block in range(lo//30,hi//30+1):
            for r in (1,7,11,13,17,19,23,29):
                p=30*block+r
                if not lo<=p<=hi:continue
                if tests>=limit:return dict(status='UNKNOWN_BUDGET',factors=sol,tests=tests,elapsed_s=perf_counter()-start)
                tests+=1;q,rem=divmod(N,p)
                if not rem and B[2]<=q<=B[3]:sol.append((p,q))
    return dict(status='EXACT',factors=sol,tests=tests,elapsed_s=perf_counter()-start)

def main():
    p=argparse.ArgumentParser();p.add_argument('N',type=int);p.add_argument('k',type=int)
    p.add_argument('--max-states',type=int,default=1000000);p.add_argument('--binary',action='store_true')
    p.add_argument('--no-hull',action='store_true');p.add_argument('--ordered',action='store_true')
    p.add_argument('--trace',action='store_true');a=p.parse_args()
    print(json.dumps(solve(a.N,a.k,wheel=not a.binary,exchange=not a.ordered,
                           hull=not a.no_hull,max_states=a.max_states,trace=a.trace),indent=2))
if __name__=='__main__':main()
