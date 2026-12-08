"""Post-run independent trace rank audit. No benchmark code reads witnesses.
For each split embedding use F_p; otherwise use F_(p²)."""
import json,math,hashlib,functools,collections
from pathlib import Path
import sympy as sp
from generate_twin import generate,canonical,prod
from twin_geometry import catalogue,paired_plan
P=Path(__file__).resolve().parent
def load(n):return json.loads((P/(n+'.json')).read_text())
pub=load('inputs');wit=load('witnesses')
assert hashlib.sha256(canonical(wit)).hexdigest()==pub['commitment']
assert canonical(generate(wit['seed']))==canonical((pub,wit))
print('PASS committed sample regeneration',flush=True)
ROWS,_,_=catalogue()
SPEC={x['id']:x for g in paired_plan() for x in g['channels']}
@functools.lru_cache(None)
def M(W):
    xs=[]
    for p in sp.primerange(2,W+1):
        p=int(p);a=p
        while a*p<=W:a*=p
        xs.append(a)
    return prod(xs)
class Field:
    def __init__(self,p,phi):self.p=p;self.phi=phi
    def val(self,x):
        return ((x[0]+self.phi*x[1])%self.p,0) if self.phi is not None else tuple(i%self.p for i in x)
    def add(self,a,b):return ((a[0]+b[0])%self.p,(a[1]+b[1])%self.p)
    def sub(self,a,b):return ((a[0]-b[0])%self.p,(a[1]-b[1])%self.p)
    def mul(self,a,b):
        x,y=a;z,t=b;p=self.p
        return (x*z+y*t)%p,(x*t+y*z+y*t)%p
    def inv(self,a):
        x,y=a;p=self.p
        n=pow((x*x+x*y-y*y)%p,-1,p)
        return ((x+y)*n%p,-y*n%p)
    def norm(self,a):x,y=a;return (x*x+x*y-y*y)%self.p
    def trace_power(self,t,k):
        a,b=(2,0),t;two=(2,0)
        for bit in bin(k)[2:]:
            x=self.sub(self.mul(a,a),two);y=self.sub(self.mul(a,b),t);z=self.sub(self.mul(b,b),two)
            a,b=(y,z) if bit=='1' else (x,y)
        return a
@functools.lru_cache(None)
def factor_bound(n):
    f=sp.factorint(n,limit=2**15)
    assert math.prod(int(a)**int(b) for a,b in f.items())==n
    return [(int(a),int(b),bool(sp.isprime(a))) for a,b in sorted(f.items())]
@functools.lru_cache(None)
def fields(p):
    roots=sp.sqrt_mod(5,p,all_roots=True)
    return [Field(p,((int(r)+1)*pow(2,-1,p))%p) for r in roots] if roots else [Field(p,None)]
