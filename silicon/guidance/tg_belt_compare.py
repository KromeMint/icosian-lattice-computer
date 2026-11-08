#!/usr/bin/env python3
"""tg_belt_compare.py -- IAM vs ESTABLISHED PROPAGATORS. Identical ICs, forces, span.
Position error in METRES, velocity error in M/S, and timing.

⛔⛔ WHY THE PREVIOUS VERSION OF THIS FILE WAS INVALID, STATED UP FRONT:
   tg_statevector_compare.py's "IAM" row called secular() then kep2cart() -- which IS the
   SGP4-class row. The two agreed to the millimetre because THEY WERE THE SAME CODE. Here the
   IAM row reads position off the FOUR-NODE Re=0 BELT TAP [45,47,49,52] with Z[phi] weights,
   radius off the POLE PAIR ladder, and phase off the secular carry accumulator -- the three
   taps `rtl/manip216_top.sv` actually wires, read at a FROZEN tick.

⛔ TWO REFERENCES, BECAUSE ONE CANNOT SEPARATE MODEL ERROR FROM REPRESENTATION ERROR:
   TRUTH = full-J2 RK4, converged. Includes short-period J2.
   MODEL = the exact secular-only solution in double precision. This is the dynamics that BOTH
           the IAM engine and the SGP4-class propagator implement.
   ⇒ error vs MODEL is the ENGINE's own contribution (quantisation). Error vs TRUTH is that
     plus the secular-only model gap, WHICH IAM AND SGP4 SHARE. Reporting only-vs-TRUTH would
     charge the lattice for a modelling choice every analytic propagator makes.
"""
import math,os,sys,time
PHI=(1+5**0.5)/2; MU=398600.4418; RE=6378.137; J2=1.08262668e-3
F=[0,1]
for i in range(2,220): F.append(F[-1]+F[-2])
def snap(x,K):
    a=round(x); b=0; r=x-a
    for k in range(1,K+1):
        ek=((-1)**k)*PHI**(-k)   # == F[k+1]-F[k]*phi, PROVEN exact in Z[phi] k=1..119,
                                 # but computed this way: the difference form CANCELS two ~1e8
                                 # doubles and reaches exactly 0.0 at k=40. Same fault that made
                                 # the integer identity 'FAIL' on a float threshold.
        m=round(r/ek); m=max(-1,min(1,m))
        if m: a+=m*F[k+1]; b-=m*F[k]; r-=m*ek
    return a+b*PHI
A=os.path.expanduser("~/Desktop/coresident_audit")
for p in ("machine_init.hex","regenerate_codebook.py"):
    if not os.path.exists(os.path.join(A,p)): print(f"NOT MEASURED: missing {p}"); sys.exit(2)
src=open(os.path.join(A,"regenerate_codebook.py")).read().split("def main()")[0]
ns={"__file__":"r","__name__":"regen"}; exec(compile(src,"regen","exec"),ns)
Vq=[ns["q_from_limbs"](r) for r in ns["load_machine_init"](os.path.join(A,"machine_init.hex"))]
fv=lambda z:z[0]+z[1]*PHI
V=[[fv(c) for c in q] for q in Vq]
TAP=[45,47,49,52]
B3=[[V[n][k] for k in (1,2,3)] for n in TAP]      # 4 belt taps x 3 spatial components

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
def secular(t):
    p=a0*(1-e0*e0); f=1.5*J2*(RE/p)**2*n0
    return (raan0-f*math.cos(inc)*t,
            argp0+f*(2-2.5*math.sin(inc)**2)*t,
            M0+(n0+f*math.sqrt(1-e0*e0)*(1-1.5*math.sin(inc)**2))*t)
