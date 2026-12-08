"""Independent literal source/phase reconstruction and translation audit."""
from carrier import vertices,ONE,Z,qmul,qsub,conj,qneg,dot4
from sewn_geometry import phase,tau
from twin_geometry import trace,data,finite,cg
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import json
V=vertices()
def reconstruct(s,p=ONE):
    q,r,u=(V[s[k]] for k in ('anchor','target','orthogonal_origin'))
    assert q==ONE and q!=r and r!=qneg(q) and dot4(q,r)!=Z and dot4(q,u)==Z
    assert tuple(s['dot'])==dot4(q,r)
    a,b,c=(qmul(z,p) for z in (q,r,u))
    assert dot4(a,b)==dot4(q,r) and dot4(a,c)==Z
    D=qsub(b,a);U=qsub(c,a)
    if 'orthogonal_terminal' not in s:
        H=qsub(b,c)
        return dict(chord_leg=qmul(D,conj(U)),chord_return=qmul(D,conj(H)),branch_return=qmul(U,conj(H)))
    v=V[s['orthogonal_terminal']];assert u!=v and dot4(r,v)==Z
    d=qmul(v,p);assert dot4(b,d)==Z
    H=qsub(d,b);K=qsub(d,c)
    return dict(origin_leg=qmul(D,conj(U)),terminal_leg=qmul(D,conj(H)),
                outer_bridge=qmul(D,conj(K)),orthogonal_legs=qmul(U,conj(H)),
                cross_diagonal=qmul(qsub(d,a),conj(qsub(b,c))))
def tr(Q):
    s,D,q=data(Q);assert s!=Z and D!=Z
    t=trace(s,D);assert not finite(t)
    return t
def sewn(Q,S,sg):
    T=tau(Q,*S);return phase(qmul(Q,T if sg=='+' else conj(T)))
seen=set()
def audit(s):
    ref=reconstruct(s)
    k=tuple(s[x] for x in ('anchor','target','orthogonal_origin'))+(s.get('orthogonal_terminal'),)
    if k not in seen:
        for p in V:assert reconstruct(s,p)==ref
        seen.add(k)
    return ref
for pre in ('triangle','double','raw_pair'):
    C=json.loads(Path(pre+'_catalogue.json').read_text())
    for w in C['pairs']:
        s=w['source'];Q=audit(s);kind=w['kind']
        if pre=='raw_pair':
            a,b=kind.split('-');t,u=tr(Q[a]),tr(Q[b]);assert t[1]==u[1]==0
            assert (t[0],u[0])==tuple(map(F,w['t']))
        else:
            if kind.endswith('-twins'):
                a=b=kind[:-6];sg1,sg2='+','-'
            else:
                a,b,j=kind.split('-');sg1=sg2='+' if j=='0' else '-'
            assert (sewn(Q[a],s['sewing'],sg1),sewn(Q[b],s['sewing'],sg2))==tuple(map(F,w['t']))
    for w in C.get('direct_pairs',[]):
        Q=audit(w['source']);a,b=w['kind'].split('-')
        assert (tr(Q[a]),tr(Q[b]))==tuple(tuple(map(F,t)) for t in w['t'])
    print(pre,'verified',len(C['pairs']),'rational pairs',len(C.get('direct_pairs',[])),'direct golden/mixed pairs')
print('all 120 right translations independently verified for',len(seen),'retained source motifs')
print('target dot census',Counter(dot4(ONE,r) for r in V if r not in (ONE,qneg(ONE)) and dot4(ONE,r)!=Z))
