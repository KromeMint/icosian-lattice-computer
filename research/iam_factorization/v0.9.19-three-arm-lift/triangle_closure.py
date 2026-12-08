"""Retain all three ordered quaternion chord words, not independent trace pairs."""
from carrier import vertices,ONE,Z,qneg,qsub,qmul,conj,dot4,mul,add,sub
from twin_geometry import data,trace,finite,cg
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
from time import perf_counter
import json
V=vertices();IX={v:i for i,v in enumerate(V)}
X=[r for r in V if r not in (ONE,qneg(ONE)) and dot4(ONE,r)!=Z]
O=[u for u in V if dot4(ONE,u)==Z]
def sumsq(xs):
    n=Z
    for v in xs:n=add(n,mul(v,v))
    return n
def audit():
    start=perf_counter();T={};count=0;finites=Counter();planes={};raws=set()
    for r in X:
        for u in O:
            e=qsub(u,ONE);f=qsub(r,u);d=qsub(r,ONE)
            A=qmul(d,conj(e));C=qmul(e,conj(f));B=qmul(d,conj(f))
            assert qmul(A,C)==qmul(qmul(e,conj(e)),B)
            assert A[1:]==conj(C)[1:] and B[1:]==C[1:]
            D=sumsq(C[1:])
            # All A,C,B lie in exactly the same quadratic plane, including
            # their signed imaginary parts. Coordinates use the common scale.
            vals=(A[0],C[0],B[0]);t=tuple(trace(s,D) for s in vals)
            x,y,z=t;lhs=sub(add(add(mul(x,x),mul(y,y)),mul(z,z)),mul(mul(x,y),z))
            assert lhs==(4,0)
            count+=1;finites[tuple(bool(finite(t0)) for t0 in t)]+=1
            src=dict(anchor=IX[ONE],target=IX[r],orthogonal_origin=IX[u])
            # Order and signs kept. Simultaneous field conjugation would
            # give the same norm-gcd, but retain all literal triples.
            k=t
            if k not in T:T[k]=dict(t=t,source=src,A=A,C=C,B=B,s=vals,D=D)
            raws.add((A,C,B))
    print('triangle motifs',count,'unique ordered raw three-words',len(raws),'unique literal trace triples',len(T),'finite pattern',dict(finites),'seconds',perf_counter()-start,flush=True)
    return dict(motifs=count,raw_triples=len(raws),trace_triples=len(T),rows=list(T.values()),finite_patterns=[(str(k),v) for k,v in finites.items()])
if __name__=='__main__':
    C=audit();Path('triangle_closure.json').write_text(json.dumps(C,default=str,separators=(',',':')))
