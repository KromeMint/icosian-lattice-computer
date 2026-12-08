"""Cyclic carrier queries: exact state lift, compressed families, alias stripping.
Solver receives only N and public configuration. No factoring oracle."""
from math import gcd,isqrt
from time import perf_counter
from geometry import catalogue,finite_order
from plane_fold import Plane,first_nonunit as plane_scan
from window_fold import first_nonunit as golden_scan
from golden_fold import powg,mul,ONE
from envelope import events_through,product,digest

# Parent coordinates and extra native square. All selected from the catalogue.
# (2,2) has -inverse ratio of (1,2); even envelope removes the sign.
# (3,7),(5,11) invert a square of (1,7),(1,11).
SPECS=[('golden',0,-5,1),('2',1,2,1),('5',1,5,1),('5b',2,5,1),
       ('7sq',1,7,2),('11sq',1,11,2),('15',1,15,1),('15b',3,15,1)]

def verify_catalogue():
    actual={(r['s'],r['D']) for r in catalogue() if finite_order(r['s'],r['D']) is None}
    assert actual=={(1,2),(2,2),(1,5),(2,5),(1,7),(3,7),(1,11),(5,11),(1,15),(3,15)}
    for _,s,D,k in SPECS[1:]:
        assert (s,D) in actual
        if k==2:
            R=Plane(1009,D)
            assert R.pow((s,1),2)==((-2*(3 if D==7 else 5))%1009,2)
    return True

class Query:
    def __init__(self,N,spec):
        self.N=N;self.name,self.s,self.D,self.extra=spec
        self.R=Plane(N,self.D) if self.name!='golden' else None
        self.base=(0,1) if self.R is None else (self.s,1)
        self.U=self.base;self.prefix=0;self.retired=False;self.work=0
    def power(self,z,k):
        return powg(z,k,self.N) if self.R is None else self.R.pow(z,k)
    def bad(self):
        return gcd(10 if self.R is None else 2*self.D*(self.s*self.s+self.D),self.N)
    def query_state(self):return self.power(self.U,self.extra)
    def witness(self,k):return gcd(self.power(self.base,k)[1],self.N)
    def scan(self,B,width,backend,seed):
        if self.R is not None:return plane_scan(self.R,seed,B,width,backend,tile_rows=width,prefix=self.prefix)
        N=self.N;a,b=seed
        # W>=2 hence norm(phi^M)=1, inverse(conjugate)=phi^M
        g=mul(seed,seed,N);ig=((g[0]+g[1])%N,-g[1]%N)
        assert mul(g,ig,N)==ONE
        S=dict(fm=b,trace=(2*a+b)%N,theta=1,psi_inv=seed,g=g,ig=ig,phi=seed)
        return golden_scan(N,B,backend,width,width,2,S,self.prefix)

