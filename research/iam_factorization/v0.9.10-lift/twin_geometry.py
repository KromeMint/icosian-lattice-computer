"""Exact twin ordered chord rotors on the four stored h30 clocks.
No factor or target input used by catalogue."""
from carrier import clocks,qsub,qmul,conj,qneg,mul,add,sub
from fractions import Fraction as F
from itertools import combinations
from math import gcd
from functools import lru_cache
Z=(0,0);I=(1,0)
def cg(x):return (x[0]+x[1],-x[1])
def norm(x):return x[0]*x[0]+x[0]*x[1]-x[1]*x[1]
def div(x,y):
    a,b=mul(x,cg(y));n=norm(y)
    return F(a,n),F(b,n)
def scale(x,n):return n*x[0],n*x[1]
def trace(x,y):
    a=mul(x,x);return div(scale(sub(a,y),2),add(a,y))
def finite(t):
    # trace of eta^k satisfies T_(k+1)=t*T_k-T_(k-1).
    a,b=(2,0),t
    for k in range(1,13):
        if b==(2,0):return k
        a,b=b,sub(mul(t,b),a)
    return None
def normalize(q):
    g=0
    for xy in q:
        for x in xy:g=gcd(g,x)
    if not g:return q
    q=tuple(tuple(x//g for x in xy) for xy in q)
    if next(x for xy in q for x in xy if x)<0:q=qneg(q)
    return q
def data(q):
    q=normalize(q);s=q[0];D=Z
    for v in q[1:]:D=add(D,mul(v,v))
    return s,D,q
def local(clock,t,step):
    x=qsub(clock[(t+step)%30],clock[t%30])
    y=qsub(clock[(t+2*step)%30],clock[(t+step)%30])
    return qmul(x,conj(y))
@lru_cache(None)
def catalogue():
    C=clocks();rows={};count=0;excluded=0
    # Two oriented consecutive chord pairs, on different clocks.
    # Fixed equal step within each carrier, 1..5 (native max fold hops used as
    # a parameter, not claiming all h30 tick steps equal geometric hops).
    # Common tick transport is simultaneous; relative phase 0..29 is complete.
    for step in range(1,6):
        for i,j in combinations(range(4),2):
            A=local(C[i],0,step)
            for phase in range(30):
                B=local(C[j],phase,step)
                for reverse in (False,True):
                    count+=1
                    Q=qmul(A,conj(B) if reverse else B);s,D,q=data(Q)
                    if s==Z or D==Z:excluded+=1;continue
                    t=trace(s,D)
                    if finite(t):excluded+=1;continue
                    # trace conjugate pair has identical norm-closure over
                    # rational N. Canonicalize by exact lexicographic key.
                    key=min(t,cg(t))
                    if key not in rows:rows[key]=dict(trace=key,s=s,D=D,q=q,step=step,clocks=(i,j),phase=phase,reverse=reverse,count=0)
                    rows[key]['count']+=1
    return tuple(rows[k] for k in sorted(rows)),count,excluded
if __name__=='__main__':
    rows,c,e=catalogue()
    print('twin words',c,'finite/degenerate',e,'nonfinite trace classes modulo conjugacy',len(rows))
    print('rational',sum(r['trace'][1]==0 for r in rows),'golden',sum(r['trace'][1]!=0 for r in rows))
    print('first',rows[:3])

@lru_cache(None)
def paired_plan():
    """First encounter in native clock/phase order; group orientation twins.
    All 34 trace classes once; a previously queried class is not recomputed."""
    rows,_,_=catalogue();keys={r['trace']:i for i,r in enumerate(rows)}
    seen=set();groups=[];C=clocks()
    for step in range(1,6):
        for i,j in combinations(range(4),2):
            A=local(C[i],0,step)
            for phase in range(30):
                B=local(C[j],phase,step);new=[]
                for reverse in (False,True):
                    s,D,q=data(qmul(A,conj(B) if reverse else B))
                    if s==Z or D==Z:continue
                    t=trace(s,D);k=min(t,cg(t))
                    if k in keys and k not in seen:
                        seen.add(k);new.append(dict(id=keys[k],s=s,D=D,q=q,reverse=reverse))
                if new:groups.append(dict(clocks=(i,j),step=step,phase=phase,channels=tuple(new)))
    assert len(seen)==len(rows)
    return tuple(groups)
