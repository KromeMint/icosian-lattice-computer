#!/usr/bin/env python3
"""V8: local relay grants and bounded credits, exact generic quaternion payloads."""
from native_lag_v7 import V,N,T,INV,qm,Z,Random,Counter
from itertools import permutations

def local_grants(pairs, turn=0, blocked=()):
    # Distinct source and destination ports; relay receive/send in separate stages.
    assert len({a for a,b in pairs})==len({b for a,b in pairs})==len(pairs)
    free=set(range(120))-set(blocked); pending=set(range(len(pairs))); out={}; rounds=0
    while pending:
        proposals={}
        for i in pending:
            a,b=pairs[i]; options=N[a]&N[b]&free
            if options:
                r=min(options,key=lambda x:(x-turn)%120)
                proposals.setdefault(r,[]).append(i)
        if not proposals:break
        for r,ids in proposals.items():
            i=min(ids,key=lambda i:(pairs[i][0]-turn)%120)
            out[i]=r;pending.remove(i);free.remove(r)
        rounds+=1
    return out,rounds

def oracle(pairs,blocked=(),witness=False):
    owner={};blocked=set(blocked)
    def augment(i,seen):
        a,b=pairs[i]
        for r in sorted(N[a]&N[b]-blocked):
            if r in seen:continue
            seen.add(r)
            if r not in owner or augment(owner[r],seen):owner[r]=i;return True
        return False
    for i in range(len(pairs)):augment(i,set())
    if witness:
        left=set(range(len(pairs)))-set(owner.values());right=set()
        while True:
            new=set().union(*(N[pairs[i][0]]&N[pairs[i][1]]-blocked for i in left)) if left else set()
            if new==right:break
            right=new;left.update(owner[r] for r in right if r in owner)
        assert len(left)-len(right)==len(pairs)-len(owner)
        return len(owner),sorted(left),sorted(right)
    return len(owner)

def transfer(a,b,r,p):
    assert r in N[a]&N[b]
    x=qm(V[a],p); y=qm(V[T[r][INV[a]]],x)
    z=qm(V[T[b][INV[r]]],y)
    assert qm(V[INV[b]],z)==p

def routing():
    rng=Random(8128);print('common relay census',sorted(Counter(len(N[a]&N[b]) for a in range(120) for b in range(120)).items()))
    for size in (4,8,16,32,60,90,120):
        matched=opt=full=short=worst=0; gap_example=None; deficient=0; hall=None
        for k in range(100):
            pairs=list(zip(rng.sample(range(120),size),rng.sample(range(120),size)))
            g,r=local_grants(pairs,k);o=oracle(pairs)
            assert len(set(g.values()))==len(g) and len(g)<=o
            if o<size:
                deficient+=1
                if hall is None:
                    _,left,right=oracle(pairs,witness=True);hall=([pairs[i] for i in left],right)
            if len(g)<o and gap_example is None:gap_example=pairs
            matched+=len(g);opt+=o;full+=len(g)==size;short+=len(g)<o;worst=max(worst,r)
            for i,w in g.items():
                a,b=pairs[i];transfer(a,b,w,tuple((2*rng.getrandbits(32),-2*rng.getrandbits(32)) for _ in range(4)))
        print('size',size,'local',matched,'oracle',opt,'full_batches',full,'suboptimal_batches',short,'max_rounds',worst,'oracle_deficient_batches',deficient)
        if hall: print('Hall witness',len(hall[0]),len(hall[1]),hall)
        if gap_example and size==8: print('eight-request greedy counterexample',gap_example)
    # Adversarial control: all four orthogonal-plane sources share the same four relays.
    a,b=next((a,b) for a in range(120) for b in N[a]);common=N[a]&N[b]
    plane=sorted(set.intersection(*(N[r] for r in common)))
    pairs=next(list(zip(plane,p)) for p in permutations(plane) if all(y in N[x] for x,y in zip(plane,p)))
    assert len(pairs)==4 and all(N[x]&N[y]==common for x,y in pairs)
    g,_=local_grants(pairs);assert len(g)==4
    g,_=local_grants(pairs,blocked={min(common)});assert len(g)==oracle(pairs,{min(common)})==3
    print('shared-four relay bottleneck: 4/4 free, 3/4 with one unavailable')

def credits():
    # Independent link tokens: free + in-flight + occupied + returning = capacity.
    # Delays modeled explicitly; source cannot reuse a credit before return.
    rng=Random(8229)
    for cap in (1,2,4,30):
        total=1200; free=cap; flight=[]; resident=[]; returning=[]; sent=done=peak=stall=0; t=0
        while done<total or returning:
            t+=1
            for x in returning[:]:
                if x<=t:returning.remove(x);free+=1
            for x in flight[:]:
                if x[0]<=t:flight.remove(x);resident.append(x[1])
            if resident and rng.randrange(4)==0:
                resident.pop(0);done+=1;returning.append(t+rng.randint(1,30))
            if sent<total:
                if free:
                    free-=1;flight.append((t+rng.randint(1,30),sent));sent+=1
                else:stall+=1
            assert free+len(flight)+len(resident)+len(returning)==cap
            peak=max(peak,len(resident));assert len(resident)<=cap
        assert sent==done==total and free==cap
        print('credit capacity',cap,'delivered',done,'peak resident',peak,'blocked sends',stall,'elapsed model ticks',t)
if __name__=='__main__':routing();credits()
