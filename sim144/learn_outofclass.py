#!/usr/bin/env python3
# ============================================================================
# learn_outofclass.py -- THE FIRST TARGET *OUTSIDE* THE MODEL CLASS.
#
# Everything that has passed so far is system identification: the solution sat
# INSIDE the hypothesis class, so the result was "this primitive is exactly
# fittable", not "this thing generalises". This asks the harder question.
#
# TEACHER : depth 2, DIFFERENT weights per layer (W1 != W2).   840 params
# MODEL   : depth 2, SHARED weights (one W applied twice).      420 params
#           <- what the hardware actually does: ITERATE, don't unroll
# Frames match exactly (both land in C^2), so there is no frame error this time.
# No single W generally satisfies W.W = W1.W2 ⇒ THE TARGET IS OUT OF CLASS.
#
# C7 is the control that makes a failure interpretable: a SEPARATE-weight model
# is in the teacher's own class and MUST reach 0. If it does, then the shared
# model missing 0 means out-of-class, not unsolvable and not a bug.
# ============================================================================
import os, sys
import numpy as np
exec(open('learn_sysid.py').read().split('rng = np.random.default_rng')[0])

rng = np.random.default_rng(31337)
N_TR = N_TE = 128

sg1 = rng.choice([-1,1], size=(60,NK)); ex1 = rng.integers(0,EMAX+1,size=(60,NK))
sg2 = rng.choice([-1,1], size=(60,NK)); ex2 = rng.integers(0,EMAX+1,size=(60,NK))
M1 = build_mats(sg1,ex1); M2 = build_mats(sg2,ex2)

def teach(a,b):
    a,b = step(a,b,*M1)
    a,b = step(a,b,*M2)
    return a,b

def mk(n):
    a0 = rng.integers(-8,9,size=(n,120)).astype(float)
    b0 = rng.integers(-8,9,size=(n,120)).astype(float)
    ta,tb = teach(a0.copy(), b0.copy())
    return (a0,b0),(ta,tb)

Xtr,Ytr = mk(N_TR); Xte,Yte = mk(N_TE)
def rmse(pa,pb,ta,tb): return float(np.sqrt(np.mean((pa-ta)**2+(pb-tb)**2)))

def fwd_shared(X,sg,ex):
    Wa,Wb = build_mats(sg,ex)
    a,b = step(X[0].copy(),X[1].copy(),Wa,Wb)
    return step(a,b,Wa,Wb)

def fwd_sep(X,p):
    a,b = step(X[0].copy(),X[1].copy(),*build_mats(p[0],p[1]))
    return step(a,b,*build_mats(p[2],p[3]))

def Lsh(sg,ex,X,Y):
    pa,pb = fwd_shared(X,sg,ex)
    if not np.all(np.isfinite(pb)) or np.max(np.abs(pb))>1e14: return 1e18
    return rmse(pa,pb,Y[0],Y[1])

def Lsep(p,X,Y):
    pa,pb = fwd_sep(X,p)
    if not np.all(np.isfinite(pb)) or np.max(np.abs(pb))>1e14: return 1e18
    return rmse(pa,pb,Y[0],Y[1])

def descend_sh(sg,ex,X,Y,sweeps,tag):
    best=Lsh(sg,ex,X,Y)
    for s in range(sweeps):
        prev=best
        for r in range(60):
            for k in range(NK):
                o=(sg[r,k],ex[r,k]); bs,be,bl=o[0],o[1],best
                for s_ in (-1,0,1):
                    for e_ in range(EMAX+1):
                        sg[r,k],ex[r,k]=s_,e_
                        v=Lsh(sg,ex,X,Y)
                        if v<bl: bl,bs,be=v,s_,e_
                sg[r,k],ex[r,k]=bs,be; best=bl
        print(f"    {tag} sweep {s+1} train {best:.6f}", flush=True)
        if best==prev or best==0.0: break
    return best

def descend_sep(p,X,Y,sweeps,tag):
    best=Lsep(p,X,Y)
    for s in range(sweeps):
        prev=best
        for li in (0,2):
            for r in range(60):
                for k in range(NK):
                    o=(p[li][r,k],p[li+1][r,k]); bs,be,bl=o[0],o[1],best
                    for s_ in (-1,0,1):
                        for e_ in range(EMAX+1):
                            p[li][r,k],p[li+1][r,k]=s_,e_
                            v=Lsep(p,X,Y)
                            if v<bl: bl,bs,be=v,s_,e_
                    p[li][r,k],p[li+1][r,k]=bs,be; best=bl
        print(f"    {tag} sweep {s+1} train {best:.6f}", flush=True)
        if best==prev or best==0.0: break
    return best

print("="*76)
print("OUT-OF-CLASS TARGET: depth-2 teacher with W1 != W2; model SHARES one W")
print(f"  teacher 840 params · shared model 420 params · frames match (both C^2)")

print("\n"+"="*76); print("C1 PERMUTATION CONTROL")
sg0=rng.choice([-1,0,1],size=(60,NK)); ex0=rng.integers(0,EMAX+1,size=(60,NK))
pa,pb=fwd_shared(Xte,sg0,ex0)
Lp=rmse(pa,pb,Yte[0],Yte[1]); sh=rng.permutation(120)
Ls=rmse(pa[:,sh],pb[:,sh],Yte[0],Yte[1])
print(f"  as-is {Lp:.6f} · shuffled {Ls:.6f} · |diff| {abs(Lp-Ls):.10f}")
NA=abs(Lp-Ls)>1e-6; print(f"  ⇒ NODE-AWARE: {NA}")
if not NA: sys.exit(1)

