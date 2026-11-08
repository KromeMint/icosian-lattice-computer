#!/usr/bin/env python3
"""tg_order_audit.py -- IS THE RESIDUAL A BUG, OR THE TRUNCATION FIRST-ORDER THEORY OMITS?

CO 081130Z: "lets look at the fit, compare the error to the originating conditions, lets see if
we are goofing something small... double check it against prime framework field equations, take
care that you are calculating that in the right order and in the right direction."

⛔ THE DECISIVE TEST, NOT AN EYEBALL: scale J2 and watch how the residual scales.
   residual ~ J2^1  => a FIRST-ORDER error, i.e. a sign/order/formula BUG in what I wrote.
   residual ~ J2^2  => the SECOND-ORDER truncation first-order secular theory legitimately
                       omits. J2^2 is 1.17e-6 relative, which at 7,000 km is 8.2 m -- the right
                       order for the measured 22 m.
   The exponent is read off a log-log fit, with a POSITIVE CONTROL: flipping the sign of the J2
   term must make the fit dramatically WORSE. If flipping the sign does nothing, my test cannot
   see sign errors and the whole audit is worthless.
"""
import math, sys
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
MU=398600.4418; RE=6378.137; J2REAL=1.08262668e-3
a0=7000.0; e0=0.001; inc=math.radians(51.6)
def make(J2,sign=+1.0):
    n0=math.sqrt(MU/a0**3); PER=2*math.pi/n0
    def acc(r):
        x,y,z=r; rn=math.sqrt(x*x+y*y+z*z)
        k=sign*1.5*J2*MU*RE*RE/rn**5; zr=z*z/(rn*rn); c=-MU/rn**3
        return (c*x+k*x*(5*zr-1), c*y+k*y*(5*zr-1), c*z+k*z*(5*zr-3))
    def init():
        r=(a0*(1-e0),0.0,0.0); s=math.sqrt(MU*(1+e0)/(a0*(1-e0)))
        return list(r),[0.0,s*math.cos(inc),s*math.sin(inc)]
    def integ(samples,spo=16000):
        out={}; r,v=init(); h=PER/spo; t=0.0; eps=sorted(samples); ei=0
        while ei<len(eps):
            while ei<len(eps) and eps[ei]<=t+1e-12: out[eps[ei]]=tuple(r); ei+=1
            if ei>=len(eps): break
            hh=min(h,eps[ei]-t)
            a1=acc(r); v1=v[:]
            r2=[r[i]+.5*hh*v1[i] for i in range(3)]; a2=acc(r2); v2=[v[i]+.5*hh*a1[i] for i in range(3)]
            r3=[r[i]+.5*hh*v2[i] for i in range(3)]; a3=acc(r3); v3=[v[i]+.5*hh*a2[i] for i in range(3)]
            r4=[r[i]+hh*v3[i] for i in range(3)];    a4=acc(r4); v4=[v[i]+hh*a3[i] for i in range(3)]
            r=[r[i]+hh/6*(v1[i]+2*v2[i]+2*v3[i]+v4[i]) for i in range(3)]
            v=[v[i]+hh/6*(a1[i]+2*a2[i]+2*a3[i]+a4[i]) for i in range(3)]
            t+=hh
        return out,PER
    return integ
def sec_pos(prm,t,J2):
    a,e,i,Om,w,M0=prm
    p=a*(1-e*e); nn=math.sqrt(MU/a**3); f=1.5*J2*(RE/p)**2*nn
    R=Om-f*math.cos(i)*t; wq=w+f*(2-2.5*math.sin(i)**2)*t
    M=M0+(nn+f*math.sqrt(1-e*e)*(1-1.5*math.sin(i)**2))*t
    E=M
    for _ in range(90): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
    nu=2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2)); r=a*(1-e*math.cos(E))
    cR,sR=math.cos(R),math.sin(R); cw,sw=math.cos(wq),math.sin(wq); ci,si=math.cos(i),math.sin(i)
    Rm=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
        (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
        (sw*si,          cw*si,           ci  ))
    rp=(r*math.cos(nu), r*math.sin(nu), 0.0)
    return tuple(sum(Rm[k][j]*rp[j] for j in range(3)) for k in range(3))
