"""Two-coordinate fold of a closed three-arm relation in its COMMON plane.

A^i C^j = B^k, B=A*C, implies A^(i-k)=C^(k-j).
Use both signs of C and inspect the literal four-coordinate differences.
The polynomial selects nonunit rows; refinement does not discard orientation.
"""
from math import gcd
from twin_fold import ONE
from rectangle import column_poly,evaluate
def diff(R,a,b):return R.ks(a[:2],b[:2])+R.ks(a[2:],b[2:])
def gcds(R,d):
    if d==(0,0,0,0):return R.N,R.N
    n=R.gcd(d);return n,gcd(gcd(gcd(*d[:2]),gcd(*d[2:])),R.N)
def period(R,g,L):
    t=ONE
    for k in range(1,min(12,L)+1):
        t=R.mul(t,g)
        if t==ONE:return k
    return L
def scan_axis(R,g,L):
    p=ONE
    for k in range(1,period(R,g,L)+1):
        p=R.mul(p,g)
        for mode,d in zip(('norm','content'),gcds(R,diff(R,p,ONE))):
            if 1<d<R.N:return k,d,mode
    return None
def rectangle(R,a,c,L):
    N=R.N;na=period(R,a,L);nc=period(R,c,L)
    s=dict(L=L,row_period_bound=na,column_period_bound=nc,rows=0,nonunit_rows=0,refinements=0,full_norm_aliases=0,exact_aliases=0,covered=0)
    # Exactly cover all the signed nonzero two-coordinate differences;
    # a detected global period allows literal repetition compression.
    P=column_poly(R,c,1,nc);cols=[];v=ONE
    for j in range(1,nc+1):
        v=R.mul(v,c);cols.append((v,R.conj(v)))
    x=ONE
    for i,y in enumerate(evaluate(R,a,P,1,na),1):
        x=R.mul(x,a);s['rows']+=1
        if R.gcd(y)==1:continue
        s['nonunit_rows']+=1
        for j,(v,w) in enumerate(cols,1):
            for sign,g in ((1,v),(-1,w)):
                s['refinements']+=1
                D=diff(R,x,g)
                if D==(0,0,0,0):s['exact_aliases']+=1;continue
                dn,dc=gcds(R,D)
                if dn==N:s['full_norm_aliases']+=1
                for mode,d in (('norm',dn),('content',dc)):
                    if 1<d<N:return s|dict(status='FACTOR',factor=d,i=i,j=j,sign=sign,gcd_kind=mode)
    return s|dict(status='NO_PROPER_FACTOR',covered=2*L*L)