print("\n"+"="*76); print("BASELINES (test RMSE)")
L_un=Lp; print(f"  B1 untrained shared coupling   {L_un:12.4f}")
ca=np.mean(Ytr[0]-Xtr[0],axis=0); cb=np.mean(Ytr[1]-Xtr[1],axis=0)
L_off=rmse(Xte[0]+ca,Xte[1]+cb,Yte[0],Yte[1]); print(f"  B2 per-node offset (120 par)   {L_off:12.4f}")
L_zero=Lsh(np.zeros((60,NK),int),np.zeros((60,NK),int),Xte,Yte)
print(f"  B3 no mixing                   {L_zero:12.4f}")

print("\n"+"="*76); print("C7 POSITIVE CONTROL -- separate weights ARE in the teacher's class")
p=[np.zeros((60,NK),int) for _ in range(4)]
b_sep=descend_sep(p,Xtr,Ytr,8,"sep")
# ⛔ THE CONTROL MUST GET THE SAME OPTIMISER AS THE MODEL. v1 gave the shared arm 25
#   restart hops and the positive control NONE, so a plateau in the control was
#   indistinguishable from an out-of-class failure. Depth-3 taught this exactly once:
#   ANY plateau must be retested with a restart before it is called a limit.
for hop in range(25):
    if b_sep <= 1e-12: break
    p2=[x.copy() for x in p]
    for _ in range(int(rng.integers(3,10))):
        li=int(rng.choice([0,2])); r=int(rng.integers(0,60)); k=int(rng.integers(0,NK))
        p2[li][r,k]=int(rng.choice([-1,0,1])); p2[li+1][r,k]=int(rng.integers(0,EMAX+1))
    v=descend_sep(p2,Xtr,Ytr,8,f"sep-hop{hop+1}")
    if v<b_sep: p,b_sep=p2,v; print(f"    sep hop {hop+1} IMPROVED -> {b_sep:.6f}",flush=True)
te_sep=Lsep(p,Xte,Yte)
m1=int(np.sum((p[0]==sg1)&(p[1]==ex1))); m2=int(np.sum((p[2]==sg2)&(p[3]==ex2)))
print(f"  separate-weight  train {b_sep:.6f} · test {te_sep:.6f} · L1 slots {m1}/420 · L2 slots {m2}/420")
REACHABLE = b_sep < 1e-9
print(f"  ⇒ TASK IS SOLVABLE IN PRINCIPLE: {REACHABLE}")

print("\n"+"="*76); print("THE SHARED-WEIGHT MODEL (the hardware's actual form)")
sgA,exA=np.zeros((60,NK),int),np.zeros((60,NK),int)
b_sh=descend_sh(sgA,exA,Xtr,Ytr,8,"shared")
for hop in range(25):
    if b_sh==0.0: break
    s2,e2=sgA.copy(),exA.copy()
    for _ in range(int(rng.integers(3,10))):
        r=int(rng.integers(0,60)); k=int(rng.integers(0,NK))
        s2[r,k]=int(rng.choice([-1,0,1])); e2[r,k]=int(rng.integers(0,EMAX+1))
    v=descend_sh(s2,e2,Xtr,Ytr,8,f"hop{hop+1}")
    if v<b_sh: sgA,exA,b_sh=s2,e2,v
te_sh=Lsh(sgA,exA,Xte,Yte)
print(f"  shared-weight    train {b_sh:.6f} · test {te_sh:.6f}")

print("\n"+"="*76); print("C4 SHUFFLED-TARGET CONTROL")
q=rng.permutation(N_TR); Ysh=(Ytr[0][q],Ytr[1][q])
s3,e3=np.zeros((60,NK),int),np.zeros((60,NK),int)
b_q=descend_sh(s3,e3,Xtr,Ysh,8,"shuf")
te_q=Lsh(s3,e3,Xte,Yte)
print(f"  shuffled  train(shuffled) {b_q:.4f} · test(TRUE) {te_q:.4f}")

print("\n"+"="*76); print("SCOREBOARD -- test RMSE, lower better")
for nm,v in sorted([("B1 untrained shared",L_un),("B2 per-node offset",L_off),
                    ("B3 no mixing",L_zero),("SHARED-weight trained",te_sh),
                    ("C7 separate-weight (in class)",te_sep),
                    ("C4 shuffled-target",te_q)], key=lambda r:r[1]):
    print(f"  {v:14.6f}   {nm}")
print("\nVERDICT")
print(f"  C1 node-aware                      : {NA}")
print(f"  C7 task solvable in principle      : {REACHABLE}  (separate weights reached {b_sep:.6f})")
print(f"  shared model is OUT of class       : {b_sh > 1e-9}  (could not reach 0: {b_sh:.6f})")
print(f"  shared beats UNTRAINED             : {te_sh < L_un}")
print(f"  shared beats per-node offset       : {te_sh < L_off}")
print(f"  shared beats no-mixing             : {te_sh < L_zero}")
print(f"  C4 shuffled did NOT fit            : {te_q > te_sh}")
