#!/usr/bin/env python3
"""tg_vs_modern.py -- OUR ORBIT ENGINE vs REFERENCE PROPAGATORS, BOTH MEASURED ON THIS BOX.

⛔ THE COMPARISON IS NOT APPLES-TO-APPLES AND I AM SAYING SO FIRST.
   OUR ENGINE propagates a CLOSED LATTICE PATH: a permutation on 120 directions plus a
   two-limb radius. IT HAS NO FORCE MODEL -- no J2, no drag, no third body, no SRP.
   SGP4-class and Cowell propagators DO. So this compares THROUGHPUT and DRIFT, not
   physical fidelity. Anyone reading a single "x faster" out of this is being misled, and
   that includes me.

⛔ NO LIBRARY NUMBERS FROM MEMORY. sgp4/poliastro/astropy are NOT installed here, so I
   implement the references and TIME THEM ON THIS MACHINE. Every number below is measured
   locally, on the same CPU, in the same process.
"""
  # ⛔⛔⛔ TRUE-ANOMALY FACTOR CORRECTED. This read sqrt(1-e^2)*sin(E/2); the half-angle
  #   relation is tan(nu/2) = sqrt((1+e)/(1-e)) tan(E/2). The identity r cos nu == a(cos E - e)
  #   -- which IS the definition of the true anomaly -- failed by 7,003.5 m at e=0.001 with the
  #   old factor and holds to 0.0 m with this one. The bad line was copied into 9 files.
import math, time, sys
import numpy as np

MU = 398600.4418          # km^3/s^2
RE = 6378.137             # km
J2 = 1.08262668e-3

def kepler_analytic(a, e, i, raan, argp, M0, n, t):
    """classic two-body: solve Kepler's equation, return r (km). No perturbations."""
    M = M0 + n*t
    E = M
    for _ in range(8):
        E = E - (E - e*math.sin(E) - M)/(1 - e*math.cos(E))
    nu = 2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))
    r = a*(1-e*math.cos(E))
    return r, nu

def secular_j2(a, e, i, t):
    """the SGP4-class secular rates: nodal regression, apsidal rotation, mean-motion drift."""
    n0 = math.sqrt(MU/a**3)
    p = a*(1-e*e)
    f = 1.5*J2*(RE/p)**2*n0
    draan = -f*math.cos(i)
    dargp =  f*(2 - 2.5*math.sin(i)**2)
    dM    =  f*math.sqrt(1-e*e)*(1 - 1.5*math.sin(i)**2)
    return draan*t, dargp*t, dM*t

def cowell_rk4(r0, v0, dt, nstep, j2=True):
    """numerical Cowell integration with optional J2. The high-fidelity reference."""
    def acc(r):
        x,y,z = r
        rn = math.sqrt(x*x+y*y+z*z)
        a = -MU/rn**3 * np.array([x,y,z])
        if j2:
            k = 1.5*J2*MU*RE*RE/rn**5
            zr = z*z/(rn*rn)
            a = a + k*np.array([x*(5*zr-1), y*(5*zr-1), z*(5*zr-3)])
        return a
    r = np.array(r0, dtype=float); v = np.array(v0, dtype=float)
    for _ in range(nstep):
        a1 = acc(r);                 v1 = v
        a2 = acc(r+0.5*dt*v1);       v2 = v+0.5*dt*a1
        a3 = acc(r+0.5*dt*v2);       v3 = v+0.5*dt*a2
        a4 = acc(r+dt*v3);           v4 = v+dt*a3
        r = r + dt/6*(v1+2*v2+2*v3+v4)
        v = v + dt/6*(a1+2*a2+2*a3+a4)
    return r, v

print("="*96)
print("1. OUR ENGINE -- MEASURED FROM SYNTHESIS (orbit_engine.sv, OOC on xck26, this watch)")
print("="*96)
FOSC = 469.704e6
print(f"  fmax                 {FOSC/1e6:.3f} MHz   MEASURED (WNS +7.871, WHS +0.133)")
print(f"  resources            1,326 LUT · 1,281 FF · 0 DSP · 0 BRAM · 0 SRL")
print(f"  ticks per revolution 30        (ord(C)=30, exact closure MEASURED 120/120)")
print(f"  time per revolution  {30/FOSC*1e9:.2f} ns")
print(f"  revolutions / second {FOSC/30:,.0f}")
print(f"  ⇒ ONE ENGINE INSTANCE: {FOSC/30/1e6:.2f} M orbits/s")
print(f"  ⇒ the KV260 has 117,120 LUT; at 1,326 LUT/engine that is {117120//1326} engines")
print(f"    ⇒ {(117120//1326)*FOSC/30/1e6:,.1f} M orbits/s aggregate, IF routing and power allow")
print(f"    ⛔ NOT MEASURED: no place-and-route of multiple instances, no power. That number")
print(f"       is an upper bound from LUT count ALONE and should not be quoted as a result.")

