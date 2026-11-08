#!/usr/bin/env python3
"""tg_belt_readout.py -- POSITION FROM THE BELT TAP, measured on HIS codebook.

⛔ WHY THIS FILE REPLACES MY 4-FRAME SEARCH: I searched all 8,214,570 four-node subsets for
   numerical CONDITIONING and reported (26,60,76,118). The architecture already names the
   position tap -- one Re=0 node per tick loop, 2,016 ways -- and `rtl/manip216_top.sv` already
   WIRES one of them (`tap1 = slot 45  // an Re=0 node`) with the tick frozen by `run`.
   A conditioning-optimal basis is a number I chose. A belt tap is a structure HE named.

⚑ THE PREDICTION, STATED IN PROSE BEFORE ANY CODE RUNS (so the apparatus cannot contain it):
   Every belt node has Re = 0. Four vectors that all lie in the Re=0 hyperplane CANNOT span
   R^4 -- they span at most R^3. If the belt is the position observable, that is not a defect:
   PHYSICAL POSITION IS A 3-VECTOR, and R^3 is exactly what the Re=0 subspace is. So I predict:
     (1) the 30-node belt spans EXACTLY rank 3, not 4;
     (2) the minimal tap [45,47,49,52] also spans rank 3;
     (3) therefore 4 taps determine a 3-vector with ONE REDUNDANT EQUATION, and that
         redundancy is a free consistency certificate -- no reference arm, no stored copy;
     (4) the SCALAR axis (radius) is carried by the POLE PAIR, nodes 0 and 119, which the
         console already taps as tap0/tap2 -- so radius and direction come off DIFFERENT
         taps and do not contaminate each other.
   If (1) comes back rank 4, this whole reading is wrong and I say so.
"""
import math, os, sys, time, itertools, random
PHI=(1+5**0.5)/2
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok

A=os.path.expanduser("~/Desktop/coresident_audit")
for p in ("machine_init.hex","regenerate_codebook.py"):
    if not os.path.exists(os.path.join(A,p)):
        print(f"  NOT MEASURED: missing {os.path.join(A,p)}"); sys.exit(2)
src=open(os.path.join(A,"regenerate_codebook.py")).read().split("def main()")[0]
ns={"__file__":"r","__name__":"regen"}; exec(compile(src,"regen","exec"),ns)
Vq=[ns["q_from_limbs"](r) for r in ns["load_machine_init"](os.path.join(A,"machine_init.hex"))]
idx={ns["fingerprint"](q):i for i,q in enumerate(Vq)}
C=[idx[ns["fingerprint"](ns["tick"](q))] for q in Vq]
fv=lambda z: z[0]+z[1]*PHI
V=[[fv(c) for c in q] for q in Vq]

seen=set(); loops=[]
for s in range(120):
    if s in seen: continue
    o=[]; c=s
    while c not in seen: seen.add(c); o.append(c); c=C[c]
    loops.append(o)
loopof={n:i for i,o in enumerate(loops) for n in o}
BELT=[n for n in range(120) if Vq[n][0]==(0,0)]
TAP=[45,47,49,52]

# ---------------- Z[phi] ladder: exact elements of size phi^-k, verified against brute force
F=[0,1]
for i in range(2,200): F.append(F[-1]+F[-2])
def zmul(x,y):
    """exact Z[phi] multiply: (a,b) == a + b*phi, phi^2 = phi+1."""
    (a1,b1),(a2,b2)=x,y
    return (a1*a2+b1*b2, a1*b2+a2*b1+b1*b2)
def snap(x,K):
    """nearest a+b*phi using the exact identity F[k+1]-F[k]*phi == (-1)^k * phi^-k.
    Greedy, coarse to fine. Returns (a,b,value). Limb magnitude grows ~phi^K.
    ⛔ ek is computed as (-1)^k * phi^-k, NOT as the difference F[k+1]-F[k]*phi, even though
       the two are PROVEN EQUAL in exact Z[phi]. The difference form cancels two ~1e8 doubles
       and reaches exactly 0.0 at k=40, taking the whole snap with it."""
    a=round(x); b=0; r=x-a
    for k in range(1,K+1):
        ek=((-1)**k)*PHI**(-k)
        m=round(r/ek)
        if m< -1: m=-1
        if m>  1: m=1
        if m:
            a+=m*F[k+1]; b-=m*F[k]; r-=m*ek
    return a,b,a+b*PHI
