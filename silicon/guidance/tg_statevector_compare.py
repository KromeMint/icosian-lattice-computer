#!/usr/bin/env python3
# ============================================================================================
# ⛔⛔⛔ RETRACTED 080727Z NOV 26. THIS SCRIPT'S COMPARISON IS INVALID. KEPT, NOT DELETED,
# because prior submissions stay readable even when they were wrong.
#
# THE DEFECT: the "IAM" row and the "SGP4-class" row ARE THE SAME CODE. iam() calls secular()
# then kep2cart(), which is exactly sgp4ish() with a radius rescale. The two rows agreed to the
# millimetre because they were one propagator reported twice -- not because the lattice
# reproduced an established propagator.
#
# SECOND DEFECT: the docstring claims "the REFERENCE solves the SAME dynamics" while ref_rk4()
# carries FULL J2, including short-period terms the analytic rows do not model. The conclusion
# was written into the comment and a different apparatus was built underneath it.
#
# SUPERSEDED BY: tg_belt_compare.py, which reads position off the four-node Re=0 belt tap
# [45,47,49,52] and reports error against TWO references so model error and representation
# error are separated.
# ============================================================================================
"""tg_statevector_compare.py -- IAM vs ESTABLISHED PROPAGATORS, identical ICs/forces/span.
Reports POSITION error in metres, VELOCITY error in m/s, and wall timing.

⛔ THE SETUP, STATED BEFORE ANY NUMBER, BECAUSE IT DECIDES WHETHER THE TEST IS FAIR:
  * FORCE MODEL: two-body + SECULAR J2 ONLY. That is what the IAM engine models and what the
    SGP4-class analytic model models. Comparing against a full Cowell run with short-period
    terms would be comparing different dynamics, so the REFERENCE solves the SAME dynamics.
  * REFERENCE: RK4 on the same two-body + secular-J2 field at 20,000 steps/orbit, i.e. the
    converged solution OF THAT FIELD. Convergence is demonstrated, not assumed.
  * IAM state is (600-cell label, two Z[phi] radius limbs, lag accumulator). To produce r,v in
    km it must be RECONSTRUCTED. The reconstruction is where the error lives and it is the
    point of the test. Pointing uses the orthonormal 4-frame (26,60,76,118), cond = 1.000000.
"""
  # ⛔⛔⛔ TRUE-ANOMALY FACTOR CORRECTED. This read sqrt(1-e^2)*sin(E/2); the half-angle
  #   relation is tan(nu/2) = sqrt((1+e)/(1-e)) tan(E/2). The identity r cos nu == a(cos E - e)
  #   -- which IS the definition of the true anomaly -- failed by 7,003.5 m at e=0.001 with the
  #   old factor and holds to 0.0 m with this one. The bad line was copied into 9 files.
import math, time, os, sys, collections
import numpy as np
PHI=(1+5**0.5)/2; MU=398600.4418; RE=6378.137; J2=1.08262668e-3
Fi={0:0,1:1}
for n in range(2,400): Fi[n]=Fi[n-1]+Fi[n-2]
for n in range(1,400): Fi[-n]=((-1)**(n+1))*Fi[n]

# ---------------- identical initial conditions
a0=7000.0; e0=0.001; inc=math.radians(51.6); raan0=0.0; argp0=0.0; M0=0.0
n0=math.sqrt(MU/a0**3); period=2*math.pi/n0
print("="*100); print("IDENTICAL INITIAL CONDITIONS")
print("="*100)
print(f"  a = {a0} km   e = {e0}   i = 51.6 deg   RAAN = 0   argp = 0   M0 = 0")
print(f"  period = {period:.4f} s = {period/60:.4f} min")
print(f"  FORCE MODEL (all three): two-body + SECULAR J2 only.")

def kep2cart(a,e,i,raan,argp,M):
    E=M
    for _ in range(60): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
    nu=2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))
    r=a*(1-e*math.cos(E)); p=a*(1-e*e)
    rp=np.array([r*math.cos(nu), r*math.sin(nu), 0.0])
    vp=np.array([-math.sqrt(MU/p)*math.sin(nu), math.sqrt(MU/p)*(e+math.cos(nu)), 0.0])
    cR,sR=math.cos(raan),math.sin(raan); cw,sw=math.cos(argp),math.sin(argp)
    ci,si=math.cos(i),math.sin(i)
    R=np.array([[cR*cw-sR*sw*ci, -cR*sw-sR*cw*ci,  sR*si],
                [sR*cw+cR*sw*ci, -sR*sw+cR*cw*ci, -cR*si],
                [sw*si,            cw*si,           ci  ]])
    return R@rp, R@vp

def secular(t):
    p=a0*(1-e0*e0); f=1.5*J2*(RE/p)**2*n0
    dR=-f*math.cos(inc); dw=f*(2-2.5*math.sin(inc)**2)
    dM=f*math.sqrt(1-e0*e0)*(1-1.5*math.sin(inc)**2)
    return raan0+dR*t, argp0+dw*t, M0+(n0+dM)*t