def strip_alias(query,M,j,multipliers):
    """Remove known multiplier blocks from full exponent M*extra*j.
    The gap j was first nonunit, so primes in j are essential if not removed
    via a lift multiplier. No factorization of j is needed."""
    factors=list(multipliers)+([2] if query.extra==2 else [])
    E=M*query.extra*j;original=E;checks=0
    assert query.witness(E)==query.N
    def visit(lo,hi):
        nonlocal E,checks
        if lo==hi:return None
        x=product(factors[lo:hi]);assert E%x==0
        d=query.witness(E//x);checks+=1
        if 1<d<query.N:return (d,E//x)
        if d==query.N:E//=x;return None
        if hi-lo==1:return None
        mid=(lo+hi)//2
        return visit(lo,mid) or visit(mid,hi)
    f=visit(0,len(factors))
    if f:return dict(factor=f[0],witness_hex=hex(f[1]),checks=checks)
    return dict(common_rank_hex=hex(E),checks=checks,original_bits=original.bit_length())

def cost(P,B,width):
    # Conservative deterministic packed coordinate count proxy, not CPU time.
    s=min(isqrt(B-P-1)+1,width);n=(B+s-1)//s-P//s
    tiles=(n+width-1)//width
    return s+tiles*s+n

def phases(W,B,mode):
    # Sparse preterminal scan: intermediate lift seed probes only, except W/2.
    # Exact transport may make an early prefix small/zero at a new width.
    W0=min(32,W);ws=[W0]
    while ws[-1]<W:ws.append(min(W,ws[-1]*2))
    if mode=='terminal':return [(w,[B] if w==W else []) for w in ws]
    if mode=='cycle':
        caps=sorted(set([max(1,B//64),max(1,B//8),B]))
        return [(w,caps if w==W else ([max(1,B//64)] if W>=64 and w==ws[-2] else [])) for w in ws]
    raise ValueError('unknown mode')

def solve(N,*,lift_width=256,fold_width=64,max_gaps=4096,backend='gmp',
          mode='cycle',policy='all',work_cap=None):
    if N<2 or min(fold_width,max_gaps)<1 or lift_width<2 or (work_cap is not None and work_cap<1):
        raise ValueError('bad parameter')
    start=perf_counter();ledger=[];work=0;M=1;used=[];W=1
    def out(status,**kw):return dict(version='0.9.7-cycle',N=N,status=status,
        lift_width=lift_width,fold_width=fold_width,max_gaps=max_gaps,policy=policy,mode=mode,
        work_cap=work_cap,fold_work=work,seconds=perf_counter()-start,ledger=ledger,**kw)
    def factor(d,**kw):
        assert 1<d<N and N%d==0
        return out('FACTOR',factor=d,cofactor=N//d,**kw)
    if N%2==0:return factor(2,method='base') if N>2 else out('UNKNOWN')
    if policy not in ('all','scalar','original','compressed'):raise ValueError('bad policy')
    if policy=='scalar':specs=SPECS[:1]
    elif policy=='original':specs=[('golden',0,-5,1)]+[(str(D),s,D,1) for s,D in ((1,2),(1,5),(1,7),(1,11),(1,15))]
    elif policy=='compressed':specs=SPECS[1:]
    else:specs=SPECS
    Q=[Query(N,z) for z in specs];events=events_through(lift_width);i=0
    for q in Q:
        d=q.bad()
        if 1<d<N:return factor(d,method='base_geometry',arm=q.name)
        if d==N:q.retired=True;ledger.append(dict(action='degenerate',arm=q.name))
    def collision(q,j,d):
        assert q.witness(M*q.extra*j)==d
        if d<N:return factor(d,method='closure',arm=q.name,W=W,gap=j,extra=q.extra)
        a=strip_alias(q,M,j,used)
        ledger.append(dict(action='strip',arm=q.name,W=W,gap=j,**a))
        if 'factor' in a:return factor(a['factor'],method='strip',arm=q.name,W=W,gap=j,extra=q.extra,witness_hex=a['witness_hex'])
        q.retired=True
        return None
    for W,caps in phases(lift_width,max_gaps,mode):
        t=perf_counter();old=i
        while i<len(events) and events[i][0]<=W:i+=1
        delta=[p for _,p in events[old:i]];h=product(delta);M*=h;used.extend(delta)
        row=dict(action='lift',W=W,events=len(delta),multiplier_bits=h.bit_length(),arms=[])
        ledger.append(row)
        for q in Q:
            if q.retired:continue
            p0=q.prefix;tick=perf_counter()
            # Multiply all new prime-power events once, exact batched power.
            q.U=q.power(q.U,h);q.prefix//=h
            U=q.query_state();d=gcd(U[1],N)
            row['arms'].append(dict(arm=q.name,old_prefix=p0,transported=q.prefix,gcd=d,seconds=perf_counter()-tick))
            if d>1:
                a=collision(q,1,d)
                if a:return a
            else:q.prefix=max(1,q.prefix)
        row['seconds']=perf_counter()-t
        for B in caps:
            pending=[q for q in Q if not q.retired and q.prefix<B]
            while pending:
                # Least estimated total work (cumulative per arm + next fold).
                # Ties favor catalogue order, not target or witness.
                q=min(pending,key=lambda a:(a.work+cost(a.prefix,B,fold_width),Q.index(a)))
                pending.remove(q);c=cost(q.prefix,B,fold_width)
                if work_cap is not None and work+c>work_cap:
                    ledger.append(dict(action='budget_skip',W=W,arm=q.name,cap=B,estimated_work=c))
                    continue
                before=q.prefix;work+=c;q.work+=c
                ans=q.scan(B,fold_width,backend,q.query_state());q.prefix=ans['prefix']
                ledger.append(dict(action='fold',W=W,arm=q.name,cap=B,old_prefix=before,work=c,**ans))
                if ans['status']!='NO_COLLISION':
                    a=collision(q,ans['gap'],ans['gcd'])
                    if a:return a
        if all(q.retired for q in Q):break
    return out('UNKNOWN',states=[dict(arm=q.name,prefix=q.prefix,retired=q.retired,W=W,work=q.work) for q in Q])
