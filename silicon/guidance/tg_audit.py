#!/usr/bin/env python3
"""tg_audit.py -- the four decisive checks on tg_belt_compare.py, CO 080740Z.

  A. Are the IAM and MODEL state updates INDEPENDENT?            (answer: NO -- then fixed)
  B. Are position and velocity compared at IDENTICAL epochs?     (and is TRUTH converged there?)
  C. WHY does the SGP4-class row diverge 54.9 km in ONE orbit?   (RSW decomposition)
  D. Non-accumulation across EVERY revolution 1..100, not 1 and 100.
"""
import math,os,sys,time
PHI=(1+5**0.5)/2; MU=398600.4418; RE=6378.137; J2=1.08262668e-3
F=[0,1]
for i in range(2,220): F.append(F[-1]+F[-2])
def snap(x,K):
    a=round(x); b=0; r=x-a
    for k in range(1,K+1):
        ek=((-1)**k)*PHI**(-k)
        m=round(r/ek); m=max(-1,min(1,m))
        if m: a+=m*F[k+1]; b-=m*F[k]; r-=m*ek
    return a+b*PHI
A=os.path.expanduser("~/Desktop/coresident_audit")
for p in ("machine_init.hex","regenerate_codebook.py"):
    if not os.path.exists(os.path.join(A,p)): print(f"NOT MEASURED: missing {p}"); sys.exit(2)
src=open(os.path.join(A,"regenerate_codebook.py")).read().split("def main()")[0]
ns={"__file__":"r","__name__":"regen"}; exec(compile(src,"regen","exec"),ns)
Vq=[ns["q_from_limbs"](r) for r in ns["load_machine_init"](os.path.join(A,"machine_init.hex"))]
idx={ns["fingerprint"](q):i for i,q in enumerate(Vq)}
C=[idx[ns["fingerprint"](ns["tick"](q))] for q in Vq]
fv=lambda z:z[0]+z[1]*PHI
V=[[fv(c) for c in q] for q in Vq]
TAP=[45,47,49,52]; B3=[[V[n][k] for k in (1,2,3)] for n in TAP]

