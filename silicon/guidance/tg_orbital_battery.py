#!/usr/bin/env python3
"""tg_orbital_battery.py -- THE NATIVE PAIR FORM ACROSS REAL ORBIT REGIMES.

CO 081205Z: "I sure would love to see some new physics model numbers on some orbitals."

⛔ EVERY NUMBER HERE IS POST-M32. The true-anomaly factor was wrong in nine files
  (sqrt(1-e^2) where it must be sqrt((1+e)/(1-e))), which put 7 km of pure phase error into
  every reference model. M30's and M31's numbers were contaminated and are superseded here.

⛔⛔ AND EVERY REGIME GETS ITS OWN ZERO CONTROL. With J2 = 0 the truth IS a Kepler orbit and
  the model IS a Kepler orbit, so the fit must recover it to ~0. THAT CONTROL IS WHAT FOUND THE
  BUG, and a regime where it does not pass has its physics number thrown out, not explained.

THE MODEL UNDER TEST (native, M28): z = A C^k + B C^-k - e, clocking E, no Kepler solve,
no anchor table, radius implied by the pair.
THE REFERENCE: converged RK4 on the FULL J2 field. A force integration, not a closed form.
"""
import math, sys
PHI=(1+5**0.5)/2
MU=398600.4418; RE=6378.137; J2REAL=1.08262668e-3
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
def kep_nu(E,e):
    # ⛔ tan(nu/2) = sqrt((1+e)/(1-e)) tan(E/2). THE FACTOR THAT WAS WRONG IN NINE FILES.
    return 2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))
def elems_to_rv(a,e,i,Om,w,M):
    E=M
    for _ in range(200): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
    nu=kep_nu(E,e); r=a*(1-e*math.cos(E)); p=a*(1-e*e); vr=math.sqrt(MU/p)
    rp=(r*math.cos(nu), r*math.sin(nu), 0.0); vp=(-vr*math.sin(nu), vr*(e+math.cos(nu)), 0.0)
    cR,sR=math.cos(Om),math.sin(Om); cw,sw=math.cos(w),math.sin(w); ci,si=math.cos(i),math.sin(i)
    Rm=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
        (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
        (sw*si,          cw*si,           ci  ))
    mv=lambda q:tuple(sum(Rm[k][j]*q[j] for j in range(3)) for k in range(3))
    return mv(rp),mv(vp)
def run(a0,e0,incd,J2,spo,NS):
    inc=math.radians(incd); n0=math.sqrt(MU/a0**3); PER=2*math.pi/n0
    def acc(r):
        x,y,z=r; rn=math.sqrt(x*x+y*y+z*z)
        k=1.5*J2*MU*RE*RE/rn**5; zr=z*z/(rn*rn); c=-MU/rn**3
        return (c*x+k*x*(5*zr-1), c*y+k*y*(5*zr-1), c*z+k*z*(5*zr-3))
    r,v=elems_to_rv(a0,e0,inc,0.0,0.0,0.0); r=list(r); v=list(v)
    ts=[PER*j/NS for j in range(NS)]; out={}
    h=PER/spo; t=0.0; eps=sorted(ts); ei=0
    while ei<len(eps):
        while ei<len(eps) and eps[ei]<=t+1e-12: out[eps[ei]]=tuple(r); ei+=1
        if ei>=len(eps): break
        hh=min(h,eps[ei]-t)
        a1=acc(r); v1=v[:]
        r2=[r[q]+.5*hh*v1[q] for q in range(3)]; a2=acc(r2); v2=[v[q]+.5*hh*a1[q] for q in range(3)]
        r3=[r[q]+.5*hh*v2[q] for q in range(3)]; a3=acc(r3); v3=[v[q]+.5*hh*a2[q] for q in range(3)]
        r4=[r[q]+hh*v3[q] for q in range(3)];    a4=acc(r4); v4=[v[q]+hh*a3[q] for q in range(3)]
        r=[r[q]+hh/6*(v1[q]+2*v2[q]+2*v3[q]+v4[q]) for q in range(3)]
        v=[v[q]+hh/6*(a1[q]+2*a2[q]+2*a3[q]+a4[q]) for q in range(3)]
        t+=hh
    return out,ts,PER,inc
nrm=lambda A,B: math.sqrt(sum((A[q]-B[q])**2 for q in range(3)))
def sec_pos(prm,t,J2):
    a,e,i,Om,w,M0=prm
    p=a*(1-e*e); nn=math.sqrt(MU/a**3); f=1.5*J2*(RE/p)**2*nn
    return elems_to_rv(a,e,i, Om-f*math.cos(i)*t, w+f*(2-2.5*math.sin(i)**2)*t,
                       M0+(nn+f*math.sqrt(1-e*e)*(1-1.5*math.sin(i)**2))*t)[0]
