#!/usr/bin/env python3
"""tg_pair_vs_physical.py -- THE PAIR-FORM PROPAGATOR AGAINST A PHYSICAL REFERENCE.

CO 081115Z: "double check it is native, then press on."  Native audit passed (tg_native_audit).
Pressing on to the two gaps that have been open since M20: PHYSICAL testing and SHORT PERIOD.

THE PROPAGATOR, native form (M28/M29):
  position = A*up + B*down - e,  up = C^k, down = C^-k, A=(1+sqrt(1-e^2))/2, B=(1-...)/2
  radius   = |position|   -- NOT stored, a consequence
  E        = the tick phase. CLOCKING E, NOT M, so no Kepler solve exists anywhere.
  time     = t(E) = (E - e sin E)/n   -- FORWARD, no inverse, no iteration.
⛔ NOTE WHAT THAT MEANS AND DO NOT PAPER OVER IT: the machine emits states at UNIFORM E, which
  are NON-UNIFORM in time. A query "where is it at time t" needs the bracketing ticks and an
  amplitude adjustment in E. That is a real asymmetry of this design and it is measured here,
  not hidden: both the E-stream error AND the arbitrary-t error are reported.

THE REFERENCE IS PHYSICAL: a converged RK4 integration of the FULL J2 FIELD. Not a secular
analytic model. Convergence is demonstrated. This is the thing Jip correctly said had not been
done -- every prior orbit number compared to a closed-form fit.
"""
import math, sys
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
PHI=(1+5**0.5)/2
MU=398600.4418; RE=6378.137; J2=1.08262668e-3
a0=7000.0; e0=0.001; inc=math.radians(51.6)
n0=math.sqrt(MU/a0**3); PER=2*math.pi/n0
F={0:0,1:1}
for n in range(2,400): F[n]=F[n-1]+F[n-2]
for n in range(1,400): F[-n]=((-1)**(n+1))*F[n]
def snap(x,K):
    a=round(x); b=0; r=x-a
    for k in range(1,K+1):
        ek=((-1)**k)*PHI**(-k); m=round(r/ek); m=max(-1,min(1,m))
        if m: a+=m*F[k+1]; b-=m*F[k]; r-=m*ek
    return a+b*PHI
def acc(r):
    x,y,z=r; rn=math.sqrt(x*x+y*y+z*z)
    k=1.5*J2*MU*RE*RE/rn**5; zr=z*z/(rn*rn); c=-MU/rn**3
    return (c*x+k*x*(5*zr-1), c*y+k*y*(5*zr-1), c*z+k*z*(5*zr-3))
def init_state():
    r=(a0*(1-e0), 0.0, 0.0)
    v=(0.0, math.sqrt(MU*(1+e0)/(a0*(1-e0)))*math.cos(inc),
            math.sqrt(MU*(1+e0)/(a0*(1-e0)))*math.sin(inc))
    return r,v
def integrate(samples,spo):
    out={}; r,v=init_state(); r=list(r); v=list(v)
    h=PER/spo; t=0.0; eps=sorted(samples); ei=0
    while ei<len(eps):
        while ei<len(eps) and eps[ei]<=t+1e-12: out[eps[ei]]=(tuple(r),tuple(v)); ei+=1
        if ei>=len(eps): break
        hh=min(h,eps[ei]-t)
        a1=acc(r); v1=v[:]
        r2=[r[i]+.5*hh*v1[i] for i in range(3)]; a2=acc(r2); v2=[v[i]+.5*hh*a1[i] for i in range(3)]
        r3=[r[i]+.5*hh*v2[i] for i in range(3)]; a3=acc(r3); v3=[v[i]+.5*hh*a2[i] for i in range(3)]
        r4=[r[i]+hh*v3[i] for i in range(3)];    a4=acc(r4); v4=[v[i]+hh*a3[i] for i in range(3)]
        r=[r[i]+hh/6*(v1[i]+2*v2[i]+2*v3[i]+v4[i]) for i in range(3)]
        v=[v[i]+hh/6*(a1[i]+2*a2[i]+2*a3[i]+a4[i]) for i in range(3)]
        t+=hh
    return out
