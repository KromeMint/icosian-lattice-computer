"""Independent direct recurrence / literal pair grid vs packed rectangle."""
import random
from rectangle import *
rng=random.Random(928137)
n=0;grid=0;aliases=0
for trial in range(650):
    N=rng.randrange(101,50000)|1
    pair=rng.choice(pairs());d,S=get_states(N,pair)
    if d!=1:continue
    (RA,a),(RB,b)=S;m=rng.randrange(1,50);a=RA.power(a,m);b=RB.power(b,m)
    i,j=rng.randrange(1,30),rng.randrange(1,30);ni,nj=rng.randrange(1,32),rng.randrange(1,32)
    P=column_poly(RB,b,j,nj)
    tt=list(tracepowers(RB,b,j,nj))
    for h,(v,t) in enumerate(zip(evaluate(RA,a,P,i,ni),tracepowers(RA,a,i,ni)),i):
        x=RA.power(a,h);assert RA.ka(x[:2],x[:2])==t
        F=KONE
        for u in tt:F=RA.km(F,RA.ks(t,u))
        z=RA.norm(v);assert z==RA.km(F,F)
        n+=1
    w=rng.randrange(1,20)
    want={(i,j,d) for i,t in enumerate(tracepowers(RA,a,1,w),1) for j,u in enumerate(tracepowers(RB,b,1,w),1) if 1<(d:=RA.kgcd(RA.ks(t,u)))<N}
    st=dict(rows=0,nonunit_rows=0,refinements=0,aliases=0,complete_width=0,covered=0)
    got=grect(RA,a,RB,b,w,st)
    assert (got in want if got else not want),(N,w,got,want)
    if not got:assert st['covered']==w*w
    aliases+=st['aliases'];grid+=1
print('PASS',n,'packed row identities including exact norms; ',grid,'recursive rectangles; ',aliases,'full aliases refined')