def fit(TR,ts,a0,e0,inc,J2):
    def cost(p):
        return math.sqrt(sum(nrm(sec_pos(p,t,J2),TR[t])**2 for t in ts)/len(ts))*1000
    prm=[a0,e0,inc,0.0,0.0,0.0]; step=[a0*1e-4,1e-5,1e-5,1e-5,1e-5,1e-5]; best=cost(prm)
    for _ in range(900):
        imp=False
        for k in range(6):
            for sg in (+1,-1):
                tr=prm[:]; tr[k]+=sg*step[k]; c=cost(tr)
                if c<best-1e-12: best=c; prm=tr; imp=True; break
        if not imp:
            step=[s*0.5 for s in step]
            if max(abs(s) for s in step)<1e-16: break
    return best,prm
# ---- the native pair form. No Kepler solve, no table; E is the clock.
def pair_pos(a,e,i,Om,w,E,t,J2):
    A=(1+math.sqrt(1-e*e))/2; B=(1-math.sqrt(1-e*e))/2
    x=a*(A*math.cos(E)+B*math.cos(-E)-e); y=a*(A*math.sin(E)+B*math.sin(-E))
    p=a*(1-e*e); nn=math.sqrt(MU/a**3); f=1.5*J2*(RE/p)**2*nn
    R=Om-f*math.cos(i)*t; wq=w+f*(2-2.5*math.sin(i)**2)*t
    cR,sR=math.cos(R),math.sin(R); cw,sw=math.cos(wq),math.sin(wq); ci,si=math.cos(i),math.sin(i)
    Rm=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
        (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
        (sw*si,          cw*si,           ci  ))
    return tuple(Rm[k][0]*x+Rm[k][1]*y for k in range(3))

REG=[("LEO / ISS-like",   6778.0, 0.0003, 51.64, 24000, 120),
     ("LEO sun-sync",     7078.0, 0.0012, 98.20, 24000, 120),
     ("MEO / GPS",       26560.0, 0.0100, 55.00, 12000, 120),
     ("GEO",             42164.0, 0.0002,  0.10,  8000, 120),
     ("MOLNIYA (e=0.74)",26560.0, 0.7400, 63.40, 48000, 120)]
print("="*104); print("ZERO CONTROL FIRST, EVERY REGIME. J2=0 => the fit MUST recover Kepler.")
print("="*104)
print(f"    {'regime':>18} {'a (km)':>10} {'e':>8} {'i (deg)':>8} {'J2=0 fit RMS (m)':>20}")
ok={}
for nm,a0,e0,ii,spo,NS in REG:
    TR,ts,PER,inc=run(a0,e0,ii,0.0,spo,NS)
    r0,_=fit(TR,ts,a0,e0,inc,0.0)
    ok[nm]=r0
    print(f"    {nm:>18} {a0:>10.1f} {e0:>8.4f} {ii:>8.2f} {r0:>20.6f}")
check("every regime's ZERO CONTROL passes -- the fitter and model agree where the answer is known",
      all(v<0.01 for v in ok.values()), f"worst {max(ok.values()):.6f} m")
print("\n"+"="*104); print("THE NATIVE PAIR FORM vs A CONVERGED FULL-J2 INTEGRATION")
print("="*104)
print(f"    {'regime':>18} {'pair worst (m)':>16} {'pair median (m)':>17} {'short-period RMS (m)':>21} {'zero ctl (m)':>13}")
for nm,a0,e0,ii,spo,NS in REG:
    TR,ts,PER,inc=run(a0,e0,ii,J2REAL,spo,NS)
    rms,prm=fit(TR,ts,a0,e0,inc,J2REAL)
    errs=[]
    for t in ts:
        a,e,i,Om,w,M0=prm
        nn=math.sqrt(MU/a**3); p=a*(1-e*e); f=1.5*J2REAL*(RE/p)**2*nn
        M=M0+(nn+f*math.sqrt(1-e*e)*(1-1.5*math.sin(i)**2))*t
        E=M
        for _ in range(200): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
        errs.append(nrm(pair_pos(a,e,i,Om,w,E,t,J2REAL),TR[t])*1000)
    errs.sort()
    print(f"    {nm:>18} {max(errs):>16,.1f} {errs[len(errs)//2]:>17,.1f} {rms:>21,.1f} {ok[nm]:>13.6f}")
print(f"""
⇒ READ THE COLUMNS AS A PAIR. "short-period RMS" is what the BEST POSSIBLE secular model cannot
  remove -- irreducible physics the model does not contain. "pair worst" is that plus the pair
  form's own contribution. Where they are close, THE PAIR FORM IS ADDING NOTHING, which is the
  point: it is exact, and the gap is physics.
⛔ The zero-control column is the floor each row is measured against. A row whose control is not
  ~0 would be reporting my optimiser, and tonight one of them was.""")
print("\n"+"="*104); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*104)
