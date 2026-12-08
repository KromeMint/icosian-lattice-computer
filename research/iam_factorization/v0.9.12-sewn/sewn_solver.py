"""v0.9.12 sewn carrier -> exact rational phase -> lifted fold.
No factor data or factor-based schedule. Finite coordinate caps, no timeout."""
from math import gcd
from time import perf_counter
from fractions import Fraction
from envelope import events_through,product,digest
from sewn_geometry import catalogue
from rational_rect import StreamPlane,tp,grect,stats
from plane_fold import first_nonunit

def stages(W):
    ev=events_through(W);i=0;old=1;M=1;out=[]
    while old<W:
        new=min(2*old,W);j=i
        while i<len(ev) and ev[i][0]<=new:i+=1
        h=product(p for _,p in ev[j:i]);M*=h;out.append((new,h,M,i));old=new
    return ev,out

def alpha(t,N):
    # Trace 2(s²-D)/(s²+D)=t, where t=n/b.
    n,b=t.numerator,t.denominator;s=2*b+n;D=(2*b+n)*(2*b-n)
    return StreamPlane(N,D%N),(s%N,1),gcd(2*D*(s*s+D),N)

def rational_lift(t,N):
    return t.numerator*pow(t.denominator,-1,N)%N

def strip(R,base,M,j,factors):
    # First nonunit j; any prime in j not removed by M is essential by firstness.
    E=M*j;checks=0
    assert gcd(R.pow(base,E)[1],R.N)==R.N
    def visit(lo,hi):
        nonlocal E,checks
        if lo==hi:return None
        x=product(factors[lo:hi]);assert E%x==0
        d=gcd(R.pow(base,E//x)[1],R.N);checks+=1
        if 1<d<R.N:return d,E//x
        if d==R.N:E//=x;return None
        if hi-lo==1:return None
        mid=(lo+hi)//2
        return visit(lo,mid) or visit(mid,hi)
    r=visit(0,len(factors))
    return (dict(factor=r[0],witness_hex=hex(r[1]),checks=checks) if r else dict(common_rank_hex=hex(E),checks=checks))

def solve(N,*,lift_width,max_width,mode='combined',pair_cap=None,progress=None):
    if N<3 or N%2==0 or lift_width<2 or max_width<3 or mode not in ('single','pair','combined'):raise ValueError('bad settings')
    start=perf_counter();C=catalogue();ev,ss=stages(lift_width);M=ss[-1][2];ledger=[];cache={};complete=set()
    def out(status,**k):return dict(version='0.9.12-sewn',N=N,status=status,lift_width=lift_width,max_width=max_width,mode=mode,pair_cap=pair_cap,seconds=perf_counter()-start,ledger=ledger,**k)
    def factor(d,**k):
        assert 1<d<N and N%d==0
        return out('FACTOR',factor=d,cofactor=N//d,**k)
    def log(row):
        ledger.append(row)
        if progress:progress(row,perf_counter()-start)
    def lift(t):
        key=abs(t)
        if key not in cache:
            z=rational_lift(key,N);seq=[z]
            for W,h,m,i in ss:z=tp(z,h,N);seq.append(z)
            cache[key]=seq
        return cache[key]
    if mode!='pair':
        for w in C['words']:
            t=w['t'];R,base,d=alpha(t,N);row=dict(kind='single',trace=str(t),lifts=[])
            if 1<d<N:log(row|dict(status='SINGULAR'));return factor(d,method='singular',trace=str(t))
            if d==N:log(row|dict(status='DEGENERATE'));continue
            U=base;collision=None
            for W,h,m,i in ss:
                U=R.pow(U,h);d=gcd(U[1],N);row['lifts'].append([W,d])
                if d>1:collision=(m,1,i,d,W);break
            if collision is None:
                f=first_nonunit(R,U,max_width**2,max_width,'gmp')
                row['fold']=f
                if f['status']=='NO_COLLISION':
                    complete.add(abs(t));log(row|dict(status='NO_COLLISION'));continue
                collision=(M,f['gap'],len(ev),f['gcd'],lift_width)
            m,j,i,d,W=collision
            assert gcd(R.pow(base,m*j)[1],N)==d
            if 1<d<N:log(row|dict(status='FACTOR'));return factor(d,method='single',trace=str(t),gap=j,W=W)
            a=strip(R,base,m,j,[p for _,p in ev[:i]])
            row['strip']=a
            if 'factor' in a:log(row|dict(status='FACTOR'));return factor(a['factor'],method='strip',trace=str(t),witness_hex=a['witness_hex'])
            complete.add(abs(t));log(row|dict(status='COMMON_RANK_RETIRED'))
    if mode=='single':return out('UNKNOWN')
    for pair in C['pairs'][:pair_cap]:
        t,u=pair['t'];row=dict(kind='pair',pair=pair['id'],traces=[str(t),str(u)],**stats(),lifts=[])
        # Same-motif pairs related by exact squaring reduce to +/- linear gaps.
        # Covered only AFTER a completed single-order scan to W², or exact retirement.
        root=None
        if abs(t*t-2)==abs(u):root=t
        elif abs(u*u-2)==abs(t):root=u
        if root is not None and abs(root) in complete:
            log(row|dict(status='COVERED_BY_SINGLE',proof='double_phase',trace=str(root),max_linear_gap=3*max_width));continue
        bad=False
        for a in (t,u):
            _,_,d=alpha(a,N)
            if 1<d<N:log(row|dict(status='SINGULAR'));return factor(d,method='singular',pair=pair['id'],trace=str(a))
            if d==N:bad=True
        if bad:log(row|dict(status='DEGENERATE'));continue
        aa,bb=lift(t),lift(u)
        for (W,h,m,idx),a,b in zip(ss,aa[1:],bb[1:]):
            vals=[gcd(a-2,N),gcd(b-2,N),gcd(a-b,N)]
            row['lifts'].append([W,*vals])
            # Sign-compressed trace seed at even m, identical to actual t.
            for k,d in enumerate(vals):
                if 1<d<N:log(row|dict(status='FACTOR'));return factor(d,method='pair_seed',pair=pair['id'],W=W,channel=k)
        r=grect(N,aa[-1],bb[-1],max_width,row)
        if r is None:
            log(row|dict(status='NO_PROPER_FACTOR'));continue
        i,j,d=r
        assert gcd(tp(rational_lift(t,N),M*i,N)-tp(rational_lift(u,N),M*j,N),N)==d
        log(row|dict(status='FACTOR'))
        return factor(d,method='rectangle',pair=pair['id'],i=i,j=j)
    return out('UNKNOWN')

if __name__=='__main__':
    import argparse,json,sys
    p=argparse.ArgumentParser();p.add_argument('N',type=int);p.add_argument('--lift-width',type=int,required=True);p.add_argument('--max-width',type=int,required=True);p.add_argument('--mode',choices=['single','pair','combined'],default='combined');p.add_argument('--pair-cap',type=int);p.add_argument('--progress',action='store_true')
    a=vars(p.parse_args());pr=a.pop('progress')
    print(json.dumps(solve(**a,progress=(lambda row,s:print(row['kind'],row.get('trace',row.get('pair')),row['status'],round(s,3),file=sys.stderr,flush=True)) if pr else None),separators=(',',':')))
