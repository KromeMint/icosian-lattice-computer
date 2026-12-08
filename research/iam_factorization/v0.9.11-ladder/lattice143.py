"""POST-RUN oracle diagnostic, NOT a factorization algorithm.
Compute exact shortest signed lattice vector for small enough known
prime-field subgroup; candidate width is disclosed, not exponent fed to solver."""
from pathlib import Path
import sys,math,json
import sympy as sp
P=Path(__file__).resolve().parent
A=P.parent/'iam-factorization-v0_9_10-lift'
if not A.exists():A=P.parent/'v0.9.10-lift'
sys.path.insert(0,str(A))
from cross_phase import pairs
from envelope import events_through,product
from twin_fold import Ring
from cached_lift import tp
from twin_geometry import trace
d=json.loads((P/'diagnostic143.json').read_text());p=d['p'];W=65536
M=product(l for _,l in events_through(W))
ell=2732680405303;assert sp.isprime(ell)
R=Ring(p,(0,0))
def eigen(s,D,phi):
    a=(s[0]+phi*s[1])%p;v=(D[0]+phi*D[1])%p
    t=(2*(a*a-v)*pow((a*a+v)%p,-1,p))%p
    root=int(sp.sqrt_mod((t*t-4)%p,p))
    x=(t+root)*pow(2,-1,p)%p
    assert (x+pow(x,-1,p))%p==t
    g=pow(x,M%(p-1),p)
    assert g!=1 and pow(g,ell,p)==1
    return g
def shortest(d,r):
    u=(r,0);v=(d,1)
    def dot(a,b):return a[0]*b[0]+a[1]*b[1]
    while True:
        if dot(v,v)<dot(u,u):u,v=v,u
        x=dot(u,v);n=dot(u,u)
        k=(2*x+n)//(2*n)
        if k==0:break
        v=(v[0]-k*u[0],v[1]-k*u[1])
    B=max(map(abs,u))
    # Exact finite coefficient bounds via determinant.
    amax=B*(abs(v[0])+abs(v[1]))//r
    bmax=B*(abs(u[0])+abs(u[1]))//r
    assert abs(u[0]*v[1]-u[1]*v[0])==r
    candidates=[]
    for a in range(-amax,amax+1):
        for b in range(-bmax,bmax+1):
            if a==b==0:continue
            x,y=a*u[0]+b*v[0],a*u[1]+b*v[1]
            assert (x-d*y)%r==0
            candidates.append((max(abs(x),abs(y)),abs(x),abs(y),x,y))
    best=min(candidates)
    assert best[1]>0 and best[2]>0
    return best,dict(basis=[u,v],a_bound=amax,b_bound=bmax,initial_width=B)
out=[];tables={}
m=math.isqrt(ell)+1
for z in d['rows']:
    v=z['widths'][str(W)]
    if z['p']!=p or z['phi'] is None or v['upper']!=[ell,ell] or not v['exact']:continue
    if any(a['character']!=1 for a in z['ranks']):continue
    a,b=[eigen(*pairs()[z['pair']][k][:2],z['phi']) for k in ('A','B')]
    # Build a shared table in the known prime field. Cache only one base.
    if not tables:
        print('building diagnostic table',m,'baby steps',flush=True)
        x=1;T={}
        for j in range(m):T[x]=j;x=x*a%p
        tables[a]=T
    base,T=next(iter(tables.items()));g=pow(pow(base,m,p),-1,p)
    def log(x):
        for k in range(m):
            j=T.get(x)
            if j is not None:return (k*m+j)%ell
            x=x*g%p
        raise ValueError('not subgroup')
    i0,j0=log(a),log(b)
    assert pow(base,i0,p)==a and pow(base,j0,p)==b
    k=j0*pow(i0,-1,ell)%ell
    best,cert=shortest(k,ell)
    B,i,j,x,y=best
    assert pow(a,x%ell,p)==pow(b,y%ell,p)
    result=dict(pair=z['pair'],phi=z['phi'],rank=ell,relative_log=k,width=B,i=i,j=j,signed=[x,y],certificate=cert)
    out.append(result)
    print('pair',z['pair'],'embedding',z['phi'],'exact shortest radius',B,flush=True)
(P/'lattice143.json').write_text(json.dumps(out,indent=2)+'\n')
print('smallest',min(out,key=lambda x:x['width']),flush=True)
