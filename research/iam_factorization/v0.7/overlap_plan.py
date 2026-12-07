"""Exact signed-gap support as a safe prefilter of the weighted atlas.

The two halves of an atlas cell are cut by the mediants of adjacent
Farey fractions. Test each half with BOTH signed residual coordinates
before projecting onto its weighted mean modulo M=120.
"""
from fractions import Fraction
from ratio_atlas import Cell,atlas,ceil_sqrt,floor_sqrt
from signed_overlap import gaps,residual_support
from paired_projection import lanes_for,masks

def center_halves(N,k,Q):
    for g in gaps(N,k,Q,halves=True):
        mid=Fraction(g.a+g.c,g.b+g.d)
        if g.right<=mid:yield g,g.a,g.b
        if g.left>=mid:yield g,g.c,g.d

def clip_cell(N,c,L,H):
    def f(t):return N*(c.m+c.n*t)**2/(c.scale*c.scale*t)
    a,b=f(L),f(H)
    lo=ceil_sqrt(Fraction(c.radicand) if L<=Fraction(c.m,c.n)<=H else min(a,b))
    hi=floor_sqrt(max(a,b))
    return Cell(c.m,c.n,L,H,c.scale,c.radicand,lo,hi)

def overlap_cells(N,k,Q,M=120):
    originals={(c.m,c.n):c for c in atlas(N,k,Q)}
    support={key:[] for key in originals}
    stats=dict(cells=len(originals),halves=0,empty_halves=0,pairs=0,retained_pairs=0)
    for g,m,n in center_halves(N,k,Q):
        key=m,n
        if key not in originals:continue
        c=originals[key];s=c.scale;H=s*M
        S,raw,_=residual_support(N,g,H,k)
        stats['halves']+=1;stats['pairs']+=raw;stats['retained_pairs']+=len(S)
        if not S:stats['empty_halves']+=1;continue
        X=set()
        for u,v in S:
            p,q=g.inverse(u,v);assert (m*p+n*q)%s==0
            X.add(((m*p+n*q)//s)%M)
        support[key].append((g.left,g.right,X))
    out=[]
    for key,c in originals.items():
        ss=support[key]
        if not ss:continue
        L=min(l for l,r,x in ss);R=max(r for l,r,x in ss)
        cc=clip_cell(N,c,L,R)
        X=frozenset().union(*(x for l,r,x in ss))
        if cc.span:out.append((cc,X))
    stats['kept_cells']=len(out)
    return tuple(out),stats

def plan(N,k,Q,primes,e,fold,promise=False):
    if promise:raise ValueError('experimental overlap plan is blind only')
    cs,_=overlap_cells(N,k,Q)
    plans=[]
    for c,X in cs:
        ls=tuple(l for l in lanes_for(N,k,c,e,False) if l.residue%120 in X)
        idx=sum(max(0,(c.hi-l.residue)//l.period+(l.residue-c.lo)//l.period+1) for l in ls)
        est=Fraction(idx)
        all_masks=masks(N,k,c,primes,False)
        if any(not S for _,S in all_masks):ls=();idx=0;est=Fraction(0)
        for p,S in sorted(all_masks)[:fold]:est*=Fraction(len(S),p)
        plans.append((est,c,ls,idx))
    return sorted(plans,key=lambda t:(t[0],t[1].span,t[1].m,t[1].n))
