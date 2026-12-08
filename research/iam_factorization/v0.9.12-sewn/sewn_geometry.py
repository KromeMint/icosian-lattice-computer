"""Conjugate-node rails sewn before ordered chord construction.
Source addresses are sorted carrier clocks, not external viewer labels."""
from carrier import vertices,clocks,qsub,qmul,conj,neg,scale,G5,H
from twin_geometry import cg,data,trace,finite,local,Z
from itertools import combinations
from collections import Counter
from functools import lru_cache

def sigma(q):return tuple(cg(x) for x in q)
def tau(q,i,j,sgn):
    q=sigma(q);a=list(q);a[i]=scale(q[j],sgn);a[j]=scale(q[i],sgn);a[6-i-j]=neg(q[6-i-j]);return tuple(a)
def sewings():
    return tuple((i,j,s) for i,j in combinations((1,2,3),2) for s in (-1,1))
def phase(q):
    s,D,v=data(q)
    if s==Z or D==Z:return None
    t=trace(s,D)
    if finite(t):return None
    assert t[1]==0
    return t[0]

@lru_cache(None)
def catalogue():
    # First actual representative per exact rational trace; retain geometry.
    # Pair channels from the SAME sewn local motif, not arbitrary all-pairs.
    words={};pairs={};counts=Counter();families={}
    def add(f,q,src):
        t=phase(q)
        if t is None:return None
        counts[f]+=1;families.setdefault(f,set()).add(t)
        if t not in words:words[t]=dict(t=t,q=q,family=f,source=src)
        return t
    def pair(a,b,src,kind):
        if a is None or b is None:return
        # M>=2 even: powering eigenphase -g yields same terminal trace.
        key=tuple(sorted((abs(a),abs(b))))
        if key[0]==key[1]:return
        if key not in pairs:pairs[key]=dict(t=(a,b),source=src,kind=kind)
    for sew in sewings():
        f=lambda q:tau(q,*sew)
        for v in vertices():add('bridge',qsub(v,f(v)),dict(sew=sew,node=vertices().index(v)))
        for ci,c in enumerate(clocks()):
            for n in range(30):
                q=c[n];b=qsub(q,f(q));t0=phase(b)
                for h in range(1,6):
                    r=c[(n+h)%30];d=qsub(r,q);e=f(d);bn=qsub(r,f(r));A=local(c,n,h)
                    src=dict(sew=sew,clock=ci,tick=n,step=h)
                    t1=add('rail_edge',qmul(d,conj(e)),src)
                    t2=add('bridge_step',qmul(b,conj(bn)),src)
                    t3=add('local_word_plus',qmul(A,f(A)),src)
                    t4=add('local_word_minus',qmul(A,conj(f(A))),src)
                    pair(t3,t4,src,'orientation_twins')
                    pair(t1,t2,src,'edge_bridge')
                    pair(t0,t2,src,'node_bridge')
    # Sign alias compression for even M only; keep literal provenance.
    seen=set();ws=[]
    for t,r in sorted(words.items()):
        if abs(t) not in seen:seen.add(abs(t));ws.append(r)
    return dict(raw=words,words=tuple(ws),pairs=tuple(dict(id=i,**r) for i,r in enumerate(pairs.values())),counts=counts,families=families)

if __name__=='__main__':
    c=catalogue()
    print('raw',len(c['raw']),'sign-compressed',len(c['words']),'paired motifs',len(c['pairs']))
    print('family',[(k,len(v),c['counts'][k]) for k,v in c['families'].items()])
    print('pair classes',Counter(x['kind'] for x in c['pairs']))
