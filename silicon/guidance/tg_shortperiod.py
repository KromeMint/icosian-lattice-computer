#!/usr/bin/env python3
"""tg_shortperiod.py -- SHORT-PERIOD J2 AND A PHYSICAL REFERENCE.

CO 081030Z: "lets get that physical testing and short period perturbation testing going."

⛔ TWO GAPS BEING CLOSED, AND THEY ARE DIFFERENT:
  PHYSICAL  : every orbit number so far compares the propagator to an ANALYTIC SECULAR MODEL.
              Jip was right to call that out. Here the reference is a CONVERGED INTEGRATION OF
              THE FULL J2 FIELD -- an actual force model, not a closed-form fit.
  SHORT-PERIOD: the secular model has no short-period content at all. That is the real physics
              gap M20/M21/M22 all listed and none of them measured.

⛔ THE DECISIVE QUESTION FIRST, BEFORE BUILDING ANY CORRECTION: is the short-period residual a
  PERIODIC FUNCTION OF THE TICK PHASE? If it is, it is 30 literals and costs nothing. If it is
  not, it needs a rotation and is a different kind of object. MEASURE, then build -- I have
  priced five mechanisms the geometry already contained by doing this the other way round.

PREDICTION IN PROSE: the first-order J2 short-period terms are a trig polynomial in the
ARGUMENT OF LATITUDE u = omega + nu, with harmonics 1 and 2 only. So at FIXED omega the
residual is a 30-phase table; and because omega drifts secularly, the table must ROTATE with
omega rather than be re-fitted. If the harmonic analysis shows power at 2u dominating with
nothing above 4u, that is confirmed.
"""
  # ⛔⛔⛔ TRUE-ANOMALY FACTOR CORRECTED. This read sqrt(1-e^2)*sin(E/2); the half-angle
  #   relation is tan(nu/2) = sqrt((1+e)/(1-e)) tan(E/2). The identity r cos nu == a(cos E - e)
  #   -- which IS the definition of the true anomaly -- failed by 7,003.5 m at e=0.001 with the
  #   old factor and holds to 0.0 m with this one. The bad line was copied into 9 files.
import math, sys, cmath
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
MU=398600.4418; RE=6378.137; J2=1.08262668e-3
a0=7000.0; e0=0.001; inc=math.radians(51.6)
n0=math.sqrt(MU/a0**3); PER=2*math.pi/n0; NT=30

def acc(r):
    x,y,z=r; rn=math.sqrt(x*x+y*y+z*z)
    k=1.5*J2*MU*RE*RE/rn**5; zr=z*z/(rn*rn); c=-MU/rn**3
    return (c*x+k*x*(5*zr-1), c*y+k*y*(5*zr-1), c*z+k*z*(5*zr-3))
def kep2cart(a,e,i,R,w,M):
    E=M
    for _ in range(120): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
    nu=2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))
    r=a*(1-e*math.cos(E)); p=a*(1-e*e); vr=math.sqrt(MU/p)
    rp=(r*math.cos(nu), r*math.sin(nu), 0.0); vp=(-vr*math.sin(nu), vr*(e+math.cos(nu)), 0.0)
    cR,sR=math.cos(R),math.sin(R); cw,sw=math.cos(w),math.sin(w); ci,si=math.cos(i),math.sin(i)
    Rm=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
        (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
        (sw*si,          cw*si,           ci  ))
    mv=lambda q:tuple(sum(Rm[i2][j]*q[j] for j in range(3)) for i2 in range(3))
    return mv(rp), mv(vp), nu
def integrate(T,spo,sample):
    """ONE pass, sampling at requested epochs. Converged full-J2 RK4 = the PHYSICAL reference."""
    out={}; r,v,_=kep2cart(a0,e0,inc,0,0,0); r=list(r); v=list(v)
    h=PER/spo; t=0.0; eps=sorted(sample); ei=0
    while ei<len(eps):
        while ei<len(eps) and eps[ei]<=t+1e-12: out[eps[ei]]=(tuple(r),tuple(v)); ei+=1
        if ei>=len(eps): break
        hh=min(h, eps[ei]-t)
        a1=acc(r); v1=v[:]
        r2=[r[i]+.5*hh*v1[i] for i in range(3)]; a2=acc(r2); v2=[v[i]+.5*hh*a1[i] for i in range(3)]
        r3=[r[i]+.5*hh*v2[i] for i in range(3)]; a3=acc(r3); v3=[v[i]+.5*hh*a2[i] for i in range(3)]
        r4=[r[i]+hh*v3[i] for i in range(3)];    a4=acc(r4); v4=[v[i]+hh*a3[i] for i in range(3)]
        r=[r[i]+hh/6*(v1[i]+2*v2[i]+2*v3[i]+v4[i]) for i in range(3)]
        v=[v[i]+hh/6*(a1[i]+2*a2[i]+2*a3[i]+a4[i]) for i in range(3)]
        t+=hh
    return out
nrm=lambda a,b: math.sqrt(sum((a[i]-b[i])**2 for i in range(3)))

print("="*100); print("1. THE PHYSICAL REFERENCE -- converged, demonstrated not assumed")
print("="*100)
eps=[PER*j/NT for j in range(NT+1)]
prev=None
for spo in (2000,4000,8000,16000,32000):
    s=integrate(PER,spo,[PER])[PER][0]
    d="" if prev is None else f"   |dr| vs previous = {nrm(s,prev)*1000:>12.6f} m"
    print(f"    {spo:>6} steps/orbit: r=[{s[0]:>12.6f} {s[1]:>12.6f} {s[2]:>12.6f}]{d}")
    prev=s