def rank(p,a):
    out=[]
    for F in fields(p):
        s,D=F.val(a['s']),F.val(a['D']);ss=F.mul(s,s);Q=F.add(ss,D)
        if D==(0,0) or Q==(0,0):raise ValueError('degenerate prime')
        t=F.mul(F.add(F.sub(ss,D),F.sub(ss,D)),F.inv(Q))
        chi=int(sp.legendre_symbol((-D[0])%p,p)) if F.phi is not None else int(sp.legendre_symbol(F.norm(D),p))
        U=(p if F.phi is not None else p*p)-chi;r=U
        assert F.trace_power(t,r)==(2,0)
        fs=factor_bound(U)
        for l,e,prime in fs:
            while r%l==0 and F.trace_power(t,r//l)==(2,0):r//=l
        lo=1
        for l,e,prime in fs:
            if prime and r%l==0:
                assert F.trace_power(t,r//l)!=(2,0)
                q=r
                while q%l==0:lo*=l;q//=l
        assert r%lo==0 and F.trace_power(t,r)==(2,0)
        out.append(dict(embedding=F.phi,field_degree=1 if F.phi is not None else 2,chi=chi,
                        bound=U,lower=lo,upper=r,exact=lo==r,unresolved=r//lo))
    return out
def residual(a,W):
    return a['lower']//math.gcd(a['lower'],M(W)),a['upper']//math.gcd(a['upper'],M(W))
def ranges(rs,W):
    # Norm vanishes if ANY embedding vanishes.
    b=[residual(x,W) for x in rs]
    return min(x[0] for x in b),min(x[1] for x in b)
def prediction(rs,W,j):
    bounds=[residual(x,W) for x in rs]
    if any(j%u==0 for l,u in bounds):return True
    if all(j%l!=0 for l,u in bounds):return False
    return None
def direct(p,a,E):
    # Independent full quaternion modular powering via 8 coefficients
    # (ordinary doubled scale cancels, because this is the normalized q).
    F=Field(p,None);q=tuple(F.val(z) for z in a['q'])
    def mul(x,y):
        s,b,c,d=x;w,i,j,k=y;m=F.mul;A=F.add;S=F.sub
        return (S(S(S(m(s,w),m(b,i)),m(c,j)),m(d,k)),
                A(A(S(m(s,i),m(d,j)),m(b,w)),m(c,k)),
                A(S(A(m(s,j),m(c,w)),m(b,k)),m(d,i)),
                A(A(S(m(s,k),m(c,i)),m(b,j)),m(d,w)))
    u=((1,0),(0,0),(0,0),(0,0))
    # Recover the scalar coefficient in Q^E=a+b*v; v norm is a unit,
    # so b=-dot(imag(Q^E),imag(Q))/(-D), i.e. dot/D.
    for bit in bin(E)[2:]:
        u=mul(u,u)
        if bit=='1':u=mul(u,q)
    h=(0,0)
    for v,w in zip(u[1:],q[1:]):h=F.add(h,F.mul(v,w))
    return F.mul(h,F.inv(F.val(a['D'])))
def verify_factor(r,p,q):
    assert sorted([r['factor'],r['cofactor']])==[p,q]
    a=SPEC[r['arm']];E=M(r['W'])*r['gap']
    # Use independent trace test at prime factors for potentially huge
    # exponent; equivalent to direct coefficient norm at each embedding.
    # The successful modular witness is also independently checked via
    # full quaternion power for bounded exponent bit length.
    N=p*q;H=direct(N,a,E)
    d=math.gcd(Field(N,None).norm(H),N) if r['method']!='twin_embedding' else math.gcd(math.gcd(*H),N)
    assert d==r['factor'],(r,d)
def inspect(c,w,raws,full=False):
    p,q=w['p'],w['q'];N=c['N'];assert p*q==N and sp.isprime(p) and sp.isprime(q)
    R={id:[rank(v,a) for v in (p,q)] for id,a in SPEC.items()}
    row=dict(id=c['id'],N=N,p=p,q=q,ranks=R,tests={})
    W=c['lift_width'];B=c['max_gaps']
    rb={id:[ranges(x,W) for x in pair] for id,pair in R.items()}
    row['minimum_bounds']=[min(x[i] for pair in rb.values() for x in pair) for i in (0,1)]
    row['quartic_field_embeddings']=sum(x['field_degree']==2 for pair in R.values() for rs in pair for x in rs)
    row['p2_plus1_embeddings']=sum(x['field_degree']==2 and x['chi']==-1 for pair in R.values() for rs in pair for x in rs)
    for name,r in raws.items():
        if 'result'in r:r=r['result']
        done=dict(status=r['status']);row['tests'][name]=done
        if r['status']=='FACTOR':
            assert sorted([r['factor'],r['cofactor']])==[p,q]
            if name=='twin':
                verify_factor(r,p,q);done['arm']=r['arm'];done['gap']=r['gap']
        if name=='twin' and full:
            checks=0;ind=0
            for group in r['ledger']:
                for a in group['channels']:
                    id=a['id'];rr=R[id]
                    for l in a['lifts']:
                        zz=[prediction(v,l['W'],1) for v in rr]
                        if None not in zz:assert l['gcd']==math.prod(v for v,b in zip((p,q),zz) if b)
                    if 'fold'in a:
                        f=a['fold'];lo=min(ranges(v,W)[0] for v in rr);hi=min(ranges(v,W)[1] for v in rr)
                        assert f['prefix']<hi
                        if f['prefix']<lo:checks+=1
                        else:ind+=1
                        if f['status']=='NO_COLLISION':assert f['prefix']==B
                        else:
                            assert lo<=f['gap']<=hi and f['prefix']==f['gap']-1
                            z=[prediction(v,W,f['gap']) for v in rr]
                            if None not in z:assert f['gcd']==math.prod(v for v,b in zip((p,q),z) if b)
            done.update(prefix_checks=checks,indeterminate_prefix_checks=ind)
        if name=='twin' and not full and r['status']=='UNKNOWN':
            # All first-stage/first-fold proper gcd opportunities must
            # have been seen. Full norm aliases can stop a channel.
            for id,pair in R.items():
                for w0 in (32,64,128,256):
                    z=[prediction(v,w0,1) for v in pair]
                    assert z!=[True,False] and z!=[False,True]
                    if z==[True,True]:break
                else:
                    z=[ranges(v,W) for v in pair]
                    if all(a==b for a,b in z):
                        L=min(a for a,b in z)
                        assert L>B or z[0][0]==z[1][0]
    return row
small=[load('small_'+n) for n in ('twin','original','scalar')]
out=[]
for c,w,*r in zip(pub['samples'][:-1],wit['witnesses'][:-1],*small):
    out.append(inspect(c,w,dict(zip(('twin','original','scalar'),r))))
print('PASS',len(out),'small cases and every factor witness; all twin UNKNOWN first-closure opportunities independently checked',flush=True)
for n in ('twin','original','scalar'):print(n,sum(x['tests'][n]['status']=='FACTOR' for x in out),flush=True)
for n in ('original','scalar'):print('twin vs',n,dict(collections.Counter((x['tests']['twin']['status'],x['tests'][n]['status']) for x in out)),flush=True)
# Large raw ledgers: factor bounds may remain partial for p²+1.
wide=[]
known=[dict(p=190635184592559057181,q=204949098093858627857),dict(p=57539712589178132336158544839,q=67709408810876008292431187723)]
for c,w in zip(pub['samples'][-1:]+pub['known_controls'],wit['witnesses'][-1:]+known):
    raw=load(c['id'])
    if 'result'not in raw:print(c['id'],raw['status'],flush=True);continue
    x=inspect(c,w,{'twin':raw},True);wide.append(x)
    print(c['id'],x['tests'],x['minimum_bounds'],'p²+1 embeddings',x['p2_plus1_embeddings'],flush=True)
(P/'audit_small.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
(P/'audit_wide.json').write_text(json.dumps(wide,separators=(',',':'))+'\n')
