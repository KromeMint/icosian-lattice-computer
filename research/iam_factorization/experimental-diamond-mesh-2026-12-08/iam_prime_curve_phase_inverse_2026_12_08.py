#!/usr/bin/env python3
"""Blind phase recovery in split golden curves with fixed-size collision state.
Comparison uses the standard interval table where affordable. This is a
prime-power discrete-log decomposition, not a general discrete-log shortcut.
"""
from pathlib import Path
from math import gcd,isqrt,lcm,prod
from random import Random
from time import perf_counter
from collections import defaultdict
import json,sys,subprocess
from sympy import factorint
from iam_large_prime_field_stress_2026_12_08 import GF,GeneralCurve,jacobian_mul,certify
D=Path(__file__).resolve().parent

def emit(**r):print(json.dumps(r),flush=True)
def add(E,P,Q):return E.add(P,Q)
def scalar(E,k,P):return None if P is None else jacobian_mul(E,k,P)
def sub(E,P,Q):return E.add(P,E.neg(Q))
def verify(E,k,G,H):return scalar(E,k,G)==H

def table_log(E,G,H,r):
    """Ordinary interval collision baseline on a certified prime-order digit."""
    n=isqrt(r-1)+1;T={};P=None
    for i in range(n):T.setdefault(P,i);P=add(E,P,G)
    J=E.neg(P);Q=H
    for i in range(n+1):
        if Q in T:
            k=(i*n+T[Q])%r
            assert verify(E,k,G,H)
            return k,n+i, len(T)
        Q=add(E,Q,J)
    raise AssertionError('no logarithm in certified cyclic digit')

def fixed_walk_log(E,G,H,r,rng,limit,lanes=30):
    """R-adding collision recurrence, Brent checkpointing; O(lanes) points.
    X=aG+bH is invariant. No storage of visited point addresses.
    Returns a verified scalar or None on declared work cap."""
    if H is None:return 0,0,0
    if H==G:return 1,0,0
    if r<=31:
        Q=None
        for k in range(r):
            if Q==H:return k,k,0
            Q=add(E,Q,G)
        raise AssertionError('not in subgroup')
    steps=attempts=0
    while steps<limit:
        attempts+=1
        # Fixed route generators; independent from the hidden phase.
        routes=[]
        for _ in range(lanes):
            a,b=rng.randrange(r),rng.randrange(r)
            Q=add(E,scalar(E,a,G),scalar(E,b,H))
            routes.append((Q,a,b))
        def advance(state):
            X,a,b=state
            j=0 if X is None else (X[0]^(X[1]<<1))%lanes
            Q,c,d=routes[j]
            return (add(E,X,Q),(a+c)%r,(b+d)%r)
        a,b=rng.randrange(r),rng.randrange(r)
        saved=(add(E,scalar(E,a,G),scalar(E,b,H)),a,b)
        runner=advance(saved);steps+=1
        power=1;lam=1
        while saved[0]!=runner[0] and steps<limit:
            if lam==power:
                saved=runner;power*=2;lam=0
            runner=advance(runner);steps+=1;lam+=1
        if saved[0]!=runner[0]:return None,steps,attempts
        # saved.a + k*saved.b = runner.a + k*runner.b.
        den=(runner[2]-saved[2])%r
        if den:
            k=(saved[1]-runner[1])*pow(den,-1,r)%r
            assert verify(E,k,G,H)
            return k,steps,attempts
        # Degenerate collision: use a different route family, not the secret.
    return None,steps,attempts

def compiled_walk_log(E,G,H,r,rng,limit):
    if H is None:return 0,0,0
    if H==G:return 1,0,0
    assert E.F.root is not None and E.B==1 and r<1<<63
    binary=D/'prime_relation'/'prime_curve_fixed_walk'
    if not binary.exists():binary=D/'prime_curve_fixed_walk'
    z=subprocess.run([str(binary),str(E.F.p),str(E.A),str(r),str(G[0]),str(G[1]),str(H[0]),str(H[1]),str(rng.getrandbits(64)),str(limit)],capture_output=True,text=True,check=True).stdout.split()
    k=int(z[1]) if z[0]=='FOUND' else None
    if k is not None:assert verify(E,k,G,H)
    return k,int(z[3]),int(z[5])

def merge(a,m,b,n):
    """Generalized CRT intersection, also valid for overlapping periods."""
    g=gcd(m,n);assert (b-a)%g==0
    n1=n//g;k=0 if n1==1 else ((b-a)//g)*pow(m//g,-1,n1)%n1
    M=m*n1
    return (a+m*k)%M,M

