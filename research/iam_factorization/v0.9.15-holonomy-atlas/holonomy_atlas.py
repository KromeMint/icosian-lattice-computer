"""Exact native H24/H6/H12 and H5/H10 transport motifs, sewn before phases.
The enumeration is entirely target-independent. No integer input.
"""
from carrier import vertices,h24,co,ONE,qmul,qsub,conj
from sewn_geometry import sewings,tau,phase
from itertools import combinations
from collections import Counter,defaultdict
from functools import lru_cache

def order(g):
    p=ONE
    for k in range(1,31):
        p=qmul(p,g)
        if p==ONE:return k
    raise ValueError('not a finite 2I vertex')

@lru_cache(None)
def geometry():
    V=vertices();idx={g:i for i,g in enumerate(V)}
    H=tuple(sorted({tuple(sorted(co(g,q) for q in h24())) for g in V}))
    sets=tuple(frozenset(h) for h in H)
    O={g:order(g) for g in V}
    assert len(sets)==5
    assert Counter(O.values())=={1:1,2:1,3:20,4:30,5:24,6:20,10:24}
    perm={g:tuple(sets.index(frozenset(co(g,q) for q in h)) for h in sets) for g in V}
    families=defaultdict(dict);intersections=[]
    def add(kind,g,h,source):
        # Keep subgroup incidence in source even if a motif is shared.
        families[kind].setdefault((g,h),source)
    for i,j in combinations(range(5),2):
        I=sets[i]&sets[j]
        assert len(I)==6 and Counter(O[g] for g in I)=={1:1,2:1,3:2,6:2}
        norm=frozenset(g for g in V if frozenset(co(g,q) for q in I)==I)
        assert len(norm)==12 and Counter(O[g] for g in norm)=={1:1,2:1,3:2,4:6,6:2}
        intersections.append(dict(H24=(i,j),vertices=sorted(idx[g] for g in I),H12=sorted(idx[g] for g in norm)))
        for g in sorted(h for h in I if O[h] in (3,6)):
            for h in sorted(sets[i]|sets[j]):
                if O[h]==4:add('H24_incident_H3_H6_x_H4',g,h,dict(H24=(i,j)))
            for h in sorted(norm):
                if O[h]==4:
                    assert co(h,g)==conj(g)
                    add('H12_reversing_H3_H6_x_H4',g,h,dict(H24=(i,j)))
            for h in V:
                if O[h] in (5,10) and (perm[h][i]==j or perm[h][j]==i):
                    add('H24_transport_H3_H6_x_H5_H10',g,h,dict(H24=(i,j),transport=perm[h]))
    return V,idx,O,sets,intersections,families

@lru_cache(None)
def catalogue():
    V,idx,O,sets,intersections,families=geometry()
    words={};pairs={};family_counts=Counter();family_traces=defaultdict(set);family_pairs=defaultdict(set)
    def put(q,family,src,word):
        t=phase(q)
        if t is None:return None
        key=abs(t)
        family_counts[family]+=1;family_traces[family].add(key)
        if key not in words:words[key]=dict(t=t,q=q,family=family,source=src,word=word)
        return t
    def pair(a,b,family,src,kind):
        if a is None or b is None or abs(a)==abs(b):return
        key=tuple(sorted((abs(a),abs(b))))
        family_pairs[family].add(key)
        if key not in pairs:pairs[key]=dict(t=(a,b),source=src,kind=kind,family=family)
    for family,motifs in families.items():
        for (g,h),incidence in sorted(motifs.items()):
            gh,hg=qmul(g,h),qmul(h,g)
            # 1→g,1→h; g→gh,h→hg; and the noncommuting terminal gap.
            A=qmul(qsub(g,ONE),conj(qsub(h,ONE)))
            B=qmul(qsub(gh,g),conj(qsub(hg,h)))
            C=qsub(gh,hg)
            for sew in sewings():
                src=dict(anchor=idx[ONE],g=idx[g],h=idx[h],orders=(O[g],O[h]),sewing=sew,**incidence)
                out=[]
                for name,Q in (('origin',A),('terminal',B),('diamond_gap',C)):
                    Qs=tau(Q,*sew)
                    a=put(qmul(Q,Qs),family,src,name+'+')
                    b=put(qmul(Q,conj(Qs)),family,src,name+'-')
                    pair(a,b,family,src,name+'-twins')
                    out.append((a,b))
                # Matched signs at the two ends of the SAME ordered diamond.
                for si in (0,1):pair(out[0][si],out[1][si],family,src,'origin-terminal-'+str(si))
    return dict(words=tuple(words.values()),pairs=tuple(dict(id=i,**r) for i,r in enumerate(pairs.values())),
                families={f:dict(motifs=len(families[f]),traces=len(family_traces[f]),pairs=len(family_pairs[f])) for f in families},
                intersections=intersections)

if __name__=='__main__':
    from sewn_geometry import catalogue as old
    import json
    C=catalogue();B=old()
    t0={abs(w['t']) for w in B['words']};p0={tuple(sorted(map(abs,p['t']))) for p in B['pairs']}
    print(json.dumps(dict(families=C['families'],traces=len(C['words']),new_traces=sum(abs(w['t']) not in t0 for w in C['words']),pairs=len(C['pairs']),new_pairs=sum(tuple(sorted(map(abs,p['t']))) not in p0 for p in C['pairs'])),indent=2))
