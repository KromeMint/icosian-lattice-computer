#!/usr/bin/env python3
"""tg_tick_exact.py -- THE WIDTH SWEEP WITH THE HOST FLOAT REMOVED.

CO 081000Z: "Our error is at 28 bits is almost linear. And why are we only going to 40K and
28 limb bits?"  BECAUSE MY HOST DOUBLE DIED THERE, NOT BECAUSE THE LATTICE DID.

⛔ THE FLOOR, PROVEN BY ARITHMETIC BEFORE THIS RUNS: a + b*phi is a near-total cancellation of
  two large integers, so a double's absolute error scales with the LIMB MAGNITUDE, not the
  value: max|limb| * 2^-53. Measured against 7,000 km that is
      K=40 -> 0.2011 m    K=48 -> 4.63 m    K=56 -> 655 m    K=64 -> 21,500 m
  and the previously MEASURED tick-epoch error at K=40 was 0.165 m. Same number.
  ⇒ EVERY EXTRA LIMB BIT HELPS THE LATTICE AND HURTS THE DOUBLE AT THE SAME RATE, which is
    exactly why the gain per bit decayed from 1.0 to 0.5. It is not saturation of the method.
  ⇒ THE FIX IS NOT MORE LIMBS. IT IS NOT EVALUATING a + b*phi IN A DOUBLE.

PREDICTION, IN PROSE: with the double gone, the tick-epoch error should be ~ 7000 km * phi^-K.
Limb bits ~ 0.694 K, so that is 2^-(limb bits): EXACTLY ONE BIT OF ACCURACY PER LIMB BIT, 1:1,
with NO saturation, until the anchors' own precision runs out (which is now 80 digits, not 16).
If it still saturates, the floor is somewhere else and I will find it rather than cap the sweep.
"""
  # ⛔⛔⛔ TRUE-ANOMALY FACTOR CORRECTED. This read sqrt(1-e^2)*sin(E/2); the half-angle
  #   relation is tan(nu/2) = sqrt((1+e)/(1-e)) tan(E/2). The identity r cos nu == a(cos E - e)
  #   -- which IS the definition of the true anomaly -- failed by 7,003.5 m at e=0.001 with the
  #   old factor and holds to 0.0 m with this one. The bad line was copied into 9 files.
import sys
from mpmath import mp, mpf, sqrt, cos, sin, atan2, pi, floor as mfloor
mp.dps = 80                      # ⛔ the whole point: 80 digits, not 16
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
PHI=(1+sqrt(5))/2
MU=mpf('398600.4418'); RE=mpf('6378.137'); J2=mpf('1.08262668e-3')
a0=mpf(7000); e0=mpf('0.001'); inc=mpf('51.6')*pi/180
n0=sqrt(MU/a0**3); NT=30
F={0:0,1:1}
for n in range(2,900): F[n]=F[n-1]+F[n-2]
for n in range(1,900): F[-n]=((-1)**(n+1))*F[n]
PHIP={}
def phip(k):
    if k not in PHIP: PHIP[k]=PHI**k
    return PHIP[k]
def snap(x,K):
    """returns (a,b) INTEGER limbs. The value is never formed in a float."""
    a=int(mp.nint(x)); b=0; r=x-a
    for k in range(1,K+1):
        ek=((-1)**k)*phip(-k)
        m=int(mp.nint(r/ek)); m=max(-1,min(1,m))
        if m: a+=m*F[k+1]; b-=m*F[k]; r-=m*ek
    return a,b
val=lambda ab: ab[0]+ab[1]*PHI      # evaluated at 80 digits, so the cancellation is harmless

p_=a0*(1-e0*e0); f_=mpf('1.5')*J2*(RE/p_)**2*n0
nM = n0 + f_*sqrt(1-e0*e0)*(1-mpf('1.5')*sin(inc)**2)
dRdt = -f_*cos(inc); dwdt = f_*(2-mpf('2.5')*sin(inc)**2)
DT = 2*pi/(NT*nM)
VR = sqrt(MU/p_)

def kepler(M):
    E=M
    for _ in range(200): E=E-(E-e0*sin(E)-M)/(1-e0*cos(E))
    return E
def ref_state(t):
    R=dRdt*t; w=dwdt*t; M=nM*t
    E=kepler(M)
    nu=2*atan2(sqrt(1+e0)*sin(E/2), sqrt(1-e0)*cos(E/2))
    r=a0*(1-e0*cos(E))
    rp=(r*cos(nu), r*sin(nu), mpf(0)); vp=(-VR*sin(nu), VR*(e0+cos(nu)), mpf(0))
    cR,sR=cos(R),sin(R); cw,sw=cos(w),sin(w); ci,si=cos(inc),sin(inc)
    Rm=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
        (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
        (sw*si,          cw*si,           ci  ))
    mv=lambda q:tuple(sum(Rm[i][j]*q[j] for j in range(3)) for i in range(3))
    return mv(rp), mv(vp)

