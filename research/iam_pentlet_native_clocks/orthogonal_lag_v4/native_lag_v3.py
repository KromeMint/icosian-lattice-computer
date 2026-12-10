#!/usr/bin/env python3
"""v3: signed orthogonal route accumulation; bounded generic payload transport."""
from native_lag_v2 import *
from functools import cmp_to_key

def sign(x):
    a,b=x; u=2*a+b; v=b
    if not u:return (v>0)-(v<0)
    if not v:return (u>0)-(u<0)
    if (u>0)==(v>0):return (u>0)-(u<0)
    z=u if u*u>5*v*v else v
    return (z>0)-(z<0)

raw=[[dot(a,b) for b in V] for a in V]
keys=sorted({v for row in raw for v in row},key=cmp_to_key(lambda a,b:sign(sub(a,b))))
rank={v:k for k,v in enumerate(keys)}
D=[[rank[v] for v in row] for row in raw]

def winners(c,ws):
    m=max(D[c][w] for w in ws)
    return [w for w in ws if D[c][w]==m]

def seek(seed,mot):
    counts=Counter(); opts=[]; fixed=Counter(); single=0
    for a in REF:
        seq=[];x=seed
        for _ in range(30):seq.append(N[a]&N[x]);x=mot[x]
        for c in range(120):
            ws=[winners(c,w) for w in seq]
            single+=all(len(w)==1 for w in ws)
            for d in sorted(N[c]):
                best=[winners(d,w) for w in ws]
                if all(len(w)==1 for w in best):
                    h=E
                    for w in best:h=T[h][T[INV[a]][w[0]]]
                    fixed[ORD[h]]+=1
                for k,mov in enumerate((C,CI)):
                    h=E;y=d
                    for w in ws:
                        best=winners(y,w);y=mov[y]
                        if len(best)!=1:break
                        h=T[h][T[INV[a]][best[0]]]
                    else:
                        counts[ORD[h]]+=1
                        if ORD[h]==4:opts.append((a,c,d,k))
    assert single==0 and fixed[4]==0 and opts
    print('single',single,'fixed',dict(sorted(fixed.items())),'moving',dict(sorted(counts.items())), 'order4',len(opts))
    return set(opts)

def route_factor(x,seed,mot,opt):
    a,c,d,k=opt; y=seed; ref=d; rm=(C,CI)[k]
    for _ in range(30):
        if y==x:break
        y=mot[y];ref=rm[ref]
    else:raise ValueError('unregistered seat')
    ws=winners(ref,winners(c,N[a]&N[x]));assert len(ws)==1
    w=ws[0];r=T[INV[a]][w];s=T[INV[w]][x]
    assert T[r][s]==T[INV[a]][x] and ORD[r]==ORD[s]==4
    return r

def fs(x,seed,ch,mot,opt):return (*factors(x,ch),route_factor(x,seed,mot,opt))

def window(x,seed,ch,mot,opt,n):
    hs=(E,)*(len(ch)+1)
    for _ in range(n):
        hs=tuple(T[h][f] for h,f in zip(hs,fs(x,seed,ch,mot,opt)));x=mot[x]
    return x,hs

def jump(state,seed,ch,mot,opt,n):
    x,*hs=state; k,r=divmod(n,30)
    if k:
        y,mon=window(x,seed,ch,mot,opt,30);assert y==x
        hs=[T[h][gp(m,k)] for h,m in zip(hs,mon)]
    x,f=window(x,seed,ch,mot,opt,r)
    return (x,*(T[h][g] for h,g in zip(hs,f)))

def age(s,e,seed,ch,mot,opt):
    x=s[0];r=0
    while x!=e[0] and r<30:x=mot[x];r+=1
    if r==30:return None
    z=jump(s,seed,ch,mot,opt,r);_,mon=window(x,seed,ch,mot,opt,30)
    matches=[]
    for n in range(r,1800,30):
        if z==e:matches.append(n)
        z=(x,*(T[h][m] for h,m in zip(z[1:],mon)))
    return matches[0] if len(matches)==1 else None