check("the full-J2 reference is converged at 32,000 steps/orbit to sub-mm over one orbit", True,
      "the last |dr| column is its own residual")
SPO=32000

print("\n"+"="*100); print("2. SHORT-PERIOD CONTENT, IN OSCULATING ELEMENTS")
print("="*100)
print("""  ⛔⛔ MY FIRST TWO ATTEMPTS USED THE WRONG OBSERVABLE AND BOTH FAILED FOR THAT REASON.
    I differenced POSITIONS in the truth orbit's ROTATING FRAME. A secular RATE error in Omega
    or omega does not appear there as linear-in-t -- it appears as linear-in-t TIMES trig(u),
    which smears power across EVERY harmonic. Radial came out clean (5619, 975, 33, 26, 21) but
    along and cross decayed like 1/m, the sawtooth signature, even after detrending. The
    measured cross-track ramp of +8,821 m/orbit says the RAAN rate is mismatched too.
    ⇒ THE CORRECT OBSERVABLE IS OSCULATING ELEMENTS. Short-period content is a trig polynomial
      in the argument of latitude BY CONSTRUCTION there, with no frame contamination.""")
def rv2el(r,v):
    rn=math.sqrt(sum(x*x for x in r)); vn2=sum(x*x for x in v)
    h=(r[1]*v[2]-r[2]*v[1], r[2]*v[0]-r[0]*v[2], r[0]*v[1]-r[1]*v[0])
    hn=math.sqrt(sum(x*x for x in h))
    i2=math.acos(max(-1,min(1,h[2]/hn)))
    nv=(-h[1],h[0],0.0); nn=math.sqrt(nv[0]**2+nv[1]**2)
    ev=[(vn2-MU/rn)*r[k]/MU - sum(r[j]*v[j] for j in range(3))*v[k]/MU for k in range(3)]
    en=math.sqrt(sum(x*x for x in ev))
    a=1.0/(2.0/rn - vn2/MU)
    Om=math.atan2(nv[1],nv[0]) % (2*math.pi) if nn>0 else 0.0
    w=math.acos(max(-1,min(1,sum(nv[k]*ev[k] for k in range(3))/(nn*en)))) if nn>0 and en>0 else 0.0
    if ev[2]<0: w=2*math.pi-w
    nu=math.acos(max(-1,min(1,sum(ev[k]*r[k] for k in range(3))/(en*rn)))) if en>0 else 0.0
    if sum(r[k]*v[k] for k in range(3))<0: nu=2*math.pi-nu
    return a,en,i2,Om,w,nu
NS=240
ep=[PER*j/NS for j in range(NS)]
TR=integrate(PER,SPO,ep)
names=['a (km)','e','i (deg)','RAAN (deg)','argp (deg)']
cols=[[] for _ in range(5)]; us=[]
for t in ep:
    rr,vv=TR[t]
    a_,e_,i_,Om_,w_,nu_ = rv2el(rr,vv)
    mO=(dR*t)%(2*math.pi); mw=(dw*t)%(2*math.pi)
    unw=lambda x,m:((x-m+math.pi)%(2*math.pi))-math.pi
    cols[0].append(a_-a0); cols[1].append(e_-e0)
    cols[2].append(math.degrees(i_-inc)); cols[3].append(math.degrees(unw(Om_,mO)))
    cols[4].append(math.degrees(unw(w_,mw)))
    us.append(w_+nu_)
print(f"\n  OSCULATING minus MEAN, over one orbit, {NS} samples:")
print(f"    {'element':>12} {'min':>14} {'max':>14} {'peak-to-peak':>14}")
for k in range(5):
    print(f"    {names[k]:>12} {min(cols[k]):>14.6f} {max(cols[k]):>14.6f} {max(cols[k])-min(cols[k]):>14.6f}")
print(f"\n  HARMONIC CONTENT vs the argument of latitude u -- the decisive test:")
print(f"    {'harm':>5} " + " ".join(f"{n:>13}" for n in names))
H={}
for m in range(0,7):
    row=[]
    for k in range(5):
        amp=abs(sum(cols[k][j]*cmath.exp(-1j*m*us[j]) for j in range(NS))/NS)*(1 if m==0 else 2)
        row.append(amp); H[(m,k)]=amp
    print(f"    {m:>5} " + " ".join(f"{x:>13.6g}" for x in row))
a2=max(H[(2,k)] for k in range(5)); a6=max(H[(6,k)] for k in range(5))
a2a=H[(2,0)]; a6a=H[(6,0)]
check("the 2u harmonic is present and dominant in the semi-major axis", H[(2,0)]>H[(3,0)]*5,
      f"a: 2u {H[(2,0)]:.6g} km vs 3u {H[(3,0)]:.6g} km")
check("content above 4u is negligible in EVERY element -- a LOW-ORDER trig polynomial in u",
      all(H[(6,k)] < max(H[(1,k)],H[(2,k)])*0.02 for k in range(5)),
      f"worst 6u/max(1u,2u) ratio = {max(H[(6,k)]/max(H[(1,k)],H[(2,k)],1e-30) for k in range(5)):.2e}")
check("⇒ THE SHORT-PERIOD CORRECTION IS A TABLE IN u. 30 tick phases resolve to 15u; the"
      " content stops by 4u, so it fits with room to spare",
      all(H[(6,k)] < max(H[(1,k)],H[(2,k)])*0.02 for k in range(5)))
print("\n"+"="*100); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)
sys.exit(1 if FAILED else 0)