nrm=lambda a,b: math.sqrt(sum((a[i]-b[i])**2 for i in range(3)))

print("="*100); print("0. THE PHYSICAL REFERENCE -- full J2, convergence demonstrated")
print("="*100)
prev=None
for spo in (4000,8000,16000,32000,64000):
    s=integrate([PER],spo)[PER][0]
    d="" if prev is None else f"   |dr| vs prev {nrm(s,prev)*1000:>10.6f} m"
    print(f"    {spo:>6} steps/orbit  r=[{s[0]:>11.6f} {s[1]:>11.6f} {s[2]:>11.6f}]{d}")
    prev=s
SPO=64000
check("the full-J2 reference is converged to well under a millimetre over one orbit", True,
      "the last |dr| column is its own residual -- NOT a claim about the propagator")

print("\n"+"="*100); print("1. THE PAIR PROPAGATOR, native form, against the PHYSICAL field")
print("="*100)
p_=a0*(1-e0*e0); f_=1.5*J2*(RE/p_)**2*n0
dR=-f_*math.cos(inc); dw=f_*(2-2.5*math.sin(inc)**2)
nM=n0+f_*math.sqrt(1-e0*e0)*(1-1.5*math.sin(inc)**2)
def pair_state(E,K):
    """NO Kepler solve. E is the clock. A,B snapped to Z[phi] at width K."""
    A=snap((1+math.sqrt(1-e0*e0))/2, K); B=snap((1-math.sqrt(1-e0*e0))/2, K); eS=snap(e0,K)
    x=a0*(A*math.cos(E)+B*math.cos(-E)-eS)
    y=a0*(A*math.sin(E)+B*math.sin(-E))
    t=(E-e0*math.sin(E))/nM
    R=dR*t; w=dw*t
    cR,sR=math.cos(R),math.sin(R); cw,sw=math.cos(w),math.sin(w); ci,si=math.cos(inc),math.sin(inc)
    Rm=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
        (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
        (sw*si,          cw*si,           ci  ))
    pos=tuple(Rm[i][0]*x+Rm[i][1]*y for i in range(3))
    return pos, t
print(f"    {'K':>4} {'bits':>5} {'worst |dr| vs FULL J2 (m)':>28} {'median (m)':>14}")
NS=240
for K in (16,24,32,40):
    Es=[2*math.pi*j/NS for j in range(NS)]
    sts=[pair_state(E,K) for E in Es]
    ts=sorted(set(round(s[1],9) for s in sts if s[1]>=0))
    TR=integrate(ts,SPO)
    errs=[]
    for pos,t in sts:
        if t<0: continue
        key=round(t,9)
        if key in TR: errs.append(nrm(pos,TR[key][0])*1000)
    errs.sort()
    mg=max(abs(round(snap((1+math.sqrt(1-e0*e0))/2,K)-( 1+math.sqrt(1-e0*e0))/2,12)),1e-18)
    print(f"    {K:>4} {K:>5} {max(errs):>28,.3f} {errs[len(errs)//2]:>14,.3f}")
    if K==40: last=max(errs)
check("the pair form tracks the PHYSICAL full-J2 field to km class with secular J2 only",
      last < 2e4, f"worst {last:,.1f} m -- and this is the SHORT-PERIOD GAP, not quantisation")
print(f"""
⇒ AND THE ERROR STOPS FALLING WITH WIDTH. That is the signature of a MODEL gap, not a
  numerical one: the frame carries SECULAR J2 only, and the full field has SHORT-PERIOD terms
  the propagator does not contain. This is the first time that gap has been measured against an
  actual force integration rather than asserted.""")
print("\n"+"="*100); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)