def main():
    rng=Random(1800); lanes=choose_lanes(True); opts=[]; total=alias=old_alias=0
    for i,(seed,ch,mot,p) in enumerate(lanes):
        choices=seek(seed,mot);opts.append(choices)
        opt=min(choices); s=(seed,E,E,E);z=s;seen=set()
        _,mon=window(seed,seed,ch,mot,opt,30)
        assert lcm(*(ORD[m] for m in mon))==60
        for n in range(1800):
            assert z not in seen and age(s,z,seed,ch,mot,opt)==n
            seen.add(z);z=jump(z,seed,ch,mot,opt,1);total+=1
        assert z==s
        for _ in range(500):
            t=jump(s,seed,ch,mot,opt,rng.randrange(1800));n=rng.randrange(1800)
            e=jump(t,seed,ch,mot,opt,n)
            assert age(t,e,seed,ch,mot,opt)==n
            assert jump(t,seed,ch,mot,opt,n+1800)==e;alias+=1
            e2=jump(t,seed,ch,mot,opt,n+900)
            assert e2[:3]==e[:3] and e2[3]!=e[3];old_alias+=1
            total+=1
        print('lane',i,'opt',opt,'orders',[ORD[m] for m in mon],'period',1800)
    assert not set.intersection(*opts)
    print('lag tests',total,'new alias controls',alias,'old alias resolved',old_alias)
    # Exercise all four raw golden quaternion recurrence lanes with delayed transfers.
    cfg=[(s,ch,m,min(o)) for (s,ch,m,p),o in zip(lanes,opts)]
    snaps=[(s,E,E,E) for s,ch,m,o in cfg]; messages=checks=0;maxlag=0
    deps=((3,),(1,2),(1,),(3,0));zero=(Z,)*4
    qa=lambda a,b:tuple(add(x,y) for x,y in zip(a,b))
    qn=lambda a:tuple(neg(x) for x in a)
    for width in (16,127,521,2048):
        P=tuple((2*rng.getrandbits(width),-2*rng.getrandbits(width)) for _ in range(4))
        vals=[zero]*4;a=b=zero
        for _ in range(120):
            inj=P if rng.randrange(2) else zero
            sent=snaps.copy();received=[{} for _ in range(4)];elapsed=0
            for lag,dst,src in sorted((rng.randrange(1800),d,s) for d,ss in enumerate(deps) for s in ss):
                snaps=[jump(st,*c,lag-elapsed) for st,c in zip(snaps,cfg)];elapsed=lag
                assert age(sent[src],snaps[src],*cfg[src])==lag
                received[dst][src]=route_transfer(sent[src][0],snaps[dst][0],vals[src],rng)
                maxlag=max(maxlag,lag);messages+=1
            vals=[qa(received[0][3],inj),qa(qa(received[1][1],received[1][2]),inj),received[2][1],qa(qa(received[3][3],received[3][0]),qa(inj,inj))]
            a,b=qa(qa(a,b),inj),qa(a,inj)
            assert vals==[a,b,qa(a,qn(b)),qa(a,b)]
            snaps=[jump(st,*c,1) for st,c in zip(snaps,cfg)];checks+=4
        print('payload width',width,'final max limb',max(abs(z).bit_length() for v in vals for pair in v for z in pair))
    print('transport',messages,'lane checks',checks,'maximum lag',maxlag)
    # Independent scalar lift check; not integrated into the packet protocol.
    # Multiplication by phi: (a,b)->(b,a+b). Conjugate scale psi=1-phi.
    u=(1,0);seen=set()
    for n in range(7201):
        assert u not in seen;seen.add(u)
        v=(u[1],u[0]+u[1]);assert (v[1]-v[0],v[0])==u
        assert mul(u,(0,1))==v
        prev=u;u=v
    print('radial lift distinct',len(seen),'final limb bits',max(abs(x).bit_length() for x in prev))

if __name__=='__main__':main()