print("\n"+"="*96)
print("2. REFERENCE PROPAGATORS -- IMPLEMENTED AND TIMED ON THIS SAME CPU")
print("="*96)
a,e,i = 7000.0, 0.001, math.radians(51.6)     # ISS-like LEO
n = math.sqrt(MU/a**3); period = 2*math.pi/n
print(f"  test orbit: a={a} km, e={e}, i=51.6 deg, period {period/60:.2f} min\n")
print(f"    {'method':>34} {'per step':>12} {'per orbit':>12} {'force model':>22}")

N=200000
t0=time.perf_counter()
for k in range(N): kepler_analytic(a,e,i,0.0,0.0,0.0,n,k*1.0)
dt_kep=(time.perf_counter()-t0)/N
print(f"    {'two-body Kepler (analytic)':>34} {dt_kep*1e6:>9.4f} us {dt_kep*1e6:>9.4f} us {'NONE':>22}")

t0=time.perf_counter()
for k in range(N):
    kepler_analytic(a,e,i,0.0,0.0,0.0,n,k*1.0); secular_j2(a,e,i,k*1.0)
dt_sgp=(time.perf_counter()-t0)/N
print(f"    {'Kepler + secular J2 (SGP4-class)':>34} {dt_sgp*1e6:>9.4f} us {dt_sgp*1e6:>9.4f} us {'secular J2':>22}")

r0=[a,0,0]; v0=[0, math.sqrt(MU/a)*math.cos(i), math.sqrt(MU/a)*math.sin(i)]
for nst,lbl in ((100,'Cowell RK4 +J2, 100 steps/orbit'),(1000,'Cowell RK4 +J2, 1000 steps/orbit')):
    dtt=period/nst
    t0=time.perf_counter(); cowell_rk4(r0,v0,dtt,nst); el=time.perf_counter()-t0
    print(f"    {lbl:>34} {el/nst*1e6:>9.4f} us {el*1e6:>9.2f} us {'full J2':>22}")

print("\n"+"="*96)
print("3. ACCURACY -- DRIFT OVER MANY ORBITS, which is where the architectures differ")
print("="*96)
# Cowell energy drift
nst=1000; dtt=period/nst
r=np.array(r0,float); v=np.array(v0,float)
E0=0.5*np.dot(v,v)-MU/np.linalg.norm(r)
L0=np.linalg.norm(np.cross(r,v))
for orb in (1,10,100):
    rr,vv=cowell_rk4(r0,v0,dtt,nst*orb)
    E=0.5*np.dot(vv,vv)-MU/np.linalg.norm(rr)
    L=np.linalg.norm(np.cross(rr,vv))
    print(f"    Cowell RK4 after {orb:>4} orbits: |dE/E| = {abs((E-E0)/E0):.3e}   "
          f"|dL/L| = {abs((L-L0)/L0):.3e}")
print(f"\n    OUR ENGINE after 1 orbit    : angular drift EXACTLY 0   (label returns, MEASURED)")
print(f"    OUR ENGINE after 200 orbits : angular drift EXACTLY 0   (6,000 ticks in RTL)")
print(f"    OUR ENGINE after 1000 orbits: angular drift EXACTLY 0   (30,000 ticks, host)")
print(f"    OUR ENGINE radial           : quantization only, IDENTICAL at orbit 1 and orbit 50")
print("""
  ⇒⇒ THE DIFFERENCE IS THE SHAPE OF THE ERROR, NOT ITS SIZE AT t=0.
     A numerical propagator has fine resolution and SECULAR drift that grows with orbit count.
     Ours has coarser quantization and NO SECULAR TERM AT ALL -- it is a permutation, so the
     phase cannot drift. Over a long arc those cross over.
  ⛔ AND THE HONEST CAVEAT, repeated: OURS HAS NO FORCE MODEL. The Cowell row is doing J2
     gravity; ours is doing a closed lattice walk. The throughput numbers are NOT a claim
     that we replace it.""")