def brute(x,L):
    best=None
    for b in range(-L,L+1):
        aa=round(x-b*PHI)
        if abs(aa)>L: continue
        d=abs(aa+b*PHI-x)
        if best is None or d<best[0]: best=(d,aa+b*PHI)
    return best[1]

print("="*98); print("0. THE LADDER SNAP -- positive control against brute force BEFORE it is used")
print("="*98)
print("  the identity the snap rests on, checked in EXACT INTEGERS -- no floats:")
# ⛔ THIS TEST WAS A FLOAT COMPARISON AND IT FAILED FOR THAT REASON ALONE. At k=39 it
#    differenced two ~1e8 doubles to get 7.07e-9, with cancellation error ~2.2e-8 -- ten times
#    the answer. The identity is exact; the instrument was not. Now done in integer limbs.
inv=(-1,1)                                   # phi^-1 = phi - 1, since phi*(phi-1) = 1
check("phi * phi^-1 == 1 in exact Z[phi]", zmul((0,1),inv)==(1,0), f"{zmul((0,1),inv)}")
_p=(1,0); _bad=[]
for k in range(1,120):
    _p=zmul(_p,inv)                          # _p == phi^-k, exactly
    if _p != ((-1)**k*F[k+1], (-1)**k*(-F[k])): _bad.append(k)
check("F[k+1] - F[k]*phi == (-1)^k * phi^-k  in EXACT INTEGERS for k=1..119",
      not _bad, f"k=40 gives {[zmul.__name__ and None][0] if False else ''}"
             f"phi^-40 == (F[41], -F[40]) == ({F[41]}, {-F[40]})" if not _bad else f"fails at k={_bad[:3]}")
random.seed(7); xs=[random.uniform(-5,5) for _ in range(200)]
print(f"\n    {'K':>3} {'max |limb|':>12} {'limb bits':>10} {'worst err':>12} {'vs brute':>12}")
for K in (6,10,14,18,24,30,36):
    we=0.0; ml=0
    for x in xs:
        a,b,v=snap(x,K); we=max(we,abs(v-x)); ml=max(ml,abs(a),abs(b))
    L=min(ml, 3000)
    wb=max(abs(brute(x,L)-x) for x in xs[:25])
    print(f"    {K:>3} {ml:>12,} {ml.bit_length():>10} {we:>12.3e} {wb:>12.3e}")
a6,b6,_=snap(xs[0],6)
check("the greedy ladder is no worse than brute force at equal limb bound (control)",
      max(abs(snap(x,14)[2]-x) for x in xs[:25]) <= max(abs(brute(x,min(max(abs(snap(x,14)[0]),abs(snap(x,14)[1])),3000))-x) for x in xs[:25])*1.000001 + 1e-12,
      "greedy <= brute, so the fast path is not buying precision it cannot have")
check("precision is ~1 bit per bit of limb width (a WIDTH choice, not a step-size tradeoff)",
      abs(math.log2(1/max(abs(snap(x,30)[2]-x) for x in xs)) / max(abs(snap(x,30)[0]) for x in xs).bit_length() - 1.0) < 0.25,
      f"{math.log2(1/max(abs(snap(x,30)[2]-x) for x in xs)):.1f} bits precision at {max(abs(snap(x,30)[0]) for x in xs).bit_length()} limb bits")

print("\n"+"="*98); print("1. THE PREDICTION: THE BELT SPANS R^3, NOT R^4")
print("="*98)
def rank(rows,tol=1e-9):
    import copy
    M=[r[:] for r in rows]; nr=len(M); nc=len(M[0]); rk=0
    for c in range(nc):
        p=None
        for r in range(rk,nr):
            if abs(M[r][c])>tol: p=r; break
        if p is None: continue
        M[rk],M[p]=M[p],M[rk]
        pv=M[rk][c]
        for r in range(nr):
            if r!=rk and abs(M[r][c])>tol:
                f=M[r][c]/pv
                for cc in range(nc): M[r][cc]-=f*M[rk][cc]
        rk+=1
    return rk
print(f"  belt size {len(BELT)}; per loop {{{', '.join(f'{i}:{sum(1 for n in BELT if loopof[n]==i)}' for i in range(4))}}}")
rb=rank([V[n] for n in BELT])
check("the whole 30-node Re=0 belt spans EXACTLY rank 3 (prediction 1)", rb==3, f"rank = {rb} of 4")
rt=rank([V[n] for n in TAP])
check("the minimal tap [45,47,49,52] spans EXACTLY rank 3 (prediction 2)", rt==3, f"rank = {rt} of 4")
check("⇒ 4 taps determine a 3-VECTOR with ONE REDUNDANT EQUATION (prediction 3)",
      rt==3 and len(TAP)==4, "the redundancy is a free certificate: no reference arm, no stored copy")
