"""Add separate native H5/H6 transports of orthogonal H4 loops.
No modulus is used to construct the source catalogue. Vertex IDs are sorted
carrier indices, as in the earlier solver, not external viewer labels.
"""
from carrier import vertices,clocks,dot4,qmul,qsub,qneg,conj,ONE,Z,G5,H,power
from sewn_geometry import catalogue as base,sewings,tau,phase
from twin_geometry import data,trace,finite,cg
from golden_rails import canonical
from fractions import Fraction
from functools import lru_cache
from collections import Counter
from pathlib import Path
from time import perf_counter
import json

def load(name):
    return json.loads((Path('../v0.9.15-holonomy-atlas')/name).read_text())

def pairkey(t):return tuple(sorted(map(abs,map(Fraction,t))))

def geometry():
    V=vertices();ix={q:i for i,q in enumerate(V)}
    C=clocks();address={q:(c,k) for c,orb in enumerate(C) for k,q in enumerate(orb)}
    neighbors={q:tuple(r for r in V if dot4(q,r)==Z) for q in V}
    assert all(len(v)==30 for v in neighbors.values())
    for q,rs in neighbors.items():
        for r in rs:
            h=qmul(conj(q),r)
            assert h[0]==Z and qmul(h,h)==qneg(ONE)
            assert qmul(q,h)==r and qmul(r,h)==qneg(q) and qmul(qneg(q),h)==qneg(r) and qmul(qneg(r),h)==q
    return V,ix,C,address,neighbors

def motif(q,r,a,b):
    # Orthogonal edge q->r and clock edge q->a. Their transported
    # endpoints give b, with both opposite edges orthogonal.
    return {
        'incoming':qmul(qsub(r,q),conj(qsub(a,q))),
        'outgoing':qmul(qsub(b,a),conj(qsub(b,r))),
        'diagonal':qmul(qsub(b,q),conj(qsub(r,a))),
        'orthogonal_rail':qmul(qsub(r,q),conj(qsub(b,a))),
        'clock_rail':qmul(qsub(a,q),conj(qsub(b,r))),
    }

@lru_cache(maxsize=100000)
def sewn(Q,s):
    S=tau(Q,*s)
    x,y=qmul(Q,S),qmul(Q,conj(S))
    return (phase(x),phase(y),x,y)

@lru_cache(maxsize=100000)
def raw_golden(Q):
    s,D,q=data(Q)
    if s==Z or D==Z:return None
    t=trace(s,D)
    if t[1]==0 or finite(t):return None
    return t,s,D,q

def catalogue():
    B=base()
    previous=json.loads(Path('orthogonal_catalogue.json').read_text())
    prior=[B,load('new_catalogue.json'),load('diamond_catalogue.json'),previous]
    old_words={abs(Fraction(w['t'])) for c in prior for w in c['words']}
    old_pairs={pairkey(p['t']) for c in prior for p in c['pairs']}
    old_golden={canonical(tuple(map(Fraction,w['t']))) for w in load('golden_catalogue.json')['words']+previous['golden']}
    W={};P={};G={};seenW=set();seenP=set();seenG=set();counts=Counter()
    V,ix,C,address,neighbors=geometry();sews=sewings()
    def put(t,Q,src,name):
        if t is None:return
        k=abs(t);seenW.add(k)
        if k not in old_words and k not in W:W[k]=dict(t=t,q=Q,source=src,word=name)
    def pair(t,u,src,kind):
        if t is None or u is None or abs(t)==abs(u):return
        k=pairkey((t,u));seenP.add(k)
        if k not in old_pairs and k not in P:P[k]=dict(t=(t,u),source=src,kind=kind)
    def record(raw,src):
        for name,Q in raw.items():
            v=raw_golden(Q)
            if v is None:continue
            t,s,D,q=v;k=canonical(t);seenG.add(k)
            if k not in old_golden and k not in G:
                # Verify the conjugate phase exists on every actual sewing.
                for sew in sews:
                    z=raw_golden(tau(Q,*sew));assert z is not None and z[0]==cg(t)
                G[k]=dict(t=t,s=s,D=D,q=q,source=src,word=name)
        for sew in sews:
            source={**src,'sewing':sew};out={}
            for name,Q in raw.items():
                x,y,X,Y=sewn(Q,sew);out[name]=(x,y)
                put(x,X,source,name+'+');put(y,Y,source,name+'-')
                pair(x,y,source,name+'-twins')
            # Always one actual motif; no arbitrary global trace cross-product.
            for a,b in (('incoming','outgoing'),('incoming','diagonal'),('outgoing','diagonal'),('orthogonal_rail','clock_rail')):
                if a not in out or b not in out:continue
                for s in (0,1):pair(out[a][s],out[b][s],source,a+'-'+b+'-'+str(s))
    for q in V:
        c,k=address[q]
        for r in neighbors[q]:
            e,j=address[r]
            loop=(q,r,qneg(q),qneg(r))
            for motor,steps in (('H5_left',range(1,5)),('H6_right',range(1,6))):
                for h in steps:
                    if motor=='H5_left':
                        g=power(G5,h);a=qmul(g,q);b=qmul(g,r)
                    else:
                        g=power(H,h);a=qmul(q,g);b=qmul(r,g)
                    assert dot4(a,b)==Z
                    src=dict(family='orthogonal_fiber_transport',motor=motor,node=ix[q],orthogonal=ix[r],
                             loop=[ix[z] for z in loop],clock=c,tick=k,orthogonal_clock=e,orthogonal_tick=j,
                             step=h,diamond=[ix[z] for z in (q,r,a,b)])
                    record(motif(q,r,a,b),src);counts[motor]+=1
        if (ix[q]+1)%30==0:
            print('atlas vertices',ix[q]+1,'new',len(W),len(P),len(G),flush=True)
    return dict(words=list(W.values()),pairs=list(P.values()),golden=list(G.values()),
                geometry=dict(vertices=len(V),orthogonal_degree=30,directed_edges=3600,undirected_edges=1800,
                              orthogonal_H4_oriented_cycles=900,orthogonal_H4_unoriented_cycles=450,**counts),
                counts=dict(all_rational=len(seenW),all_pairs=len(seenP),all_golden=len(seenG),
                            new_rational=len(W),new_pairs=len(P),new_golden=len(G)))
if __name__=='__main__':
    t=perf_counter();C=catalogue();Path('fiber_catalogue.json').write_text(json.dumps(C,default=str,separators=(',',':')))
    print('geometry',C['geometry'],'counts',C['counts'],'seconds',perf_counter()-t,flush=True)
