"""Uncollapsed golden phase rails from native holonomy motifs.
The rho trace and sigma(rho) are represented by a single golden pair;
the exact field norm later tests both embeddings without assuming equality.
"""
from carrier import vertices,clocks,qmul,qsub,conj,G5,H,power,ONE
from twin_geometry import data,trace,finite,cg,Z
from holonomy_atlas import geometry
from functools import lru_cache
from collections import defaultdict

def canonical(t):
    u=cg(t)
    return min(t,u,tuple(-x for x in t),tuple(-x for x in u))
@lru_cache(None)
def catalogue():
    words={};families=defaultdict(set)
    def put(Q,src,word):
        s,D,q=data(Q)
        if s==Z or D==Z:return
        t=trace(s,D)
        if t[1]==0 or finite(t):return
        key=canonical(t);families[word].add(key)
        if key not in words:words[key]=dict(t=t,s=s,D=D,q=q,source=src,word=word)
    V,idx,O,sets,intersections,fs=geometry()
    for family,motifs in fs.items():
        for (g,h),incidence in sorted(motifs.items()):
            gh,hg=qmul(g,h),qmul(h,g)
            A=qmul(qsub(g,ONE),conj(qsub(h,ONE)))
            B=qmul(qsub(gh,g),conj(qsub(hg,h)))
            C=qsub(gh,hg)
            src=dict(family=family,anchor=idx[ONE],g=idx[g],h=idx[h],orders=[O[g],O[h]],**incidence)
            for name,Q in [('origin',A),('terminal',B),('gap',C),('transport',qmul(A,conj(B))),('compose',qmul(A,B)),('diagonal_comparison',qmul(C,conj(A)))]:put(Q,src,name)
    left=[power(G5,i) for i in range(1,5)]
    right=[power(H,j) for j in range(1,6)]
    for ci,c in enumerate(clocks()):
        for k,q in enumerate(c):
            for i,g in enumerate(left,1):
                for j,h in enumerate(right,1):
                    a=qmul(g,q);b=qmul(q,h);d=qmul(a,h)
                    assert d==qmul(g,b)
                    A=qmul(qsub(a,q),conj(qsub(b,q)))
                    B=qmul(qsub(d,b),conj(qsub(d,a)))
                    C=qmul(qsub(d,q),conj(qsub(a,b)))
                    src=dict(family='commuting_diamond',clock=ci,tick=k,node=idx[q],left_step=i,right_step=j,diamond=[idx[z] for z in (q,a,b,d)])
                    for name,Q in (('incoming',A),('outgoing',B),('diagonal',C),('rail_transport',qmul(A,conj(B))),('rail_compose',qmul(A,B)),('diagonal_in',qmul(C,conj(A))),('diagonal_out',qmul(C,conj(B)))):
                        put(Q,src,name)
    return dict(words=tuple(words.values()),families={k:len(v) for k,v in families.items()})
if __name__=='__main__':
    from twin_geometry import catalogue as old
    B={canonical(w['trace']) for w in old()[0] if w['trace'][1]}
    C=catalogue();print('golden rails',len(C['words']),'new against v0.9.9',sum(canonical(w['t']) not in B for w in C['words']),'families',C['families'])