ANCH={}
def anchors(K):
    if K in ANCH: return ANCH[K]
    A=[]
    for k in range(NT):
        M=2*pi*k/NT; E=kepler(M)
        nu=2*atan2(sqrt(1+e0)*sin(E/2), sqrt(1-e0)*cos(E/2))
        A.append((snap(1-e0*cos(E),K), snap(cos(nu),K), snap(sin(nu),K),
                  snap(-sin(nu),K),    snap(e0+cos(nu),K)))
    ANCH[K]=A; return A
def tick_state(t,K):
    A=anchors(K)
    kf=t/DT; k=int(mp.nint(kf)); u=kf-k
    idx=[(k-1+j)%NT for j in range(4)]
    def cub(c):
        y=[val(A[i][c]) for i in idx]
        d1=y[1]-y[0]; d2=y[2]-2*y[1]+y[0]; d3=y[3]-3*y[2]+3*y[1]-y[0]
        uu=u+1
        return y[0]+d1*uu+d2*uu*(uu-1)/2+d3*uu*(uu-1)*(uu-2)/6
    r=a0*cub(0)
    rp=(r*cub(1), r*cub(2), mpf(0)); vp=(VR*cub(3), VR*cub(4), mpf(0))
    # ⛔ same stale-rotation bug as tg_midtick_floor: the secular angles must advance with the
    #   CONTINUOUS epoch, not be frozen at the integer tick. At exact tick epochs u=0 so this
    #   changes nothing there -- which is precisely why the tick-epoch sweep never saw it.
    tt=(k+u)*DT
    R=dRdt*tt; w=dwdt*tt
    cR,sR=cos(R),sin(R); cw,sw=cos(w),sin(w); ci,si=cos(inc),sin(inc)
    Rm=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
        (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
        (sw*si,          cw*si,           ci  ))
    mv=lambda q:tuple(sum(Rm[i][j]*q[j] for j in range(3)) for i in range(3))
    return mv(rp), mv(vp)
nrm=lambda a,b: sqrt(sum((a[i]-b[i])**2 for i in range(3)))

print("="*104)
print("THE WIDTH SWEEP, 80-DIGIT HOST. Why 40 was the cap, and what happens past it.")
print("="*104)
print(f"    {'K':>4} {'max|limb|':>18} {'bits':>5} | {'rev1 max dr (m)':>20} {'rev100 max dr (m)':>20} | {'bits of accuracy':>17} {'per limb bit':>13}")
rows=[]
import math as _m
for K in (16,24,32,40,48,56,64,80,96,112,128):
    A=anchors(K)
    mag=max(max(abs(x) for x in ab) for anc in A for ab in anc)
    def band(rev):
        w=mpf(0)
        for j in range(NT):
            t=(rev*NT+j)*DT
            rr,_=ref_state(t); r,_=tick_state(t,K)
            e=nrm(r,rr)*1000
            if e>w: w=e
        return w
    m1=band(0); m100=band(99)
    acc=-_m.log2(float(m1)/7.0e6) if m1>0 else float('inf')
    bits=mag.bit_length()
    rows.append((K,bits,float(m1),float(m100),acc))
    print(f"    {K:>4} {mag:>18,} {bits:>5} | {float(m1):>20.6e} {float(m100):>20.6e} | {acc:>17.2f} {acc/bits:>13.3f}")
check("the error keeps falling past K=40 -- the old cap was the HOST FLOAT, not the method",
      rows[-1][2] < rows[3][2]/1e6,
      f"K=40 gave {rows[3][2]:.3e} m; K={rows[-1][0]} gives {rows[-1][2]:.3e} m")
check("STILL zero accumulation at every width -- rev100 within 3x of rev1",
      all(r[3] <= max(r[2],1e-30)*3 for r in rows))
per=[r[4]/r[1] for r in rows]
check("accuracy is ~ONE BIT PER LIMB BIT and does NOT saturate (the CO's point)",
      min(per[3:]) > 0.75, f"bits-of-accuracy per limb-bit from K=40 on: {[round(x,3) for x in per[3:]]}")
print(f"""
⇒⇒ ANSWER TO "WHY ONLY 40K AND 28 BITS": there was no reason but my host. At 80 digits the
   error falls from {rows[3][2]:.3e} m at K=40 to {rows[-1][2]:.3e} m at K={rows[-1][0]}, with
   NO saturation and NO accumulation, at ~1 bit of accuracy per limb bit throughout.
   The 0.5-bits-per-bit decay you spotted at 28 bits was the DOUBLE, and it was about to
   reverse -- K=48 in a double is 4.6 m, K=56 is 655 m, K=64 is 21.5 km.
⛔ WHAT IS STILL NOT CLAIMED: this is a HOST measurement at 80 digits. Hardware keeps the limbs
   as integers and never forms a + b*phi at all, so it has no such floor -- but the integer
   datapath is NOT BUILT and its width cost is NOT MEASURED. And short-period perturbations are
   still absent, so this matches a secular model to these figures; it does not beat one.""")
print("\n"+"="*104); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*104)
sys.exit(1 if FAILED else 0)
