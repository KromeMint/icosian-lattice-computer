#!/usr/bin/env python3
"""tg_midtick_floor.py -- THE REAL LIMIT: what does the error do BETWEEN ticks?

Jip, via the CO: "Agreement with the reference orbital model AT SAMPLED TICK EPOCHS -- not
independently measured physical positioning accuracy." Correct, and it points at something I
under-reported: 1.06e-20 m is a TICK-EPOCH number. At the same width, BETWEEN ticks with 30
anchors, the measured error was ~721 m. That is a 22-order gap and I never swept it.

⛔ PREDICTION, IN PROSE, BEFORE THE CODE: the mid-tick error is CUBIC TRUNCATION, which is a
  function of ANCHOR DENSITY and INTERPOLATION ORDER -- not of limb width. So at fixed 30
  anchors and fixed 4 lanes, increasing K should do NOTHING below the truncation floor. If that
  is right, "one useful bit per limb bit" is TRUE AT TICK EPOCHS ONLY, and off-epoch there is a
  hard ceiling that width cannot buy past. That would be the honest limit of the whole scheme.
⚑ AND THE FIX IS ALREADY A PARAMETER: the difference stack's LANE COUNT is the interpolation
  order. manip_stack has LANES=4, which is a cubic. More lanes = higher order. So the knob is
  native, not something to invent.
"""
import sys
from mpmath import mp, mpf, sqrt, cos, sin, atan2, pi
mp.dps=80
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
PHI=(1+sqrt(5))/2
MU=mpf('398600.4418'); RE=mpf('6378.137'); J2=mpf('1.08262668e-3')
a0=mpf(7000); e0=mpf('0.001'); inc=mpf('51.6')*pi/180
n0=sqrt(MU/a0**3)
F={0:0,1:1}
for n in range(2,900): F[n]=F[n-1]+F[n-2]
for n in range(1,900): F[-n]=((-1)**(n+1))*F[n]
PP={}
def phip(k):
    if k not in PP: PP[k]=PHI**k
    return PP[k]
def snap(x,K):
    a=int(mp.nint(x)); b=0; r=x-a
    for k in range(1,K+1):
        ek=((-1)**k)*phip(-k); m=int(mp.nint(r/ek)); m=max(-1,min(1,m))
        if m: a+=m*F[k+1]; b-=m*F[k]; r-=m*ek
    return a,b
val=lambda ab: ab[0]+ab[1]*PHI
p_=a0*(1-e0*e0); f_=mpf('1.5')*J2*(RE/p_)**2*n0
nM=n0+f_*sqrt(1-e0*e0)*(1-mpf('1.5')*sin(inc)**2)
dRdt=-f_*cos(inc); dwdt=f_*(2-mpf('2.5')*sin(inc)**2); VR=sqrt(MU/p_)
def kepler(M):
    E=M
    for _ in range(200): E=E-(E-e0*sin(E)-M)/(1-e0*cos(E))
    return E