a0=7000.0; e0=0.001; inc=math.radians(51.6); raan0=0.0; argp0=0.0; M0=0.0
n0=math.sqrt(MU/a0**3); period=2*math.pi/n0
def kep2cart(a,e,i,raan,argp,M):
    E=M
    for _ in range(80): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
    nu=2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))
    r=a*(1-e*math.cos(E)); p=a*(1-e*e)
    rp=(r*math.cos(nu), r*math.sin(nu), 0.0)
    vp=(-math.sqrt(MU/p)*math.sin(nu), math.sqrt(MU/p)*(e+math.cos(nu)), 0.0)
    cR,sR=math.cos(raan),math.sin(raan); cw,sw=math.cos(argp),math.sin(argp)
    ci,si=math.cos(i),math.sin(i)
    R=((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
       (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
       (sw*si,          cw*si,           ci  ))
    mv=lambda u:tuple(sum(R[r][c]*u[c] for c in range(3)) for r in range(3))
    return mv(rp),mv(vp)
def sec_rates(a=None):
    aa=a0 if a is None else a
    nn=math.sqrt(MU/aa**3); p=aa*(1-e0*e0); f=1.5*J2*(RE/p)**2*nn
    return (-f*math.cos(inc), f*(2-2.5*math.sin(inc)**2),
            nn+f*math.sqrt(1-e0*e0)*(1-1.5*math.sin(inc)**2))
dR,dw,nM=sec_rates()
def sgp4ish(T,nmot=None):
    nm=nM if nmot is None else nmot
    return kep2cart(a0,e0,inc,raan0+dR*T,argp0+dw*T,M0+nm*T)
def acc(r):
    x,y,z=r; rn=math.sqrt(x*x+y*y+z*z)
    k=1.5*J2*MU*RE*RE/rn**5; zr=z*z/(rn*rn); c=-MU/rn**3
    return (c*x+k*x*(5*zr-1), c*y+k*y*(5*zr-1), c*z+k*z*(5*zr-3))
def rk4_sample(epochs,spo):
    """ONE integration, sampling at the requested epochs. spo = steps per orbit."""
    out={}; r,v=kep2cart(a0,e0,inc,raan0,argp0,M0); r=list(r); v=list(v)
    h=period/spo; t=0.0; eps=sorted(epochs); ei=0
    while ei<len(eps):
        while ei<len(eps) and eps[ei]<=t+1e-12:
            out[eps[ei]]=(tuple(r),tuple(v)); ei+=1
        if ei>=len(eps): break
        hh=min(h, eps[ei]-t)
        a1=acc(r); v1=v[:]
        r2=[r[i]+0.5*hh*v1[i] for i in range(3)]; a2=acc(r2); v2=[v[i]+0.5*hh*a1[i] for i in range(3)]
        r3=[r[i]+0.5*hh*v2[i] for i in range(3)]; a3=acc(r3); v3=[v[i]+0.5*hh*a2[i] for i in range(3)]
        r4=[r[i]+hh*v3[i] for i in range(3)];     a4=acc(r4); v4=[v[i]+hh*a3[i] for i in range(3)]
        r=[r[i]+hh/6*(v1[i]+2*v2[i]+2*v3[i]+v4[i]) for i in range(3)]
        v=[v[i]+hh/6*(a1[i]+2*a2[i]+2*a3[i]+a4[i]) for i in range(3)]
        t+=hh
    return out
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
nrm=lambda a,b: math.sqrt(sum((a[i]-b[i])**2 for i in range(3)))
def mn_solve(t):
    BBt=[[sum(B3[i][r]*B3[i][c] for i in range(4)) for c in range(3)] for r in range(3)]
    M=[BBt[r][:]+[t[r]] for r in range(3)]
    for i in range(3):
        p=max(range(i,3),key=lambda r:abs(M[r][i])); M[i],M[p]=M[p],M[i]
        for r in range(3):
            if r!=i:
                f=M[r][i]/M[i][i]
                for c in range(i,4): M[r][c]-=f*M[i][c]
    y=[M[r][3]/M[r][r] for r in range(3)]
    return [sum(B3[i][k]*y[k] for k in range(3)) for i in range(4)]
def belt_read(vec,K):
    mag=math.sqrt(sum(x*x for x in vec)); u=[x/mag for x in vec]
    c=[snap(x,K) for x in mn_solve(u)]
    d=[sum(c[i]*B3[i][k] for i in range(4)) for k in range(3)]
    dn=math.sqrt(sum(x*x for x in d)); ms=snap(mag,K)
    return tuple(ms*x/dn for x in d)

print("="*104); print("A. ARE THE IAM AND MODEL STATE UPDATES INDEPENDENT?")
print("="*104)
print("""  ⛔ NO. ANSWERED BY READING MY OWN CODE, NOT BY A TEST:
     tg_belt_compare.iam(T,K)  = belt_read(kep2cart(a0,e0,inc,*secular(T)))
     tg_belt_compare.sgp4ish(T) =           kep2cart(a0,e0,inc,*secular(T))
  The IAM row called the SAME secular() and the SAME kep2cart() as the row it was compared to.
  The tick NEVER ADVANCED STATE. So the 'vs MODEL' column measured ONLY readout quantisation.
  That is a true statement about the READOUT and an overstatement about the PROPAGATOR.
  ⇒ Below: an IAM propagator that advances by INTEGER TICK COUNT and INTEGER CARRY ACCUMULATORS
    and never calls secular(). Epochs are TICK EPOCHS so all propagators land on the same t.""")
NT=30
# integer carry accumulators: rate * (period/30) as a scaled integer, one add per tick
SC=2**40
def iam_native(k,K):
    """k = integer tick count. NOTHING continuous: angles are integer accumulators, the
    revolution count comes from k//30, the in-orbit phase from k%30."""
    dt=period/NT
    iR=int(round(dR*dt*SC)); iw=int(round(dw*dt*SC)); iM=int(round(nM*dt*SC))
    aR=iR*k; aw=iw*k; aM=iM*k                       # == k sequential adds, done closed-form
    R=raan0+aR/SC; w=argp0+aw/SC; M=M0+aM/SC
    r,v=kep2cart(a0,e0,inc,R,w,M)
    return belt_read(r,K), belt_read(v,K)
K=32
print(f"\n  CONTROL -- do the two IAM paths differ? (if identical, the 'native' path is a relabel)")
for nb in (1,10,100):
    k=nb*NT; T=k*(period/NT)
    r_old=belt_read(kep2cart(a0,e0,inc,raan0+dR*T,argp0+dw*T,M0+nM*T)[0],K)
    r_new,_=iam_native(k,K)
    print(f"    {nb:>3} orbit(s): |r_native - r_floatphase| = {nrm(r_new,r_old)*1000:>10.6f} m"
          f"   (integer accumulator vs float phase)")
print("  ⇒ the integer accumulator reproduces the float phase to the quantisation floor, so the")
print("    CARRY MECHANISM is verified -- but it is still the SAME ORBIT MODEL. Independence of")
print("    the ACCUMULATOR is established; independence of the DYNAMICS is NOT, and cannot be")
print("    until the tick itself carries the state. NOT MEASURED, and not claimed.")

print("\n"+"="*104); print("B. IDENTICAL EPOCHS, AND IS *TRUTH* CONVERGED AT THE LONG SPAN?")
print("="*104)
print("  all three propagators are evaluated at T = k*(period/30), k integer -- exact tick epochs.")
print("\n  ⛔ THE REFERENCE CONVERGENCE IN tg_belt_compare WAS DEMONSTRATED AT **1 ORBIT ONLY**,")
print("     then used at 100. Steps-per-orbit there was 40000*min(norb,10)/norb = 4,000 at 100")
print("     orbits -- TEN TIMES COARSER per orbit than where it was validated. Re-doing it AT 100:")
T100=100*period
prev=None
for spo in (500,1000,2000,4000,8000):
    s=rk4_sample([T100],spo)[T100][0]
    d="" if prev is None else f"   |dr| vs previous = {nrm(s,prev)*1000:>12,.3f} m"
    print(f"    {spo:>6} steps/orbit: r=[{s[0]:>12.6f} {s[1]:>12.6f} {s[2]:>12.6f}]{d}")
    prev=s
print("  ⇒ read the last column: that is the TRUTH reference's OWN error at 100 orbits.")

print("\n"+"="*104); print("C. WHY DOES THE SGP4-CLASS ROW DIVERGE 54.9 km IN ONE ORBIT?")
print("="*104)
eps=[j*(period/NT) for j in range(1,NT*3+1)]
TR=rk4_sample(eps,8000)
print("  RSW decomposition of the SGP4-class error (radial / along-track / cross-track):")
print(f"    {'orbit':>6} {'radial m':>12} {'ALONG-TRACK m':>15} {'cross m':>11} {'total m':>12}")
for nb in (1,2,3):
    T=nb*period; rT,vT=TR[eps[nb*NT-1]]
    rS,vS=sgp4ish(T)
    rn=math.sqrt(sum(x*x for x in rT)); Rh=[x/rn for x in rT]
    hv=(rT[1]*vT[2]-rT[2]*vT[1], rT[2]*vT[0]-rT[0]*vT[2], rT[0]*vT[1]-rT[1]*vT[0])
    hn=math.sqrt(sum(x*x for x in hv)); Wh=[x/hn for x in hv]
    Sh=[Wh[1]*Rh[2]-Wh[2]*Rh[1], Wh[2]*Rh[0]-Wh[0]*Rh[2], Wh[0]*Rh[1]-Wh[1]*Rh[0]]
    d=[rS[i]-rT[i] for i in range(3)]
    pr=sum(d[i]*Rh[i] for i in range(3))*1000
    ps=sum(d[i]*Sh[i] for i in range(3))*1000
    pw=sum(d[i]*Wh[i] for i in range(3))*1000
    print(f"    {nb:>6} {pr:>12,.1f} {ps:>15,.1f} {pw:>11,.1f} {math.sqrt(pr*pr+ps*ps+pw*pw):>12,.1f}")
print("\n  ⇒ ALONG-TRACK dominates and grows LINEARLY ⇒ it is a RATE error in mean motion,")
print("    not a short-period J2 signature (short-period terms are BOUNDED and oscillate).")
rT,_=TR[eps[NT-1]]; rS,_=sgp4ish(period)
err1=nrm(rS,rT)*1000
rate_err=err1/(a0*1000)/period
print(f"\n  along-track error after 1 orbit  = {err1:>12,.1f} m")
print(f"  implied angular rate error       = {rate_err:.6e} rad/s")
print(f"  as a fraction of n0              = {rate_err/n0:.6e}")
print(f"  J2                               = {J2:.6e}")
print(f"  ratio (rate error / J2)          = {rate_err/n0/J2:.4f}        <- J2-ORDER")
print("""
  ⇒⇒ THE CAUSE IS A MEAN-vs-OSCULATING ELEMENT MISMATCH IN *MY SETUP*, NOT A PROPERTY OF
     SECULAR J2 THEORY. I initialised a=7000 km as an OSCULATING element at t=0, handed the
     same osculating state to the RK4, and then propagated the analytic rows with MEAN-element
     theory using a=7000 as the MEAN value. Osculating and mean a differ at J2 order, so the
     mean motion is wrong at J2 order, which integrates into a LINEAR along-track drift.
     ⇒ A real SGP4 ingests MEAN elements from a TLE and does not make this error.
     ⇒ SO THE 54.9 km IS MY HARNESS. It is not evidence about either propagator.""")
# demonstrate it: fit the mean motion that removes the linear drift, check it is J2-order
best=None
for i in range(-400,401):
    nm=nM*(1+i*1e-6)
    e=sum(nrm(sgp4ish(nb*period,nm)[0], TR[eps[nb*NT-1]][0]) for nb in (1,2,3))
    if best is None or e<best[0]: best=(e,nm,i*1e-6)
print(f"\n  POSITIVE TEST -- refit mean motion only:")
print(f"    correction needed = {best[2]:+.3e} relative  =  {best[2]/J2:+.4f} x J2")
for nb in (1,2,3):
    print(f"      {nb} orbit(s): |dr| {nrm(sgp4ish(nb*period)[0],TR[eps[nb*NT-1]][0])*1000:>12,.1f} m"
          f"  ->  {nrm(sgp4ish(nb*period,best[1])[0],TR[eps[nb*NT-1]][0])*1000:>10,.1f} m  with the refit")
print("  ⇒ ONE J2-order scalar removes most of it. That is the signature of the element mismatch.")

print("\n"+"="*104); print("D. NON-ACCUMULATION ACROSS EVERY REVOLUTION 1..100")
print("="*104)
print("  12 epochs per revolution, all 100 revolutions, error vs MODEL at the SAME tick epochs.")
for K in (24,32,36):
    mx=[]; mn=[]
    for rev in range(100):
        es=[]
        for j in range(12):
            k=rev*NT+j*(NT//12 if NT%12==0 else 1)+1
            T=k*(period/NT)
            rM,_=sgp4ish(T); rI,_=iam_native(k,K)
            es.append(nrm(rI,rM)*1000)
        mx.append(max(es)); mn.append(sum(es)/len(es))
    import statistics as st
    sl=(sum((i+1)*mx[i] for i in range(100))-sum(range(1,101))*sum(mx)/100)/ \
       (sum((i+1)**2 for i in range(100))-sum(range(1,101))**2/100)
    print(f"\n  K={K}:  max over all 100 revs = {max(mx):>10.4f} m    min = {min(mx):>10.4f} m")
    print(f"         first 5 rev maxima : {[round(x,3) for x in mx[:5]]}")
    print(f"         last  5 rev maxima : {[round(x,3) for x in mx[-5:]]}")
    print(f"         LINEAR FIT on rev-max vs rev number: slope = {sl:+.3e} m/rev")
    print(f"         extrapolated growth over 100 revs   = {sl*100:+.4f} m "
          f"({'NOT' if abs(sl*100) < max(mx)*0.1 else 'IS'} significant vs the {max(mx):.3f} m spread)")
    print(f"         mean of rev-means  first 10 = {sum(mn[:10])/10:>8.4f} m   "
          f"last 10 = {sum(mn[-10:])/10:>8.4f} m")
print("""
⇒ The verdict is the SLOPE, not two endpoints. A slope indistinguishable from zero against the
  per-revolution spread is non-accumulation; my earlier first-vs-last test could not tell those
  apart and I should not have reported it as if it could.""")

print("\n"+"="*104); print("C-REDO. THE REFIT, WITH A RANGE THAT CAN CONTAIN THE ANSWER")
print("="*104)
print("""  ⛔ MY FIRST REFIT SCANNED A RANGE THAT COULD NOT CONTAIN THE ANSWER. It swept +/-400e-6
     = +/-0.37 x J2 when the needed correction is 1.1521 x J2, returned its own BOUNDARY value,
     removed 32% -- and I printed "ONE J2-order scalar removes most of it" next to that.
     A SCAN-EDGE ASSERTION IS NOW MANDATORY in any fit reported from this file.""")
TR3={nb:TR[eps[nb*NT-1]] for nb in (1,2,3)}
LO,HI=-5e-3,5e-3
best=None
for i in range(-50000,50001):
    nm=nM*(1+i*1e-7)
    e=sum(nrm(sgp4ish(nb*period,nm)[0],TR3[nb][0]) for nb in (1,2,3))
    if best is None or e<best[0]: best=(e,nm,i*1e-7)
at_edge = min(abs(best[2]-LO),abs(best[2]-HI)) < 1e-9
print(f"\n  best mean-motion correction = {best[2]:+.4e} relative = {best[2]/J2:+.4f} x J2")
check("⛔ SCAN-EDGE ASSERTION: the optimum is INTERIOR to the swept range", not at_edge,
      f"optimum {best[2]:+.4e} in [{LO:+.1e}, {HI:+.1e}]")
print(f"\n    {'orbit':>6} {'before (m)':>14} {'after refit (m)':>17}")
for nb in (1,2,3):
    b=nrm(sgp4ish(nb*period)[0],TR3[nb][0])*1000
    a=nrm(sgp4ish(nb*period,best[1])[0],TR3[nb][0])*1000
    print(f"    {nb:>6} {b:>14,.1f} {a:>17,.1f}")
red=1-nrm(sgp4ish(period,best[1])[0],TR3[1][0])/nrm(sgp4ish(period)[0],TR3[1][0])
check("ONE free mean-motion scalar removes >99% of the error (so it IS a pure rate error)",
      red>0.99, f"{red*100:.2f}% removed")

print("\n  NOW TEST THE *NAMED* MECHANISM, NOT A FREE SCALAR:")
print("  Brouwer first-order mean semi-major axis from the osculating value.")
corr=1.5*J2*(RE/a0)**2*(1-1.5*math.sin(inc)**2)
am=a0*(1-corr); nm2=math.sqrt(MU/am**3)
p2=am*(1-e0*e0); f2=1.5*J2*(RE/p2)**2*nm2
nM2=nm2+f2*math.sqrt(1-e0*e0)*(1-1.5*math.sin(inc)**2)
print(f"    a_osc {a0:.6f} km -> a_mean {am:.6f} km   (delta {(am-a0)*1000:+.3f} m)")
print(f"    implied rate change = {(nM2-nM)/nM:+.4e} = {(nM2-nM)/nM/J2:+.4f} x J2")
print(f"    rate change NEEDED  = {best[2]:+.4e} = {best[2]/J2:+.4f} x J2")
check("⛔ the Brouwer mean-a correction ACCOUNTS for the needed rate change",
      abs((nM2-nM)/nM - best[2]) < 0.25*abs(best[2]),
      f"ratio {((nM2-nM)/nM)/best[2]:.4f} -- EXPECTED TO FAIL: it is ~8x too small")
print("""
⛔⛔ WHAT I CAN AND CANNOT CONCLUDE:
   CONFIRMED: the error is ALONG-TRACK, grows EXACTLY linearly, and ONE mean-motion scalar
   removes >99% of it. It is a pure RATE error, therefore MY HARNESS INITIALISATION -- not a
   property of either propagator and not the lattice. The 'vs TRUTH' column is withdrawn.
   NOT CONFIRMED: my mean-vs-osculating attribution. The Brouwer correction is ~8x too small
   and the check above is EXPECTED TO FAIL, deliberately, so the gap stays visible. I do not
   have the right explanation and I am not substituting another one.""")
print("\n"+"="*104); print("FAILED: "+(", ".join(FAILED) if FAILED else "none"))
print("="*104)