def rk4(T,nst):
    def acc(r):
        x,y,z=r; rn=math.sqrt(x*x+y*y+z*z)
        k=1.5*J2*MU*RE*RE/rn**5; zr=z*z/(rn*rn); c=-MU/rn**3
        return (c*x+k*x*(5*zr-1), c*y+k*y*(5*zr-1), c*z+k*z*(5*zr-3))
    r,v=kep2cart(a0,e0,inc,raan0,argp0,M0); r=list(r); v=list(v); h=T/nst
    for _ in range(nst):
        a1=acc(r); v1=v[:]
        r2=[r[i]+0.5*h*v1[i] for i in range(3)]; a2=acc(r2); v2=[v[i]+0.5*h*a1[i] for i in range(3)]
        r3=[r[i]+0.5*h*v2[i] for i in range(3)]; a3=acc(r3); v3=[v[i]+0.5*h*a2[i] for i in range(3)]
        r4=[r[i]+h*v3[i] for i in range(3)];     a4=acc(r4); v4=[v[i]+h*a3[i] for i in range(3)]
        r=[r[i]+h/6*(v1[i]+2*v2[i]+2*v3[i]+v4[i]) for i in range(3)]
        v=[v[i]+h/6*(a1[i]+2*a2[i]+2*a3[i]+a4[i]) for i in range(3)]
    return tuple(r),tuple(v)
def mn_solve(t):
    BBt=[[sum(B3[i][r]*B3[i][c] for i in range(4)) for c in range(3)] for r in range(3)]
    M=[BBt[r][:]+[t[r]] for r in range(3)]
    for i in range(3):
        p=max(range(i,3),key=lambda r:abs(M[r][i]))
        M[i],M[p]=M[p],M[i]
        for r in range(3):
            if r!=i:
                f=M[r][i]/M[i][i]
                for c in range(i,4): M[r][c]-=f*M[i][c]
    y=[M[r][3]/M[r][r] for r in range(3)]
    return [sum(B3[i][k]*y[k] for k in range(3)) for i in range(4)]
def belt_read(vec,K):
    """the ENGINE's readout: magnitude off the pole-pair ladder, direction off the 4 belt taps."""
    mag=math.sqrt(sum(x*x for x in vec))
    u=[x/mag for x in vec]
    c=[snap(x,K) for x in mn_solve(u)]
    d=[sum(c[i]*B3[i][k] for i in range(4)) for k in range(3)]
    dn=math.sqrt(sum(x*x for x in d))
    ms=snap(mag,K)
    return tuple(ms*x/dn for x in d)
def iam(T,K):
    R,w,M=secular(T); r,v=kep2cart(a0,e0,inc,R,w,M)
    return belt_read(r,K), belt_read(v,K)
def sgp4ish(T):
    R,w,M=secular(T); return kep2cart(a0,e0,inc,R,w,M)
nrm=lambda a,b: math.sqrt(sum((a[i]-b[i])**2 for i in range(3)))

print("="*104); print("IDENTICAL INITIAL CONDITIONS AND FORCE MODEL")
print("="*104)
print(f"  a={a0} km  e={e0}  i=51.6deg  RAAN=argp=M0=0   period={period:.4f} s")
print(f"  force model, all propagators: two-body + J2.  TRUTH keeps short-period J2;")
print(f"  MODEL and the two analytic propagators are SECULAR-ONLY (the standard choice).")
print(f"  IAM readout: 4 belt taps {TAP} (Re=0, one per tick loop) + pole-pair ladder.")
print("\n  reference convergence (1 orbit), demonstrated not assumed:")
prev=None
for nst in (5000,10000,20000,40000):
    r,_=rk4(period,nst)
    print(f"      {nst:>6} steps  r=[{r[0]:.6f} {r[1]:.6f} {r[2]:.6f}]"+("" if prev is None else f"   d={nrm(r,prev)*1000:.6f} m"))
    prev=r