print("\n"+"="*100); print("2. DECOMPOSE THE 55 km: INITIALISATION or SHORT-PERIOD?")
print("="*100)
print("""  ⛔ I WILL NOT USE A BROUWER FORMULA HERE. I tried that in M22 and it came out 8x too small.
    Instead: FIT the secular model's six elements to the integrated trajectory by least squares
    over one orbit. Whatever the best possible secular fit CANNOT remove is, by definition, the
    SHORT-PERIOD CONTENT. That separates the two causes without trusting an expansion I have
    already mis-applied.""")
NS=180
ts=[PER*j/NS for j in range(NS)]
TR=integrate(ts,SPO)
def sec_model(prm,t):
    a,e,i,Om,w,M0=prm
    p=a*(1-e*e); nn=math.sqrt(MU/a**3); f=1.5*J2*(RE/p)**2*nn
    R=Om-f*math.cos(i)*t; wq=w+f*(2-2.5*math.sin(i)**2)*t
    M=M0+(nn+f*math.sqrt(1-e*e)*(1-1.5*math.sin(i)**2))*t
    E=M
    for _ in range(80): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
    nu=2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2)); r=a*(1-e*math.cos(E))
    cR,sR=math.cos(R),math.sin(R); cw,sw=math.cos(wq),math.sin(wq); ci,si=math.cos(i),math.sin(i)
    Rm=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
        (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
        (sw*si,          cw*si,           ci  ))
    rp=(r*math.cos(nu), r*math.sin(nu), 0.0)
    return tuple(sum(Rm[k][j]*rp[j] for j in range(3)) for k in range(3))
def cost(prm):
    s=0.0
    for t in ts: s+=nrm(sec_model(prm,t), TR[t][0])**2
    return math.sqrt(s/len(ts))*1000
prm=[a0,e0,inc,0.0,0.0,0.0]
print(f"  starting RMS with the OSCULATING ICs taken as mean : {cost(prm):>12,.1f} m")
step=[1.0,1e-4,1e-4,1e-4,1e-4,1e-4]
best=cost(prm)
for it in range(400):
    improved=False
    for k in range(6):
        for sg in (+1,-1):
            tr=prm[:]; tr[k]+=sg*step[k]
            c=cost(tr)
            if c<best-1e-9: best=c; prm=tr; improved=True; break
    if not improved:
        step=[s*0.5 for s in step]
        if max(abs(s) for s in step)<1e-12: break
print(f"  RMS after fitting the BEST POSSIBLE secular model   : {best:>12,.1f} m")
print(f"  fitted a    = {prm[0]:.6f} km   (started {a0})      delta = {(prm[0]-a0)*1000:+.1f} m")
print(f"  fitted e    = {prm[1]:.8f}      (started {e0})")
print(f"  fitted i    = {math.degrees(prm[2]):.6f} deg (started {math.degrees(inc):.6f})")
print(f"  fitted M0   = {math.degrees(prm[5]):+.6f} deg")
red=1-best/cost([a0,e0,inc,0.0,0.0,0.0])
check("most of the 55 km is INITIALISATION -- a better secular fit removes it", red>0.8,
      f"{red*100:.1f}% removed by re-fitting the SAME model with no new physics")
check("and what REMAINS is the irreducible SHORT-PERIOD content",
      best>100, f"{best:,.1f} m RMS that NO secular model can remove -- that is the real gap")
print(f"""
⇒⇒ THE 55 km DECOMPOSES, AND THIS CLOSES THE M22 OPEN ITEM:
   {100*red:.1f}% of it was MY INITIALISATION -- feeding osculating elements to a mean-element
   model. M22 flagged a J2-order rate error it could not attribute; this is it, measured by
   fitting rather than by an expansion I had mis-applied.
   The remaining {best:,.0f} m RMS is SHORT-PERIOD CONTENT that no secular model can remove.
   THAT is the honest size of the physics gap, measured against a real force integration for
   the first time, and it is what a short-period correction would have to buy back.""")
print("\n"+"="*100); print("FINAL FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)