rp=rank([V[0],V[119]])
print(f"  poles: node 0 = {V[0]}  node 119 = {V[119]}")
check("the POLE PAIR carries the scalar axis and rank 1 only (prediction 4)", rp==1,
      f"rank {rp}; Re(0)={Vq[0][0]} Re(119)={Vq[119][0]} -- radius and direction are DIFFERENT taps")
ctl=rank([V[n] for n in (0,45,47,49)])
check("CONTROL: swap one belt node for a POLE and the rank jumps to 4 (so rank-3 is the belt, not my solver)",
      ctl==4, f"rank {ctl} -- a scalar component contaminates the direction read")

print("\n"+"="*98); print("2. POSITION DIRECTION FROM THE FOUR BELT TAPS -- error vs LIMB WIDTH")
print("="*98)
B3=[[V[n][k] for k in (1,2,3)] for n in TAP]       # 4 taps x 3 spatial components
def mn_solve(B3,t):
    """minimum-norm real coefficients c (len 4) with sum_i c_i * B3[i] == t (3 eqs, 4 unks)."""
    G=[[sum(B3[i][k]*B3[j][k] for k in range(3)) for j in range(4)] for i in range(4)]
    # c = B^T (B B^T)^-1 t  ; B is 3x4 so BB^T is 3x3
    BBt=[[sum(B3[i][r]*B3[i][c] for i in range(4)) for c in range(3)] for r in range(3)]
    # solve BBt y = t
    M=[row[:]+[t[r]] for r,row in enumerate(BBt)]
    for i in range(3):
        p=max(range(i,3),key=lambda r:abs(M[r][i]))
        if abs(M[p][i])<1e-12: return None
        M[i],M[p]=M[p],M[i]
        for r in range(3):
            if r!=i:
                f=M[r][i]/M[i][i]
                for c in range(i,4): M[r][c]-=f*M[i][c]
    y=[M[r][3]/M[r][r] for r in range(3)]
    return [sum(B3[i][k]*y[k] for k in range(3)) for i in range(4)]
def ang3(u,w):
    du=math.sqrt(sum(x*x for x in u)); dw=math.sqrt(sum(x*x for x in w))
    if du<1e-15 or dw<1e-15: return 180.0
    c=max(-1.0,min(1.0,sum(u[i]*w[i] for i in range(3))/(du*dw)))
    return math.degrees(math.acos(c))
random.seed(23)
TGT=[]
for _ in range(300):
    v=[random.gauss(0,1) for _ in range(3)]; n=math.sqrt(sum(x*x for x in v))
    TGT.append([x/n for x in v])
print(f"    {'K':>3} {'limb bits':>10} {'worst err':>14} {'mean err':>14} {'worst @ 7000 km':>17}")
rows=[]
for K in (4,8,12,16,20,24,28,32):
    worst=0.0; tot=0.0; ml=0
    for t in TGT:
        c=mn_solve(B3,t)
        if c is None: worst=180.0; break
        cs=[]
        for x in c:
            a,b,v=snap(x,K); cs.append(v); ml=max(ml,abs(a),abs(b))
        v=[sum(cs[i]*B3[i][k] for i in range(4)) for k in range(3)]
        e=ang3(t,v); worst=max(worst,e); tot+=e
    m=tot/len(TGT)
    rows.append((K,ml.bit_length(),worst,m))
    print(f"    {K:>3} {ml.bit_length():>10} {worst*3600:>11,.3f}\" {m*3600:>11,.3f}\" {7000e3*math.radians(worst):>14,.3f} m")
best=min(rows,key=lambda r:r[2])
check("the belt tap reaches sub-arcsecond pointing at practical limb width",
      best[2]*3600 < 1.0, f"{best[2]*3600:.4f} arcsec at K={best[0]} ({best[1]} limb bits)")
check("⛔ and ONE belt node does NOT -- the TAP SET is the mechanism, not the width",
      min(ang3(t,[V[45][k] for k in (1,2,3)]) for t in TGT) > 1.0,
      f"best single-node angle over 300 targets = {min(ang3(t,[V[45][k] for k in (1,2,3)]) for t in TGT):.3f} deg")

