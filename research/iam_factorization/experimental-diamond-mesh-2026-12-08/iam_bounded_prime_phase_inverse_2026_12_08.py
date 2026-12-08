#!/usr/bin/env python3
"""Clip a phase inverse to a declared integer interval, then solve the
remaining direction with a fixed-state, positive Fibonacci-step walk.
No hidden tick or unresolved prime-order logarithm supplied to the solver."""
from iam_prime_curve_phase_inverse_2026_12_08 import *
def fibonacci_steps(limit,rng,lanes=30):
    f=[1,2]
    while f[-1]<limit:f.append(f[-1]+f[-2])
    pool=f[max(0,len(f)-7):]
    # Two independent Fibonacci step components, fixed number of routes.
    steps=[rng.choice(pool)+rng.choice(pool) for _ in range(lanes-1)]+[1]
    rng.shuffle(steps)
    return steps

def bounded_walk(E,G,H,hi,order,rng,retries=5):
    """Return j in [0,hi] if H=jG. Positive jumps, one saved endpoint.
    All success claims independently checked; returning None is unresolved."""
    if H is None:return 0,0,0,0
    if hi<0:return None,0,0,0
    if hi==0:return None,0,0,0
    assert hi<order
    root=isqrt(hi)+1;work=0
    for attempt in range(1,retries+1):
        sizes=fibonacci_steps(root,rng)
        routes=[scalar(E,s,G) for s in sizes]
            # Fixed count and exact integer distances.
        tame_steps=max(64,(3*hi+sum(sizes)//30-1)//max(1,sum(sizes)//30))
        T=scalar(E,hi,G);td=0
        for _ in range(tame_steps):
            k=0 if T is None else (T[0]^(T[1]<<1))%len(sizes)
            T=add(E,T,routes[k]);td+=sizes[k]
        work+=tame_steps
        assert T==scalar(E,hi+td,G)
        # No modular-distance wrap in this application.
        assert hi+td+max(sizes)<order
        W=H;wd=0
        while wd<=hi+td:
            if W==T:
                j=hi+td-wd
                if 0<=j<=hi and verify(E,j,G,H):
                    return j,work,attempt,len(routes)
                break
            k=0 if W is None else (W[0]^(W[1]<<1))%len(sizes)
            W=add(E,W,routes[k]);wd+=sizes[k];work+=1
    return None,work,retries,30

def compiled_bounded_walk(E,G,H,hi,order,rng,cap=200000000):
    if H is None:return 0,0,0,0
    binary=D/'prime_relation'/'prime_curve_bounded_walk'
    if not binary.exists():binary=D/'prime_curve_bounded_walk'
    z=subprocess.run([str(binary),str(E.F.p),str(E.A),str(order),str(G[0]),str(G[1]),str(H[0]),str(H[1]),str(hi),str(rng.getrandbits(64)),str(cap)],capture_output=True,text=True,check=True).stdout.split()
    j=int(z[1]) if z[0]=='FOUND' else None
    if j is not None:assert 0<=j<=hi and verify(E,j,G,H)
    return j,int(z[3]),int(z[5]),30

def solve_bounded(B,targets,phase,bound,mode,seed,maxbits,cap):
    a,M,stats,unresolved=recover(B,targets,phase,mode,seed,maxbits,cap)
    assert a<bound
    hi=(bound-1-a)//M
    if hi==0:
        return a,M,hi,stats,unresolved,dict(steps=0,attempts=0,retained=0)
    rng=Random(seed+701)
    for (E,m,fac),R in zip(B,targets):
        for ell,e in fac.items():
            if gcd(ell,M)!=1 or ell<=hi:continue
            G0=scalar(E,m//ell,(0,1));H0=scalar(E,m//ell,R)
            # If e>1, m//ell still projects onto the prime order ell subgroup.
            G=scalar(E,M%ell,G0);H=sub(E,H0,scalar(E,a%ell,G0))
            assert scalar(E,ell,G) is None and G is not None
            j,work,attempts,retained=(compiled_bounded_walk(E,G,H,hi,ell,rng) if mode=="compiled" and hi<(1<<60) else bounded_walk(E,G,H,hi,ell,rng))
            if j is not None:
                tick=a+M*j
                assert tick<bound and tick%30==phase
                if all(scalar(F,tick,(0,1))==Q for (F,n,fs),Q in zip(B,targets)):
                    return tick,M,hi,stats,unresolved,dict(steps=work,attempts=attempts,retained=retained,prime_order=ell)
            return None,M,hi,stats,unresolved,dict(steps=work,attempts=attempts,retained=retained,prime_order=ell)
    return None,M,hi,stats,unresolved,dict(steps=0,attempts=0,retained=0,reason='no suitable residual component')

if __name__=='__main__':
    rows=[json.loads(s) for s in (D/'large_prime_field_counts_80.jsonl').read_text().splitlines()]
    period=next(r for r in rows if r['event']=='dual_period');p=period['p'];T=period['joint_h30_period']
    B=[]
    for row in rows:
        if row['event']!='curve_order' or row['p']!=p:continue
        F=GF(p,row['root']);E=GeneralCurve(F,F.phi);m=row['seed_order'];fac=factorint(m);B.append((E,m,fac))
    bits=int(sys.argv[1]) if len(sys.argv)>1 else 120
    mode=sys.argv[2] if len(sys.argv)>2 else 'walk'
    cap=int(sys.argv[3]) if len(sys.argv)>3 else 18000000
    maxbits=int(sys.argv[4]) if len(sys.argv)>4 else 44
    bound=1<<bits
    hidden=Random(192812042+bits).randrange(bound);phase=hidden%30
    targets=[scalar(E,hidden,(0,1)) for E,m,fac in B]
    t=perf_counter();k,M,hi,stats,u,w=solve_bounded(B,targets,phase,bound,mode,86712,maxbits,cap)
    if k is not None:assert k==hidden
    emit(event='bounded_inverse',p=p,period=T,period_bits=T.bit_length(),bound=bound,bound_bits=bits,hidden_tick=hidden,
         targets=targets,h30=phase,recovered_tick=k,status='PHASE_RECOVERED' if k is not None else 'UNRESOLVED',
         phase_modulus=M,phase_bits=M.bit_length(),residual_hi=hi,residual_bits=hi.bit_length(),
         phase_mode=mode,phase_steps=sum(r['steps'] for r in stats),phase_retained=max((r['retained'] for r in stats),default=0),
         guide=w,unresolved_before_bound=u,components=stats,wall=perf_counter()-t)
