"""Recursive twin-carrier rectangle. Exact no-division polynomial fold.
Only N and public geometry enter solver. No factoring oracle."""
from math import gcd
from time import perf_counter
from twin_fold import Ring, ONE, KONE, KZERO, pack,decode,seed
from packed_backend import packed_product
from cross_phase import pairs
from envelope import events_through,product

def kmulpoly(R,a,b):
    # Golden-only polynomial convolution. Lanes 0,1,2 for phi exponents.
    w=(2*R.N.bit_length()+min(len(a),len(b)).bit_length()+3+7)//8
    stride=3*w
    def enc(s):
        v=bytearray(stride*len(s))
        for i,(x,y) in enumerate(s):
            j=i*stride;v[j:j+w]=x.to_bytes(w,'little');v[j+w:j+2*w]=y.to_bytes(w,'little')
        return v
    n=len(a)+len(b)-1;z=packed_product(enc(a),enc(b),stride*(n+1),'gmp')
    out=[]
    for j in range(0,n*stride,stride):
        x,y,t=[int.from_bytes(z[j+i*w:j+(i+1)*w],'little') for i in range(3)]
        out.append(((x+t)%R.N,(y+t)%R.N))
    return out

def tracepowers(R,g,start,count):
    h=R.power(g,start);t=R.ka(g[:2],g[:2]);a=R.ka(h[:2],h[:2])
    h=R.mul(h,g);b=R.ka(h[:2],h[:2])
    for _ in range(count):
        yield a
        a,b=b,R.ks(R.km(t,b),a)

def column_poly(R,mu,first,count):
    # F(z) = prod (z² - tr(mu^j) z + 1).
    polys=[[KONE,R.ks(KZERO,t),KONE] for t in tracepowers(R,mu,first,count)]
    while len(polys)>1:
        polys=[kmulpoly(R,polys[i],polys[i+1]) if i+1<len(polys) else polys[i] for i in range(0,len(polys),2)]
    return polys[0]

def evaluate(R,g,P,first,count):
    # P(g^i)=sum_k c_k*g^(ik).
    # ik = binom(i+k,2)-binom(i,2)-binom(k,2).
    d=len(P)-1;w=(2*R.N.bit_length()+len(P).bit_length()+3+7)//8;stride=9*w
    ig=R.conj(g)
    def coefficients():
        p=ONE;step=ONE
        for c in P:
            yield R.scaled(p,c);p=R.mul(p,step);step=R.mul(step,ig)
    # Reverse coefficient sequence, then multiply chirp.
    a=pack(coefficients(),d+1,w);a=bytearray().join(a[i*stride:(i+1)*stride] for i in range(d,-1,-1))
    p=R.power(g,first*(first-1)//2);step=R.power(g,first)
    def chirps():
        nonlocal p,step
        for _ in range(d+count):
            yield p;p=R.mul(p,step);step=R.mul(step,g)
    b=pack(chirps(),d+count,w)
    c=packed_product(a,b,stride*(2*d+count+1),'gmp')
    # Decode up to unit multiplier g^binom(i,2). It does not change gcd.
    for i in range(count):yield decode(R,c,(d+i)*stride,w)

def subrect(RA,ga,RB,gb,P,ilo,ni,jlo,nj,stats):
    # Each folded value has gcd of product of trace differences
    # (squared for norm from quadratic algebra; same prime support).
    a=tracepowers(RA,ga,ilo,ni)
    for i,(t,v) in enumerate(zip(a,evaluate(RA,ga,P,ilo,ni)),ilo):
        d=RA.gcd(v);stats['rows']+=1
        if d==1:continue
        stats['nonunit_rows']+=1
        for j,u in enumerate(tracepowers(RB,gb,jlo,nj),jlo):
            stats['refinements']+=1
            e=RA.kgcd(RA.ks(t,u))
            if 1<e<RA.N:return i,j,e
            if e==RA.N:stats['aliases']+=1
    return None

def grect(RA,ga,RB,gb,max_width,stats):
    # Width recursion grows ordered rectangles without scanning their old interior.
    # Cache the old contiguous column product; new rows/old cols and all rows/new cols.
    old=0;P=None
    while old<max_width:
        w=min(max_width,max(1,2*old))
        Q=column_poly(RB,gb,old+1,w-old)
        if old:
            r=subrect(RA,ga,RB,gb,P,old+1,w-old,1,old,stats)
            if r:return r
        r=subrect(RA,ga,RB,gb,Q,1,w,old+1,w-old,stats)
        if r:return r
        P=Q if old==0 else kmulpoly(RB,P,Q)
        stats['complete_width']=w;stats['covered']=w*w;old=w
    return None

def get_states(N,pair):
    states=[]
    for s,D,q in (pair['A'],pair['B']):
        R=Ring(N,D);a=R.kred(s)+KONE
        d=gcd(10*R.knorm(R.D)*R.knorm(R.norm(a)),N)
        if d!=1:return d,None
        states.append((R,seed(R,a)['g']))
    return 1,states

def solve(N,*,lift_width,max_width,pair_limit=None):
    start=perf_counter();ledger=[]
    def out(status,**kw):return dict(version='0.9.10-lift',N=N,status=status,lift_width=lift_width,max_width=max_width,seconds=perf_counter()-start,ledger=ledger,**kw)
    def factor(d,**kw):
        assert 1<d<N and N%d==0
        return out('FACTOR',factor=d,cofactor=N//d,**kw)
    E=events_through(lift_width);stages=[];i=0;W=1;M=1
    while W<lift_width:
        W=min(2*W,lift_width);k=i
        while i<len(E) and E[i][0]<=W:i+=1
        h=product(p for _,p in E[k:i]);M*=h;stages.append((W,h))
    for pair in pairs()[:pair_limit]:
        stats=dict(pair=pair['id'],rows=0,nonunit_rows=0,refinements=0,aliases=0,complete_width=0,covered=0,lifts=[]);ledger.append(stats)
        d,S=get_states(N,pair)
        if 1<d<N:return factor(d,method='singular',pair=pair['id'])
        if not S:stats['status']='DEGENERATE';continue
        (RA,a),(RB,b)=S;ga,gb=a,b
        for W,h in stages:
            ga=RA.power(ga,h);gb=RB.power(gb,h)
            # Check both identity returns and synchronization before widening.
            vals=[RA.gcd(RA.ks(ga[:2],KONE)+ga[2:]),RB.gcd(RB.ks(gb[:2],KONE)+gb[2:]),RA.kgcd(RA.ks(ga[:2],gb[:2]))]
            stats['lifts'].append([W,*vals])
            for k,d in enumerate(vals):
                if 1<d<N:return factor(d,method='lift_seed',pair=pair['id'],W=W,channel=k)
        r=grect(RA,ga,RB,gb,max_width,stats)
        if not r:stats['status']='NO_PROPER_FACTOR';continue
        i,j,d=r
        x=RA.power(a,M*i);y=RB.power(b,M*j)
        assert RA.kgcd(RA.ks(RA.ka(x[:2],x[:2]),RB.ka(y[:2],y[:2])))==d
        stats['status']='FACTOR'
        return factor(d,method='rectangle',pair=pair['id'],i=i,j=j)
    return out('UNKNOWN')
if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser();p.add_argument('N',type=int);p.add_argument('--lift-width',type=int,required=True);p.add_argument('--max-width',type=int,required=True);p.add_argument('--pair-limit',type=int)
    print(json.dumps(solve(**vars(p.parse_args())),separators=(',',':')))
