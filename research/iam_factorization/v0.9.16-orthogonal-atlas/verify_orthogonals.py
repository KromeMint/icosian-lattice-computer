"""Reconstruct stored source words from exact geometry, independently of catalogue generation."""
from carrier import vertices,clocks,dot4,qmul,qsub,qneg,conj,ONE,Z
from sewn_geometry import tau,phase,sewings
from twin_geometry import data,trace,finite,cg
from fractions import Fraction as F
from pathlib import Path
import json,sys
V=vertices();C=clocks()
D=json.loads(Path((sys.argv[1] if len(sys.argv)>1 else 'orthogonal')+'_catalogue.json').read_text())
def raw(s):
    q,r=V[s['node']],V[s['orthogonal']]
    assert dot4(q,r)==Z
    h=qmul(conj(q),r)
    assert h[0]==Z and qmul(h,h)==qneg(ONE)
    assert [V[i] for i in s['loop']]==[q,r,qneg(q),qneg(r)]
    if s['family']=='orthogonal_H4':
        return dict(incoming=qmul(qsub(r,q),conj(qsub(qneg(q),r))),
                    outgoing=qmul(qsub(qneg(r),qneg(q)),conj(qsub(q,qneg(r)))))
    q0=C[s['clock']][s['tick']];r0=C[s['orthogonal_clock']][s['orthogonal_tick']]
    assert (q,r)==(q0,r0)
    assert 1<=abs(s['step'])<=5
    if s['family']=='orthogonal_relative_transport':
        assert 1<=abs(s['orthogonal_step'])<=5 and s['step']!=s['orthogonal_step']
    a=C[s['clock']][(s['tick']+s['step'])%30];b=C[s['orthogonal_clock']][(s['orthogonal_tick']+s.get('orthogonal_step',s['step']))%30]
    assert dot4(a,b)==Z
    assert [V[i] for i in s['diamond']]==[q,r,a,b]
    U=qsub(r,q);U1=qsub(b,a);K=qsub(a,q);K1=qsub(b,r)
    return dict(incoming=qmul(U,conj(K)),outgoing=qmul(U1,conj(K1)),diagonal=qmul(qsub(b,q),conj(qsub(r,a))),
                orthogonal_rail=qmul(U,conj(U1)),clock_rail=qmul(K,conj(K1)))
def sewn(s,name,sign):
    Q=raw(s)[name];T=tau(Q,*s['sewing'])
    return qmul(Q,T if sign=='+' else conj(T))
for w in D['words']:
    Q=sewn(w['source'],w['word'][:-1],w['word'][-1]);assert Q==tuple(map(tuple,w['q'])) and phase(Q)==F(w['t'])
for p in D['pairs']:
    kind=p['kind']
    if kind.endswith('-twins'):a,b,sg1,sg2=kind[:-6],kind[:-6],'+','-'
    else:a,b,j=kind.split('-');sg1=sg2='+' if j=='0' else '-'
    assert tuple(phase(sewn(p['source'],name,sg)) for name,sg in ((a,sg1),(b,sg2)))==tuple(map(F,p['t']))
for w in D['golden']:
    Q=raw(w['source'])[w['word']];s,d,q=data(Q);t=trace(s,d)
    assert t==tuple(map(F,w['t'])) and tuple(w['s'])==s and tuple(w['D'])==d and tuple(map(tuple,w['q']))==q
    for sew in sewings():assert trace(*data(tau(Q,*sew))[:2])==cg(t)
cycles=set();directed=0
for q in V:
    ns=[r for r in V if dot4(q,r)==Z];assert len(ns)==30;directed+=len(ns)
    for r in ns:cycles.add(frozenset((q,r,qneg(q),qneg(r))))
assert directed==3600 and len(cycles)==450
print('verified',len(D['words']),'rational sources,',len(D['pairs']),'paired sources,',len(D['golden']),'direct golden sources + all six sewings; exact unoriented H4 cycles',len(cycles))