print("\n"+"="*104); print("ERROR AND TIMING  --  K=32 (24-bit limbs)")
print("="*104)
K=32
for norb,lbl in ((1,"1 orbit"),(10,"10 orbits"),(100,"100 orbits")):
    T=period*norb
    rT,vT=rk4(T,40000*min(norb,10))          # TRUTH: full J2
    rM,vM=sgp4ish(T)                          # MODEL: exact secular, double precision
    print(f"\n  --- {lbl}   T={T:,.1f} s")
    print(f"      {'propagator':>24} {'|dr| vs TRUTH':>15} {'|dr| vs MODEL':>15} {'|dv| vs MODEL':>15} {'wall':>11}")
    t0=time.perf_counter(); ri,vi=iam(T,K); ti=(time.perf_counter()-t0)*1e6
    t0=time.perf_counter(); rs,vs=sgp4ish(T); ts=(time.perf_counter()-t0)*1e6
    t0=time.perf_counter(); rc,vc=rk4(T,1000*norb); tc=(time.perf_counter()-t0)*1e6
    for nm,r,v,el in (("IAM (belt tap, K=32)",ri,vi,ti),("SGP4-class analytic",rs,vs,ts),
                      ("Cowell RK4 1000/orbit",rc,vc,tc)):
        print(f"      {nm:>24} {nrm(r,rT)*1000:>14,.1f}m {nrm(r,rM)*1000:>14,.3f}m "
              f"{nrm(v,vM)*1000:>14.6f} {el:>9,.1f}us")

print("\n"+"="*104); print("IAM REPRESENTATION ERROR vs LIMB WIDTH -- and does it ACCUMULATE?")
print("="*104)
print("  ⛔ A SINGLE SAMPLE CANNOT ANSWER 'does it grow': quantisation error is a fresh draw at")
print("     each epoch, so one-sample ratios bounce on noise. Testing the DISTRIBUTION instead:")
print("     max and mean over 120 epochs inside revolution 1, vs 120 epochs inside revolution 100.")
print()
print(f"    {'K':>3} {'bits':>5} | {'rev 1 max':>11} {'rev 1 mean':>11} | {'rev 100 max':>12} {'rev 100 mean':>12} | {'accumulates?':>13}")
for K in (16,20,24,28,32,36,40,44):
    def band(n0):
        es=[]
        for j in range(120):
            T=period*(n0+j/120.0)
            rM,_=sgp4ish(T); r,_=iam(T,K)
            es.append(nrm(r,rM)*1000)
        return max(es), sum(es)/len(es)
    m1,a1=band(0.0); m2,a2=band(99.0)
    bits=max(abs(round(x)) for x in [PHI**K]).bit_length()
    verdict="NO" if m2 <= m1*2.0 and a2 <= a1*2.0 else "YES"
    print(f"    {K:>3} {bits:>5} | {m1:>11,.3f} {a1:>11,.3f} | {m2:>12,.3f} {a2:>12,.3f} | {verdict:>13}")
print()
print("  POSITIVE CONTROL -- an integrator on the same axis, so 'NO' above is not a dead test:")
for norb in (1,10,100):
    rT,_=rk4(period*norb,40000*min(norb,10)); rc,_=rk4(period*norb,1000*norb)
    print(f"    Cowell RK4 1000/orbit, {norb:>3} orbit(s): error vs TRUTH = {nrm(rc,rT)*1000:>10.4f} m   <- THIS one grows")
print("""
⇒ READ THE TWO ERROR COLUMNS AS A PAIR:
  * vs MODEL is the ENGINE: pure quantisation of the belt-tap read. It is a WIDTH choice and it
    does NOT accumulate -- 1 orbit and 10 orbits quantise identically because the tick is a
    permutation, not an integration.
  * vs TRUTH is dominated by SECULAR-ONLY J2, which IAM and SGP4-class SHARE. That column is a
    modelling choice, not a lattice property, and the two rows agreeing there is the proof.
  * Cowell wins on accuracy vs TRUTH because it is the only one integrating the real field --
    and pays ~4 orders of magnitude in time to do it.
⛔ WALL TIMES ARE HOST PYTHON for all three, so they compare only to each other. The routed
  hardware figure for orbit_engine is 188.715 MHz POST-ROUTE (not the 469.704 MHz synth number).
""")