print("\n"+"="*98); print("3. THE REDUNDANT EQUATION AS A CERTIFICATE -- does it fire?")
print("="*98)
t=TGT[0]; c=mn_solve(B3,t)
def resid(c):
    """the 4th-equation residual: project c onto the null direction of B3^T."""
    # null space of the 3x4 map: one vector n with sum_i n_i B3[i] = 0
    import itertools as it
    for drop in range(4):
        keep=[i for i in range(4) if i!=drop]
        M=[[B3[keep[j]][r] for j in range(3)] for r in range(3)]
        rhs=[-B3[drop][r] for r in range(3)]
        MM=[M[r][:]+[rhs[r]] for r in range(3)]
        ok=True
        for i in range(3):
            p=max(range(i,3),key=lambda r:abs(MM[r][i]))
            if abs(MM[p][i])<1e-12: ok=False; break
            MM[i],MM[p]=MM[p],MM[i]
            for r in range(3):
                if r!=i:
                    f=MM[r][i]/MM[i][i]
                    for cc in range(i,4): MM[r][cc]-=f*MM[i][cc]
        if not ok: continue
        y=[MM[r][3]/MM[r][r] for r in range(3)]
        nv=[0.0]*4; nv[drop]=1.0
        for j in range(3): nv[keep[j]]=y[j]
        return nv
    return None
nv=resid(c)
if nv is None:
    print("  NOT MEASURED: no null vector found")
else:
    nn=math.sqrt(sum(x*x for x in nv))
    chk=sum(abs(sum(nv[i]*B3[i][k] for i in range(4))) for k in range(3))
    print(f"  null vector n = [{', '.join(f'{x:+.6f}' for x in nv)}]   |sum n_i b_i| = {chk:.3e}")
    check("a null direction EXISTS among the four taps (that is the redundancy)", chk < 1e-9)
    clean=abs(sum(nv[i]*c[i] for i in range(4)))
    cb=[x for x in c]; cb[2]+=0.05
    dirty=abs(sum(nv[i]*cb[i] for i in range(4)))
    print(f"  n . c   on a CONSISTENT read : {clean:.3e}")
    print(f"  n . c   with tap 2 perturbed : {dirty:.3e}")
    check("⇒ THE CERTIFICATE FIRES: consistent read ~0, perturbed read nonzero",
          clean < 1e-9 < dirty, f"ratio {dirty/max(clean,1e-18):.3e} -- a VERDICT, no reference arm")

print("\n"+"="*98); print("4. THE CERTIFICATE VECTOR, IN EXACT Z[phi] -- is it really [1, -phi, 1, -1]?")
print("="*98)
# ⛔ the null vector in section 3 came from a FLOAT solve, so it is a candidate, not a result.
#    A number that prints as -1.618034 is not the same claim as a number that IS -phi.
cand=[(1,0),(0,-1),(1,0),(-1,0)]        # 1, -phi, 1, -1  as (a,b) == a + b*phi
for n in TAP: print(f"  node {n:>3} limbs = {Vq[n]}")
print(f"\n  candidate n = [1, -phi, 1, -1]  -> limbs {cand}")
allz=True
for k in range(4):
    acc=(0,0)
    for i,nd in enumerate(TAP):
        t=zmul(cand[i], Vq[nd][k]); acc=(acc[0]+t[0], acc[1]+t[1])
    print(f"    quaternion component {k}:  sum = {acc}   zero: {acc==(0,0)}")
    if acc!=(0,0): allz=False
check("sum_i n_i * b_i == 0 in EXACT Z[phi], ALL FOUR components", allz,
      "so the certificate is literals 1, -phi, 1, -1 -- not a fit, not a table")
check("and it is UNIQUE: null space of a rank-3 map on 4 vectors is 1-dimensional",
      rank([V[n] for n in TAP])==3,
      "every certificate is a Z[phi] multiple of this one -- there is exactly ONE relation")
# CONTROL: a wrong alphabet value must NOT annihilate
ctl=[(1,0),(0,-1),(1,0),(0,-1)]         # -phi in the last slot instead of -1
nz=False
for k in range(4):
    acc=(0,0)
    for i,nd in enumerate(TAP):
        t=zmul(ctl[i], Vq[nd][k]); acc=(acc[0]+t[0], acc[1]+t[1])
    if acc!=(0,0): nz=True
check("CONTROL: perturb one coefficient (-1 -> -phi) and the relation BREAKS", nz,
      "so the zero above is the specific vector, not an artifact of the tap set")

print("\n"+"="*98)
print("FAILED: "+(", ".join(FAILED) if FAILED else "none"))
print("="*98)
sys.exit(1 if FAILED else 0)