def inverse_component(E,P,R,m,ell,e,rng,mode,step_cap):
    u=ell**e;G=scalar(E,m//u,P);H=scalar(E,m//u,R)
    assert scalar(E,u,G) is None and scalar(E,u//ell,G) is not None
    assert scalar(E,u,H) is None
    base=scalar(E,u//ell,G);k=0;steps=retained=attempts=digits=0
    for j in range(e):
        Q=scalar(E,ell**(e-1-j),sub(E,H,scalar(E,k,G)))
        # For prime order, this is exactly the j-th base-ell digit times base.
        if mode=='table':
            x,work,memory=table_log(E,base,Q,ell);tries=1
        else:
            x,work,tries=(compiled_walk_log(E,base,Q,ell,rng,step_cap) if mode=='compiled' and ell.bit_length()>=32 else fixed_walk_log(E,base,Q,ell,rng,step_cap))
            memory=30 if ell>31 else 0
        steps+=work;retained=max(retained,memory);attempts+=tries
        if x is None:break
        k+=x*ell**j;digits+=1
        assert scalar(E,ell**(e-1-j),sub(E,H,scalar(E,k,G))) is None
    modulus=ell**digits
    if digits==e:assert scalar(E,k,G)==H
    return k,modulus,dict(ell=ell,e=e,digits=digits,steps=steps,retained=retained,attempts=attempts)

def recover(branches,targets,clock_phase,mode,seed,max_prime_bits,step_cap):
    """No secret scalar argument. Inputs are curve points and the h30 phase."""
    rng=Random(seed);a,M=clock_phase,30;stats=[];unresolved=[]
    for (E,m,fac),R in zip(branches,targets):
        P=(0,1)
        for ell,e in fac.items():
            if ell.bit_length()>max_prime_bits:
                unresolved.append(dict(ell=ell,e=e,root=E.F.root,reason='declared prime-order work boundary'))
                continue
            t=perf_counter();k,u,row=inverse_component(E,P,R,m,ell,e,rng,mode,step_cap)
            row.update(root=E.F.root,seconds=perf_counter()-t)
            stats.append(row)
            if u<ell**e:unresolved.append(dict(ell=ell,e=e,recovered_modulus=u,root=E.F.root,reason='walk cap'))
            a,M=merge(a,M,k,u)
    return a,M,stats,unresolved

def experiment(filename,bits,trials,mode,maxbits,cap):
    rows=[json.loads(s) for s in (D/filename).read_text().splitlines()]
    period=next(r for r in rows if r['event']=='dual_period' and r['p'].bit_length()==bits)
    p=period['p'];certificate=next(r['certificate'] for r in rows if r['event']=='prime_certificate' and r['certificate']['p']==p)
    assert certify(certificate)
    branch_rows=[r for r in rows if r['event']=='curve_order' and r['p']==p]
    B=[]
    for row in branch_rows:
        F=GF(p,row['root']);E=GeneralCurve(F,F.phi);m=row['seed_order'];fac=factorint(m)
        assert scalar(E,m,(0,1)) is None
        assert all(scalar(E,m//ell,(0,1)) is not None for ell in fac)
        B.append((E,m,fac))
    T=lcm(30,*[m for E,m,fac in B]);assert T==period['joint_h30_period']
    secrets=Random(811260+bits)
    for i in range(trials):
        # The harness alone knows the hidden tick. Recover receives point tuple
        # and phase residue, not the tick or any prime-power residues.
        hidden=secrets.randrange(T)
        targets=[scalar(E,hidden,(0,1)) for E,m,fac in B];phase=hidden%30
        t=perf_counter();a,M,stats,unresolved=recover(B,targets,phase,mode,881126+i,maxbits,cap)
        wall=perf_counter()-t
        assert T%M==0 and a==hidden%M
        if M==T:
            assert all(scalar(E,a,(0,1))==R for (E,m,fac),R in zip(B,targets))
        emit(event='phase_inverse',p=p,field_bits=bits,trial=i,mode=mode,period=T,period_bits=T.bit_length(),
             hidden_tick=hidden,targets=targets,h30=phase,recovered=a,recovered_modulus=M,recovered_bits=M.bit_length(),
             ambiguity=T//M,ambiguity_bits=(T//M).bit_length(),full=M==T,wall=wall,
             total_steps=sum(r['steps'] for r in stats),max_retained=max((r['retained'] for r in stats),default=0),components=stats,unresolved=unresolved)
if __name__=='__main__':
    bits=int(sys.argv[1]);mode=sys.argv[2];trials=int(sys.argv[3]) if len(sys.argv)>3 else 1
    maxbits=int(sys.argv[4]) if len(sys.argv)>4 else 36
    cap=int(sys.argv[5]) if len(sys.argv)>5 else 5000000
    f='large_prime_field_counts_extended.jsonl' if bits<=72 else 'large_prime_field_counts_80.jsonl'
    experiment(f,bits,trials,mode,maxbits,cap)
