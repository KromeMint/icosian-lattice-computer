#!/usr/bin/env python3
"""V9: exact mixed-plate routing census and explicit two-bank overflow model."""
from native_lag_v8 import local_grants,oracle
from native_lag_v4 import V,N,Z,dot,prod,conj,sig,canon,Random,Counter
S=[sig((v,1))[0] for v in V]
U=V+sorted(set(S)-set(V)); assert len(U)==216
X=[{j for j,b in enumerate(U) if dot(a,b)==Z} for a in V]
def candidates(pairs,mode):
    base=[N[a]&N[b] for a,b in pairs]
    if mode=='direct':return [X[a]&X[b] for a,b in pairs]
    if mode=='bank':return [x|{120+r for r in x} for x in base]
    return base

def grants(pairs,options,turn=0):
    pending=set(range(len(pairs)));used=set();out={}
    while pending:
        props={}
        for i in sorted(pending):
            free=options[i]-used
            if free:
                r=min(free,key=lambda r:(r>=120,(r%120-turn)%120,r))
                props.setdefault(r,[]).append(i)
        if not props:break
        for r,ids in props.items():
            i=min(ids,key=lambda i:(pairs[i][0]-turn)%120)
            out[i]=r;used.add(r);pending.remove(i)
    assert len(used)==len(out)
    return out

def optimum(options):
    owner={}
    def visit(i,seen):
        for r in sorted(options[i]-seen):
            if r in seen:continue
            seen.add(r)
            if r not in owner or visit(owner[r],seen):owner[r]=i;return True
        return False
    for i in range(len(options)):visit(i,set())
    return len(owner)

def transfer(a,b,r,p,mode):
    A,B=canon(V[a],1),canon(V[b],1)
    if mode=='bank' and r>=120:
        # Explicit seam: conjugate the framed input, and undo at output.
        R=canon(S[r-120],1); A,B=sig(A),sig(B); p0=sig(p)
    else:R=canon(U[r],1);p0=p
    assert dot(A[0],R[0])==Z and dot(B[0],R[0])==Z
    x=prod(A,p0);y=prod(prod(R,conj(A)),x);z=prod(prod(B,conj(R)),y)
    got=prod(conj(B),z)
    if mode=='bank' and r>=120:got=sig(got)
    assert got==p

def main():
    rng=Random(9009); tests=0; added=0
    for a in range(120):
        for b in range(120):
            for r in (X[a]&X[b])-(N[a]&N[b]):
                p=(tuple((rng.randrange(-100,101),rng.randrange(-100,101)) for _ in range(4)),0)
                transfer(a,b,r,p,'direct');added+=1
    print('direct added relay paths',added)
    for size in (4,8,16,32,60,90,120):
        stats={m:[0,0,0,0] for m in ('base','direct','bank')}
        for k in range(100):
            pairs=list(zip(rng.sample(range(120),size),rng.sample(range(120),size)))
            for mode,s in stats.items():
                opts=candidates(pairs,mode);g=grants(pairs,opts,k);o=optimum(opts)
                assert len(g)<=o
                if mode=='base':assert len(g)==len(local_grants(pairs,k)[0]) and o==oracle(pairs)
                s[0]+=len(g);s[1]+=o;s[2]+=len(g)==size;s[3]+=sum(r>=120 for r in g.values())
                if mode!='base':
                    for i,r in g.items():
                        p=(tuple((rng.getrandbits(127),-rng.getrandbits(127)) for _ in range(4)),0)
                        transfer(*pairs[i],r,p,mode);tests+=1
        print(size,stats,flush=True)
    # Deliberate full-permutation obstruction at every original relay.
    census=Counter();roundmax=0;transfers=0
    for r in range(120):
        near=sorted(N[r]);far=sorted(set(range(120))-N[r]);perm=list(range(120))
        for a,b in zip(near,far):perm[a]=b;perm[b]=a
        pairs=list(enumerate(perm));opts=candidates(pairs,'base');assert all(r not in x for x in opts)
        vals=[]
        for mode in ('base','direct','bank'):
            o=candidates(pairs,mode);g=grants(pairs,o,r);vals.extend((len(g),optimum(o)))
        census[tuple(vals)]+=1
        # Explicit seat reservations per batch; no new arrivals until these drain.
        pending=pairs[:];rounds=0
        while pending:
            o=candidates(pending,'bank');g=grants(pending,o,r+rounds);assert g
            assert len({pending[i][1] for i in g})==len(g)
            pending=[p for i,p in enumerate(pending) if i not in g];transfers+=len(g);rounds+=1
        roundmax=max(roundmax,rounds)
    print('adversarial cases',sum(census.values()),'full matches per mode', [sum(n for row,n in census.items() if row[i]==120) for i in range(6)],'minimum matches',[min(row[i] for row in census) for i in range(6)])
    print('adversarial batch drain transfers',transfers,'max batches',roundmax,'random exact transfers',tests)
if __name__=='__main__':main()