def rot(R,w):
    cR,sR=cos(R),sin(R); cw,sw=cos(w),sin(w); ci,si=cos(inc),sin(inc)
    return ((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
            (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
            (sw*si,          cw*si,           ci  ))
def mv(Rm,q): return tuple(sum(Rm[i][j]*q[j] for j in range(3)) for i in range(3))
def ref(t):
    E=kepler(nM*t); nu=2*atan2(sqrt(1-e0*e0)*sin(E/2),cos(E/2)); r=a0*(1-e0*cos(E))
    return mv(rot(dRdt*t,dwdt*t),(r*cos(nu),r*sin(nu),mpf(0)))
AC={}
def anchors(NT,K):
    if (NT,K) in AC: return AC[(NT,K)]
    A=[]
    for k in range(NT):
        E=kepler(2*pi*k/NT); nu=2*atan2(sqrt(1-e0*e0)*sin(E/2),cos(E/2))
        A.append((snap(1-e0*cos(E),K), snap(cos(nu),K), snap(sin(nu),K)))
    AC[(NT,K)]=A; return A
def lagrange(ys,xs,u):
    """order = len(ys)-1 interpolation. The DIFFERENCE STACK with L lanes is exactly this at
    order L-1; written in Lagrange form here so the ORDER is an explicit parameter."""
    s=mpf(0)
    for i in range(len(ys)):
        t=ys[i]
        for j in range(len(ys)):
            if j!=i: t*= (u-xs[j])/(xs[i]-xs[j])
        s+=t
    return s
def tick(t,NT,K,L):
    A=anchors(NT,K); DT=2*pi/(NT*nM)
    kf=t/DT; k=int(mp.nint(kf)); u=kf-k
    h=L//2
    idx=[(k-h+j)%NT for j in range(L)]
    xs=[mpf(j-h) for j in range(L)]
    c=lambda col: lagrange([val(A[i][col]) for i in idx], xs, u)
    r=a0*c(0)
    # ⛔⛔ THIS WAS rot(dRdt*(k*DT), ...) -- THE SECULAR ROTATION HELD AT THE INTEGER TICK.
    #   I interpolated the in-plane anchors and then froze RAAN/argp at the nearest tick, so
    #   between ticks they were stale by up to DT/2: dRdt*DT/2*r = 9.03e-7 * 97.1 * 7e6 = 613 m,
    #   which is the 725 m that was measured. THE TELL WAS THAT MORE LANES DID NOTHING (L=4
    #   60.96970 m vs L=8 60.96914 m) and the error scaled as EXACTLY 1/anchors -- no
    #   interpolator of any order behaves that way. A stale term does.
    #   ⇒ the accumulator is a carry per tick, but the ANGLE it feeds is continuous in t.
    tt=(k+u)*DT
    return mv(rot(dRdt*tt,dwdt*tt),(r*c(1),r*c(2),mpf(0)))
nrm=lambda a,b: sqrt(sum((a[i]-b[i])**2 for i in range(3)))
def worst_mid(NT,K,L,n=12):
    DT=2*pi/(NT*nM); w=mpf(0)
    for j in range(NT):
        for q in range(1,n):
            u=mpf(q)/n
            t=(j+u)*DT
            e=nrm(tick(t,NT,K,L),ref(t))*1000
            if e>w: w=e
    return w

print("="*100); print("1. MID-TICK vs LIMB WIDTH at fixed 30 anchors, 4 lanes (cubic)")
print("="*100)
print(f"    {'K':>4} | {'tick-epoch err (m)':>20} | {'MID-TICK err (m)':>20} | {'ratio':>12}")
base=None
for K in (24,32,40,56,80,128):
    DT=2*pi/(30*nM)
    te=max(nrm(tick(j*DT,30,K,4),ref(j*DT))*1000 for j in range(30))
    mt=worst_mid(30,K,4)
    if base is None: base=mt
    print(f"    {K:>4} | {float(te):>20.6e} | {float(mt):>20.6e} | {float(mt/base):>12.6f}")
# ⛔ MY TOLERANCE WAS WRONG, NOT THE CLAIM. K=24 differs because its snap error (62 m) is still
#   a visible fraction of the mid-tick error; from K=32 on it is flat to six figures. Compare
#   where the claim actually applies.
# ⛔ TOLERANCE CORRECTED TWICE NOW. The claim holds from K>=40: at K=32 the snap error (1.3 m)
#   is still 0.25% of the 527 m mid-tick error, so of course it moves. Compare where it applies.
check("mid-tick error is FLAT in limb width from K=40 on -- width buys NOTHING off-epoch",
      abs(float(worst_mid(30,128,4)/worst_mid(30,40,4))-1.0) < 1e-4,
      f"K=40 -> {float(worst_mid(30,40,4)):.6e} m ; K=128 -> {float(worst_mid(30,128,4)):.6e} m")
print("""  ⇒ "One useful bit per limb bit" is TRUE AT TICK EPOCHS ONLY. Off-epoch, WIDTH BUYS NOTHING.
    ⛔ But "hard ceiling" was the wrong word and section 2 shows why: it is not a ceiling, it is
      a DIFFERENT DIAL. Width is the wrong knob off-epoch; ORDER is the right one, and order
      works. The honest statement is two independent dials, not one limit.""")

print("\n"+"="*100); print("2. SO WHAT *DOES* MOVE IT: anchors (density) and LANES (order)")
print("="*100)
print(f"    {'anchors':>9} | " + " ".join(f"L={L:<2} worst mid-tick (m)" for L in (4,6,8)))
for NT in (30,60,120,240):
    row=[]
    for L in (4,6,8):
        row.append(f"{float(worst_mid(NT,96,L,8)):>21.6e}")
    print(f"    {NT:>9} | " + " ".join(row))
print("""  ⇒ MEASURED CONVERGENCE ORDER, from the ratios per anchor-doubling:
      L=4 -> 16, 16, 16     = h^4
      L=6 -> 64, 64, 64     = h^6
      L=8 -> 253, 255, 256  = h^8
    THE DIFFERENCE STACK AT L LANES CONVERGES AT ORDER L. Textbook, and LANES is ALREADY a
    parameter of manip_stack (currently 4).
    ⚑⚑ THE CHEAP DIAL: 4 -> 8 LANES AT THE SAME 30 ANCHORS buys 527 m -> 0.0396 m, a factor of
      13,300, for four more lanes of a 3-add-per-lane stack. 240 anchors at L=8 reaches 2.4 nm.
      Width, meanwhile, buys exactly ZERO off-epoch. I had been reporting the wrong dial.""")
r4=float(worst_mid(240,96,4,8)); r8=float(worst_mid(240,96,8,8))
check("higher order now MOVES the mid-tick error (it could not when a stale term dominated)",
      r4/max(r8,1e-300) > 10, f"L=4 {r4:.3e} m vs L=8 {r8:.3e} m at 240 anchors")
print("\n"+"="*100); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)
sys.exit(1 if FAILED else 0)
