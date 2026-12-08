"""Native H5-left / H6-right commuting diamonds at every H30 clock address.
Sew node and conjugate-node before reading a projective phase.
"""
from carrier import vertices,clocks,qmul,qsub,conj,G5,H,power,ONE
from sewn_geometry import catalogue as old,sewings,tau,phase
from holonomy_atlas import catalogue as incident
from collections import defaultdict,Counter
from functools import lru_cache
from itertools import combinations
@lru_cache(None)
def catalogue():
    words={};pairs={};families=defaultdict(set);counts=Counter()
    def put(Q,src,word):
        t=phase(Q)
        if t is None:return None
        key=abs(t)
        counts[word]+=1;families[word].add(key)
        if key not in words:words[key]=dict(t=t,q=Q,source=src,word=word)
        return t
    def pair(a,b,src,kind):
        if a is None or b is None or abs(a)==abs(b):return
        key=tuple(sorted((abs(a),abs(b))))
        if key not in pairs:pairs[key]=dict(t=(a,b),source=src,kind=kind)
    V=vertices();ix={v:i for i,v in enumerate(V)}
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
                    # A: incoming rail comparison, B: outgoing rail
                    # comparison, C: diagonal comparison.
                    # Higher-order comparisons join ONLY words on this diamond.
                    raw=(('incoming',A),('outgoing',B),('diagonal',C),
                         ('rail_transport',qmul(A,conj(B))),
                         ('rail_compose',qmul(A,B)),
                         ('diagonal_in',qmul(C,conj(A))),
                         ('diagonal_out',qmul(C,conj(B))))
                    for sew in sewings():
                        src=dict(clock=ci,tick=k,node=ix[q],left_step=i,right_step=j,sewing=sew,diamond=[ix[z] for z in (q,a,b,d)])
                        out={}
                        for name,Q in raw:
                            Qs=tau(Q,*sew)
                            u=put(qmul(Q,Qs),src,name+'+')
                            v=put(qmul(Q,conj(Qs)),src,name+'-')
                            pair(u,v,src,name+'-twins')
                            out[name]=(u,v)
                        # Compare incoming/outgoing and diagonal transport
                        # with their own source, not unrelated trace classes.
                        for n,m in [('incoming','outgoing'),('incoming','diagonal'),('outgoing','diagonal'),('rail_transport','rail_compose'),('diagonal_in','diagonal_out')]:
                            for s in (0,1):pair(out[n][s],out[m][s],src,n+'-'+m+'-'+str(s))
    return dict(words=tuple(words.values()),pairs=tuple(dict(id=i,**r) for i,r in enumerate(pairs.values())),
                families={f:dict(traces=len(v),sources=counts[f]) for f,v in families.items()})
def new_catalogue():
    B=old();I=incident();D=catalogue()
    w={abs(v['t']) for C in (B,I) for v in C['words']}
    p={tuple(sorted(map(abs,v['t']))) for C in (B,I) for v in C['pairs']}
    return dict(words=tuple(v for v in D['words'] if abs(v['t']) not in w),
                pairs=tuple(v for v in D['pairs'] if tuple(sorted(map(abs,v['t']))) not in p))
if __name__=='__main__':
    import json
    C=catalogue();N=new_catalogue()
    print(json.dumps(dict(families=C['families'],total_traces=len(C['words']),total_pairs=len(C['pairs']),new_traces=len(N['words']),new_pairs=len(N['pairs'])),indent=2))
