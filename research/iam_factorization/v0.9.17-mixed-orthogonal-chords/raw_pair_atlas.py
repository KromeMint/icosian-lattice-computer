"""Keep the direct golden/rational trace pair of each actual mixed source chord.
No mandatory conjugacy between the two phase words. Simultaneous field
conjugation, axis swap and independent trace sign changes preserve the even
lift norm-gcd test; independent field conjugation is NOT deduplicated.
"""
from mixed_atlas import *
from itertools import combinations
def sign(t):return min(t,tuple(-v for v in t))
def key(t,u):
    return min(tuple(sorted((sign(t),sign(u)))),tuple(sorted((sign(cg(t)),sign(cg(u))))))
@lru_cache(maxsize=100000)
def raw_trace(Q):
    s,D,q=data(Q)
    if s==Z or D==Z:return None
    t=trace(s,D)
    return None if finite(t) else t
def catalog():
    W,P,G=previous('double')
    # Already covered direct conjugate rectangles of single golden rails.
    oldG=set(key(t,cg(t)) for t in G)
    oldP=set(P)
    d=json.loads(Path('double_catalogue.json').read_text()) if Path('double_catalogue.json').exists() else None
    if d:
        oldP.update(pairkey(p['t']) for p in d['pairs'])
        oldG.update(key(tuple(map(F,w['t'])),cg(tuple(map(F,w['t'])))) for w in d['golden'])
    prior=set();R={};T={};counts=Counter()
    def record(Q,src,links):
        ts={n:raw_trace(q) for n,q in Q.items()}
        for a,b in links:
            t,u=ts[a],ts[b]
            if t is None or u is None or sign(t)==sign(u):continue
            k=key(t,u)
            if k in prior:continue
            prior.add(k)
            if t[1]==0 and u[1]==0:
                p=pairkey((t[0],u[0]))
                if p not in oldP:R[p]=dict(t=(t[0],u[0]),source=src,kind=a+'-'+b)
            else:
                if k not in oldG:T[k]=dict(t=(t,u),source=src,kind=a+'-'+b)
    for i,r in enumerate(X,1):
        for u in O[ONE]:
            src=dict(anchor=IX[ONE],target=IX[r],orthogonal_origin=IX[u],dot=list(dot4(ONE,r)),right_translation_orbit=120)
            tri=triangles(ONE,r,u)
            record(tri,src|dict(family='orthogonal_branch_triangle'),list(combinations(tri,2)))
            for v in O[r]:
                if u==v:continue
                q=double(ONE,r,u,v)
                record(q,src|dict(family='orthogonal_branch_double',orthogonal_terminal=IX[v]),[
                    ('origin_leg','terminal_leg'),('outer_bridge','orthogonal_legs'),
                    ('origin_leg','outer_bridge'),('terminal_leg','outer_bridge'),
                    ('cross_diagonal','outer_bridge'),('cross_diagonal','orthogonal_legs')])
        if i%22==0:print('raw pairs target',i,'new rational',len(R),'new golden/mixed',len(T),flush=True)
    return dict(words=[],pairs=list(R.values()),golden=[],direct_pairs=list(T.values()),counts=dict(rational=len(R),golden_mixed=len(T),all=len(prior)))
if __name__=='__main__':
    t=perf_counter();c=catalog();Path('raw_pair_catalogue.json').write_text(json.dumps(c,default=str,separators=(',',':')));print(c['counts'],'seconds',perf_counter()-t,flush=True)