nrm=lambda a,b: math.sqrt(sum((a[i]-b[i])**2 for i in range(3)))
def best_fit(J2,sign=+1.0,NS=120):
    integ=make(J2,sign)
    probe,PER=integ([0.0])
    ts=[PER*j/NS for j in range(NS)]
    TR,_=integ(ts)
    def cost(prm):
        return math.sqrt(sum(nrm(sec_pos(prm,t,J2),TR[t])**2 for t in ts)/NS)*1000
    prm=[a0,e0,inc,0.0,0.0,0.0]; step=[1.0,1e-4,1e-4,1e-4,1e-4,1e-4]; best=cost(prm)
    for _ in range(600):
        imp=False
        for k in range(6):
            for sg in (+1,-1):
                tr=prm[:]; tr[k]+=sg*step[k]; c=cost(tr)
                if c<best-1e-12: best=c; prm=tr; imp=True; break
        if not imp:
            step=[s*0.5 for s in step]
            if max(abs(s) for s in step)<1e-14: break
    return best,prm

print("="*100); print("1. HOW DOES THE IRREDUCIBLE RESIDUAL SCALE WITH J2?")
print("="*100)
print(f"    {'J2 / J2_real':>14} {'J2':>14} {'best-fit RMS (m)':>20}")
pts=[]
for s in (0.25,0.5,1.0,2.0,4.0):
    J2=J2REAL*s
    r,_=best_fit(J2)
    pts.append((J2,r))
    print(f"    {s:>14.2f} {J2:>14.6e} {r:>20,.3f}")
import math as _m
xs=[_m.log(p[0]) for p in pts]; ys=[_m.log(max(p[1],1e-12)) for p in pts]
mx=sum(xs)/len(xs); my=sum(ys)/len(ys)
slope=sum((xs[i]-mx)*(ys[i]-my) for i in range(len(xs)))/sum((x-mx)**2 for x in xs)
print(f"\n  log-log slope of residual vs J2 : {slope:.4f}")
check("the residual scales as J2^2 -- it is the SECOND-ORDER truncation, NOT a sign or"
      " ordering bug in the first-order terms", abs(slope-2.0)<0.25,
      f"slope {slope:.4f}; J2^1 would mean a formula error, J2^2 is the expected omission")

print("\n"+"="*100); print("2. POSITIVE CONTROL: does my test SEE a sign error at all?")
print("="*100)
good,_=best_fit(J2REAL,+1.0)
bad,_=best_fit(J2REAL,-1.0)
print(f"  best-fit RMS with the J2 term as written        : {good:>12,.1f} m")
print(f"  best-fit RMS with the J2 term SIGN-FLIPPED      : {bad:>12,.1f} m")
check("flipping the J2 sign makes the fit dramatically worse -- the test CAN see sign errors",
      bad > good*5, f"{bad/good:.1f}x worse. If this were ~1x the whole audit would be blind.")

print("\n"+"="*100); print("3. THE J2 ACCELERATION, TERM BY TERM, AGAINST THE STANDARD FORM")
print("="*100)
print("""  standard:  a_xy = -MU x/r^3 [1 - (3/2) J2 (RE/r)^2 (5 z^2/r^2 - 1)]
             a_z  = -MU z/r^3 [1 - (3/2) J2 (RE/r)^2 (5 z^2/r^2 - 3)]
  mine:      k = (3/2) J2 MU RE^2 / r^5 ;  a = -MU r/r^3 + k (x(5zr-1), y(5zr-1), z(5zr-3))
  expanding the standard: -MU x/r^3 + (3/2) J2 MU RE^2 x / r^5 (5 z^2/r^2 - 1)  -- IDENTICAL.""")
r=(5000.0,3000.0,2500.0)
rn=math.sqrt(sum(x*x for x in r))
mine=make(J2REAL)  # reuse the same acc via a closure probe
def acc_mine(r):
    x,y,z=r; rr=math.sqrt(x*x+y*y+z*z)
    k=1.5*J2REAL*MU*RE*RE/rr**5; zr=z*z/(rr*rr); c=-MU/rr**3
    return (c*x+k*x*(5*zr-1), c*y+k*y*(5*zr-1), c*z+k*z*(5*zr-3))
def acc_std(r):
    x,y,z=r; rr=math.sqrt(x*x+y*y+z*z); zr2=z*z/(rr*rr); t=1.5*J2REAL*(RE/rr)**2
    return (-MU*x/rr**3*(1-t*(5*zr2-1)), -MU*y/rr**3*(1-t*(5*zr2-1)), -MU*z/rr**3*(1-t*(5*zr2-3)))
am=acc_mine(r); as_=acc_std(r)
print(f"    mine     {am}")
print(f"    standard {as_}")
d=max(abs(am[i]-as_[i]) for i in range(3))
check("my J2 acceleration is term-for-term IDENTICAL to the standard form", d<1e-15,
      f"worst component difference {d:.3e} km/s^2")
print("\n"+"="*100); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)
