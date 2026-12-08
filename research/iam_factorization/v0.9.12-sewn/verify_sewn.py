import random,math
from fractions import Fraction
from carrier import *
from sewn_geometry import *
from rational_rect import *
from sewn_solver import alpha
from plane_fold import first_nonunit
from twin_geometry import data
rng=random.Random(773553)
V=vertices();C=clocks();count=0
for sew in sewings():
    f=lambda q:tau(q,*sew)
    assert set(map(f,V))==set(V)
    assert all(f(f(q))==q for q in V)
    for q in V:
        for r in V:
            assert f(qmul(q,r))==qmul(f(q),f(r));count+=1
    for c in C:
        for n,q in enumerate(c):
            assert f(c[(n+1)%30])==chain((f(G5),f(q),f(H)))
print('PASS',count,'ordered multiplication checks, six involutive node/clock transports')
# Compare the trace fold to direct modular trace products; no divisions by phase differences.
ct=rec=aliases=single=0
for _ in range(450):
    N=rng.randrange(17,20000)|1;ta,tb=(rng.randrange(N) for _ in range(2))
    RA,a=spectral(ta,N);ilo,jlo=rng.randrange(1,20),rng.randrange(1,20);ni,nj=rng.randrange(1,25),rng.randrange(1,25)
    P=column_poly(tb,jlo,nj,N);cols=list(trseq(tb,jlo,nj,N))
    for t,v in zip(trseq(ta,ilo,ni,N),evaluate(RA,a,P,ilo,ni)):
        f=1
        for u in cols:f=f*(t-u)%N
        assert RA.norm(v)==f*f%N;ct+=1
    W=rng.randrange(3,22);ss=stats()
    got=grect(N,ta,tb,W,ss)
    want={(i,j,d) for i,t in enumerate(trseq(ta,1,W,N),1) for j,u in enumerate(trseq(tb,1,W,N),1) if 1<(d:=math.gcd(t-u,N))<N}
    assert (got in want if got else not want)
    aliases+=ss['aliases'];rec+=1
    t=rng.choice(catalogue()['words'])['t'];R,U,d=alpha(t,N)
    if d!=1:continue
    U=R.pow(U,rng.randrange(1,30));B=rng.randrange(1,220)
    want=next(((j,d) for j in range(1,B+1) if (d:=math.gcd(R.pow(U,j)[1],N))>1),None)
    r=first_nonunit(R,U,B,rng.randrange(1,25),'gmp')
    assert want==((r['gap'],r['gcd']) if 'gap'in r else None)
    single+=1
print('PASS',ct,'rational folded row identities;',rec,'rectangle comparisons;',aliases,'full aliases refined;',single,'single fold comparisons')
