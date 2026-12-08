"""Enumerate exact ordered carrier triangle planes; no target-dependent choice."""
from carrier import vertices,h24,ONE,qsub,dot4
from collections import Counter
from math import gcd,isqrt
from functools import lru_cache

@lru_cache(None)
def catalogue():
    rows={};V=vertices();H=h24()
    for q in V:
        for r in V:
            x=qsub(q,ONE);y=qsub(r,ONE)
            a,b,c=dot4(x,x),dot4(y,y),dot4(x,y)
            if any(t[1] for t in (a,b,c)):continue
            D=a[0]*b[0]-c[0]*c[0]
            if D<=0 or c[0]==0:continue
            for d in range(abs(c[0]),0,-1):
                if c[0]%d==0 and D%(d*d)==0:
                    s=abs(c[0])//d;D//=d*d;break
            key=(s,D)
            if key not in rows:rows[key]=dict(s=s,D=D,count=0,h24_count=0,example=[q,r])
            row=rows[key];row['count']+=1
            row['h24_count']+=q in H and r in H
    return [rows[k] for k in sorted(rows)]

def mul_exact(x,y,D):
    a,b=x;c,d=y;return a*c-D*b*d,a*d+b*c
def finite_order(s,D):
    # eta=(s+beta)^2/(s^2+D) ; test root-of-unity powers 1..12 exactly
    p=(1,0);den=1;u=(s*s-D,2*s);Q=s*s+D
    for k in range(1,13):
        p=mul_exact(p,u,D);den*=Q
        if p==(den,0):return k
    return None

@lru_cache(None)
def arms():
    # First nonfinite rotor per D, ordered by D. Independent of N.
    rows=catalogue();out={}
    for row in rows:
        s,D=row['s'],row['D']
        if finite_order(s,D) is None and D not in out:out[D]=(s,D)
    return tuple(out[D] for D in sorted(out))
