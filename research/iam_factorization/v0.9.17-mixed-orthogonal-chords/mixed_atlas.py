"""Orthogonal branch *inside* an arbitrary nonorthogonal chord.

Right translation preserves raw ordered chord products exactly:
((a-b)q)*conj((c-d)q)=(a-b)*conj(c-d), since q is unit.
Thus anchor ONE represents all 120 origins without discarding a raw phase.
Both endpoints are freely selected except coincidence, antipodes and
orthogonality of the compared endpoint pair. Neither a conjugate nor an
orthogonal relationship between the compared endpoints is required.
"""
from carrier import vertices,ONE,Z,qneg,qsub,qmul,conj,dot4
from sewn_geometry import catalogue as base,sewings,tau,phase
from twin_geometry import data,trace,finite,cg
from golden_rails import canonical
from fractions import Fraction as F
from pathlib import Path
from functools import lru_cache
from collections import Counter
from itertools import combinations
from time import perf_counter
import json,sys

V=vertices();IX={v:i for i,v in enumerate(V)}
O={q:tuple(r for r in V if dot4(q,r)==Z) for q in V}
X=tuple(x for x in V if x not in (ONE,qneg(ONE)) and dot4(ONE,x)!=Z)
assert len(X)==88 and all(len(z)==30 for z in O.values())
def load(parent,name):return json.loads((Path('..')/parent/name).read_text())
def pairkey(t):return tuple(sorted(map(abs,map(F,t))))
def gkey(t):return canonical(tuple(map(F,t)))

@lru_cache(maxsize=100000)
def sewn(Q,s):
    S=tau(Q,*s);a,b=qmul(Q,S),qmul(Q,conj(S));return phase(a),phase(b),a,b

@lru_cache(maxsize=100000)
def golden(Q):
    s,D,q=data(Q)
    if s==Z or D==Z:return None
    t=trace(s,D)
    if t[1]==0 or finite(t):return None
    return t,s,D,q

def triangles(q,r,u):
    d=qsub(r,q);e=qsub(u,q);f=qsub(r,u)
    return dict(chord_leg=qmul(d,conj(e)),chord_return=qmul(d,conj(f)),
                branch_return=qmul(e,conj(f)))

def double(q,r,u,v):
    d=qsub(r,q);e=qsub(u,q);h=qsub(v,r);k=qsub(v,u)
    return dict(origin_leg=qmul(d,conj(e)),terminal_leg=qmul(d,conj(h)),
                outer_bridge=qmul(d,conj(k)),orthogonal_legs=qmul(e,conj(h)),
                cross_diagonal=qmul(qsub(v,q),conj(qsub(r,u))))

def previous(mode):
    P15='v0.9.15-holonomy-atlas';P16='v0.9.16-orthogonal-atlas'
    rows=[base(),load(P15,'new_catalogue.json'),load(P15,'diamond_catalogue.json'),
          load(P16,'orthogonal_catalogue.json'),load(P16,'relative_catalogue.json')]
    oldG=list(load(P15,'golden_catalogue.json')['words'])
    for x in rows:
        oldG.extend(x.get('golden',[]))
    if mode=='double':
        x=json.loads(Path('triangle_catalogue.json').read_text());rows.append(x);oldG.extend(x['golden'])
    return {abs(F(w['t'])) for c in rows for w in c['words']},{pairkey(p['t']) for c in rows for p in c['pairs']},{gkey(w['t']) for w in oldG}

def catalogue(mode):
    oldW,oldP,oldG=previous(mode)
    W={};P={};G={};seenW=set();seenP=set();seenG=set();counts=Counter()
    sews=sewings()
    def put(t,Q,src,name):
        if t is None:return
        k=abs(t);seenW.add(k)
        if k not in oldW and k not in W:W[k]=dict(t=t,q=Q,source=src,word=name)
    def pair(t,u,src,kind):
        if t is None or u is None or abs(t)==abs(u):return
        k=pairkey((t,u));seenP.add(k)
        if k not in oldP and k not in P:P[k]=dict(t=(t,u),source=src,kind=kind)
    def record(raw,src,links):
        for name,Q in raw.items():
            z=golden(Q)
            if z is None:continue
            t,s,D,q=z;k=gkey(t);seenG.add(k)
            if k not in oldG and k not in G:
                for sew in sews:assert golden(tau(Q,*sew))[0]==cg(t)
                G[k]=dict(t=t,s=s,D=D,q=q,source=src,word=name)
        for sew in sews:
            ss=src|dict(sewing=sew);out={}
            for name,Q in raw.items():
                a,b,A,B=sewn(Q,sew);out[name]=(a,b)
                put(a,A,ss,name+'+');put(b,B,ss,name+'-')
                pair(a,b,ss,name+'-twins')
            for a,b in links:
                for j in (0,1):pair(out[a][j],out[b][j],ss,a+'-'+b+'-'+str(j))
    for k,r in enumerate(X,1):
        for u in O[ONE]:
            src=dict(family='orthogonal_branch_'+mode,anchor=IX[ONE],target=IX[r],orthogonal_origin=IX[u],
                     dot=list(dot4(ONE,r)),right_translation_orbit=120)
            if mode=='triangle':
                raw=triangles(ONE,r,u)
                record(raw,src,list(combinations(raw,2)))
                counts['triangle']+=1
            else:
                for v in O[r]:
                    if v==u:continue # zero outer bridge; triangle already accounted for
                    raw=double(ONE,r,u,v)
                    record(raw,src|dict(orthogonal_terminal=IX[v]),[
                        ('origin_leg','terminal_leg'),('outer_bridge','orthogonal_legs'),
                        ('origin_leg','outer_bridge'),('terminal_leg','outer_bridge'),
                        ('cross_diagonal','outer_bridge'),('cross_diagonal','orthogonal_legs')])
                    counts['double']+=1
        if k%22==0:print(mode,'targets',k,'new',len(W),len(P),len(G),flush=True)
    return dict(words=list(W.values()),pairs=list(P.values()),golden=list(G.values()),geometry=dict(anchors=120,relative_targets=88,orthogonals_per_node=30,**counts),
                counts=dict(all_rational=len(seenW),all_pairs=len(seenP),all_golden=len(seenG),new_rational=len(W),new_pairs=len(P),new_golden=len(G)))
if __name__=='__main__':
    m=sys.argv[1] if len(sys.argv)>1 else 'triangle';assert m in ('triangle','double')
    t=perf_counter();C=catalogue(m);Path(m+'_catalogue.json').write_text(json.dumps(C,default=str,separators=(',',':')))
    print(m,C['geometry'],C['counts'],'seconds',perf_counter()-t,flush=True)