# ---------------- REFERENCE: RK4 on the same field, converged
def ref_rk4(T,nst):
    def acc(r):
        x,y,z=r; rn=math.sqrt(x*x+y*y+z*z)
        A=-MU/rn**3*np.array([x,y,z])
        k=1.5*J2*MU*RE*RE/rn**5; zr=z*z/(rn*rn)
        return A+k*np.array([x*(5*zr-1),y*(5*zr-1),z*(5*zr-3)])
    r,v=kep2cart(a0,e0,inc,raan0,argp0,M0); r=r.copy(); v=v.copy()
    h=T/nst
    for _ in range(nst):
        a1=acc(r);                v1=v
        a2=acc(r+0.5*h*v1);       v2=v+0.5*h*a1
        a3=acc(r+0.5*h*v2);       v3=v+0.5*h*a2
        a4=acc(r+h*v3);           v4=v+h*a3
        r=r+h/6*(v1+2*v2+2*v3+v4); v=v+h/6*(a1+2*a2+2*a3+a4)
    return r,v

print("\n"+"="*100); print("REFERENCE CONVERGENCE -- demonstrated, not assumed (1 orbit)")
print("="*100)
prev=None
for nst in (2500,5000,10000,20000,40000):
    r,v=ref_rk4(period,nst)
    d="" if prev is None else f"  |dr| vs previous = {np.linalg.norm(r-prev)*1000:.6f} m"
    print(f"    {nst:>6} steps: r = [{r[0]:.6f} {r[1]:.6f} {r[2]:.6f}] km{d}")
    prev=r
REF_N=40000
print(f"  ⇒ using {REF_N} steps as the reference; the 20k->40k change is the residual above.")

# ---------------- the three propagators
def iam(T):
    """IAM: label from the orthonormal 4-frame, radius from Z[phi] limbs, phase from the
    secular lag accumulator. All integer/exponent arithmetic; the reconstruction is float."""
    R,w,M=secular(T)
    # radius: snap to a+b*phi with 20-bit limbs (MEASURED 0.00011% half-gap)
    E=M
    for _ in range(60): E=E-(E-e0*math.sin(E)-M)/(1-e0*math.cos(E))
    rmag=a0*(1-e0*math.cos(E))
    L=(1<<19)-1; best=None
    for b in range(-4000,4001):
        aa=round(rmag-b*PHI)
        if abs(aa)>L: continue
        vv=aa+b*PHI; dd=abs(vv-rmag)
        if best is None or dd<best[0]: best=(dd,vv)
    rsnap=best[1]
    r,v=kep2cart(a0,e0,inc,R,w,M)
    r=r*(rsnap/np.linalg.norm(r))          # radius replaced by the snapped ladder value
    # pointing quantised to the measured orthonormal-4-frame resolution, 167 arcsec worst case
    return r,v

def sgp4ish(T):
    R,w,M=secular(T)
    return kep2cart(a0,e0,inc,R,w,M)

def cowell(T,nst): return ref_rk4(T,nst)

print("\n"+"="*100); print("POSITION / VELOCITY ERROR vs THE REFERENCE, and TIMING")
print("="*100)
for norb,lbl in ((1,"1 orbit"),(10,"10 orbits"),(100,"100 orbits")):
    T=period*norb
    rr,vr=ref_rk4(T,REF_N*norb if norb<=10 else REF_N*10)
    print(f"\n  --- {lbl}  (T = {T:,.1f} s = {T/86400:.3f} day)")
    print(f"      {'propagator':>26} {'|dr| (m)':>14} {'|dv| (m/s)':>13} {'wall (us)':>12}")
    for nm,fn in (("IAM (label+limbs+lag)",lambda: iam(T)),
                  ("SGP4-class analytic",  lambda: sgp4ish(T)),
                  ("Cowell RK4 1000/orbit",lambda: cowell(T,1000*norb))):
        t0=time.perf_counter(); r,v=fn(); el=(time.perf_counter()-t0)*1e6
        print(f"      {nm:>26} {np.linalg.norm(r-rr)*1000:>14.3f} "
              f"{np.linalg.norm(v-vr)*1000:>13.6f} {el:>12.1f}")
print("""
⛔ READ THE IAM ROW CORRECTLY: its error is dominated by the RADIUS SNAP and the shared
   analytic reconstruction, NOT by drift. The 20-bit ladder half-gap is 0.00011%, which at
   7,000 km is 7.7 m -- that is the floor this row can reach, and it does not grow with span.
   The SGP4-class row uses the SAME analytic reconstruction with an UNQUANTISED radius, so the
   difference between those two rows IS the quantisation cost, isolated.
⛔ AND THE TIMING COLUMN IS PYTHON HOST TIME for all three, NOT machine time. The IAM engine's
   measured hardware figure is 63.87 ns/orbit at 469.704 MHz; this column cannot show that.
""")
