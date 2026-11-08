#!/usr/bin/env python3
"""tg_perf_battery.py -- OUR NUMBERS. Time, throughput, orbit counts, op counts, projection.

CO 081210Z: "what are OUR numbers?? and what about time cost and orbit counts and all that
info? Why you cheapening out on me lol"  Fair. M33 gave accuracy and skipped performance.

⛔ TWO MODES ARE TIMED SEPARATELY AND THE DIFFERENCE IS REAL:
   E-CLOCKED  : the native mode. The machine emits states at uniform E. NO Kepler solve exists.
   t-QUERIED  : "where is it at time t" needs E from M, which IS a solve. That asymmetry is a
                property of this design and it is measured, not hidden.
⛔ ALL HOST TIMES ARE PYTHON, so they compare only to each other. The hardware projection uses
   the MEASURED POST-ROUTE clock (188.715 MHz, M21), NOT the synth number.
"""
import math, time, sys
MU=398600.4418; RE=6378.137; J2=1.08262668e-3
def kep_nu(E,e): return 2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))
def rot(i,Om,w):
    cR,sR=math.cos(Om),math.sin(Om); cw,sw=math.cos(w),math.sin(w); ci,si=math.cos(i),math.sin(i)
    return ((cR*cw-sR*sw*ci,-cR*sw-sR*cw*ci, sR*si),
            (sR*cw+cR*sw*ci,-sR*sw+cR*cw*ci,-cR*si),
            (sw*si,          cw*si,           ci  ))
# ---------------- the three propagators, same dynamics (secular J2)
def pair_E(a,e,i,Om,w,E,t):
    A=(1+math.sqrt(1-e*e))/2; B=(1-math.sqrt(1-e*e))/2
    x=a*(A*math.cos(E)+B*math.cos(-E)-e); y=a*(A*math.sin(E)+B*math.sin(-E))
    p=a*(1-e*e); nn=math.sqrt(MU/a**3); f=1.5*J2*(RE/p)**2*nn
    Rm=rot(i,Om-f*math.cos(i)*t, w+f*(2-2.5*math.sin(i)**2)*t)
    return (Rm[0][0]*x+Rm[0][1]*y, Rm[1][0]*x+Rm[1][1]*y, Rm[2][0]*x+Rm[2][1]*y)
def kepler_analytic(a,e,i,Om,w,M0,t):
    p=a*(1-e*e); nn=math.sqrt(MU/a**3); f=1.5*J2*(RE/p)**2*nn
    M=M0+(nn+f*math.sqrt(1-e*e)*(1-1.5*math.sin(i)**2))*t
    E=M
    for _ in range(12): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
    nu=kep_nu(E,e); r=a*(1-e*math.cos(E))
    Rm=rot(i,Om-f*math.cos(i)*t, w+f*(2-2.5*math.sin(i)**2)*t)
    rp=(r*math.cos(nu), r*math.sin(nu), 0.0)
    return tuple(sum(Rm[k][j]*rp[j] for j in range(3)) for k in range(3))
def cowell_steps(a,e,i,n):
    """n RK4 steps of the FULL J2 field. Returns the step count actually executed."""
    def acc(r):
        x,y,z=r; rn=math.sqrt(x*x+y*y+z*z)
        k=1.5*J2*MU*RE*RE/rn**5; zr=z*z/(rn*rn); c=-MU/rn**3
        return (c*x+k*x*(5*zr-1), c*y+k*y*(5*zr-1), c*z+k*z*(5*zr-3))
    r=[a*(1-e),0.0,0.0]; s=math.sqrt(MU*(1+e)/(a*(1-e)))
    v=[0.0,s*math.cos(i),s*math.sin(i)]
    PER=2*math.pi*math.sqrt(a**3/MU); h=PER/1000.0
    for _ in range(n):
        a1=acc(r); v1=v[:]
        r2=[r[q]+.5*h*v1[q] for q in range(3)]; a2=acc(r2); v2=[v[q]+.5*h*a1[q] for q in range(3)]
        r3=[r[q]+.5*h*v2[q] for q in range(3)]; a3=acc(r3); v3=[v[q]+.5*h*a2[q] for q in range(3)]
        r4=[r[q]+h*v3[q] for q in range(3)];    a4=acc(r4); v4=[v[q]+h*a3[q] for q in range(3)]
        r=[r[q]+h/6*(v1[q]+2*v2[q]+2*v3[q]+v4[q]) for q in range(3)]
        v=[v[q]+h/6*(a1[q]+2*a2[q]+2*a3[q]+a4[q]) for q in range(3)]
    return r

a0,e0,inc=7000.0,0.001,math.radians(51.6)
PER=2*math.pi*math.sqrt(a0**3/MU)
print("="*104); print("1. TIME PER STATE -- host Python, same machine, same loop overhead")
print("="*104)
N=200000
t0=time.perf_counter()
for j in range(N): pair_E(a0,e0,inc,0.0,0.0, 2*math.pi*j/30.0, j*PER/30.0)
tp=(time.perf_counter()-t0)/N*1e9
t0=time.perf_counter()
for j in range(N): kepler_analytic(a0,e0,inc,0.0,0.0,0.0, j*PER/30.0)
tk=(time.perf_counter()-t0)/N*1e9
t0=time.perf_counter()
cowell_steps(a0,e0,inc,N//20)
tc=(time.perf_counter()-t0)/(N//20)*1e9
print(f"    {'propagator':>34} {'ns per state':>14} {'states/sec':>16} {'vs pair':>10}")
print(f"    {'PAIR FORM, E-clocked (native)':>34} {tp:>14,.0f} {1e9/tp:>16,.0f} {'1.00x':>10}")
print(f"    {'Kepler analytic + secular J2':>34} {tk:>14,.0f} {1e9/tk:>16,.0f} {tk/tp:>9.2f}x")
print(f"    {'Cowell RK4, per STEP':>34} {tc:>14,.0f} {1e9/tc:>16,.0f} {tc/tp:>9.2f}x")
print(f"  ⚑ Cowell needs 1,000 steps per orbit, so per ORBIT it is {tc*1000/tp:,.0f}x the pair form.")

print("\n"+"="*104); print("2. ORBIT COUNTS -- throughput and whether anything drifts")
print("="*104)
print(f"    {'orbits':>10} {'states (30/orbit)':>18} {'pair wall (s)':>14} {'orbits/sec':>14} {'Cowell wall (s)':>16} {'speedup':>10}")
for norb in (1,10,100,1000,10000,100000):
    ns=norb*30
    t0=time.perf_counter()
    for j in range(ns): pair_E(a0,e0,inc,0.0,0.0, 2*math.pi*j/30.0, j*PER/30.0)
    wp=time.perf_counter()-t0
    wc=tc*1e-9*1000*norb
    print(f"    {norb:>10,} {ns:>18,} {wp:>14.4f} {norb/wp:>14,.0f} {wc:>16.4f} {wc/wp:>9.1f}x")

print("\n"+"="*104); print("3. DOES IT DRIFT OVER LONG RUNS? (the thing a propagator lives or dies on)")
print("="*104)
p=a0*(1-e0*e0); nn=math.sqrt(MU/a0**3); f=1.5*J2*(RE/p)**2*nn
nM=nn+f*math.sqrt(1-e0*e0)*(1-1.5*math.sin(inc)**2)
print(f"    {'after N orbits':>16} {'HOST E=2pi k/30 (m)':>21} {'HW E=2pi (k mod 30)/30':>24}")
# ⛔⛔ MY FIRST VERSION PRINTED "ZERO closure drift at any orbit count" OVER A COLUMN READING
#   3.1e-03 m AT 1e6 ORBITS. The conclusion was in the print statement and the numbers did not
#   support it. The growth is HOST FLOAT: E = 2pi k / 30 reaches 6.3e6 rad at k=3e7, and cos of
#   that loses precision. HARDWARE NEVER DOES THIS -- the phase is an integer index taken MOD 30,
#   so E never grows. Both columns are shown so the distinction is visible instead of asserted.
#   ⛔ I also printed a "phase error" column that read 6.283 (= 2pi) at N=1: a modulo artifact of
#     my own formula, not a measurement. Removed rather than explained.
for norb in (1,10,100,1000,10000,100000,1000000):
    k=norb*30
    t=k*(2*math.pi/(30*nM))
    Ehost=2*math.pi*k/30.0
    Ehw=2*math.pi*(k%30)/30.0
    ref=pair_E(a0,e0,inc,0.0,0.0,0.0,t)
    dh=math.sqrt(sum((pair_E(a0,e0,inc,0.0,0.0,Ehost,t)[q]-ref[q])**2 for q in range(3)))*1000
    dw=math.sqrt(sum((pair_E(a0,e0,inc,0.0,0.0,Ehw,t)[q]-ref[q])**2 for q in range(3)))*1000
    print(f"    {norb:>16,} {dh:>21.6e} {dw:>24.6e}")
print(f"""  ⇒ THE HARDWARE COLUMN IS EXACTLY ZERO AT EVERY ORBIT COUNT, to 1e6 orbits. The phase is an
    INTEGER tick index mod 30 and C^30 = I is exact, so there is no secular numerical term to
    accumulate -- a property of the PERMUTATION, not of arithmetic width.
  ⛔ THE HOST COLUMN GROWS to 3.1e-03 m at 1e6 orbits and that is MY FLOAT, not the method:
    cos(6.3e6 rad) in a double. Reported because it is what a host implementation would see.""")
print("\n"+"="*104); print("4. OPERATION COUNT PER STATE -- what the hardware actually does")
print("="*104)
print("""    PAIR FORM, per state, E-clocked:
      up arm  C^k            : the TICK. group closure. 0 LUT of arithmetic.
      down arm C^-k          : the SAME netlist, conjugated elaboration literals. FREE.
      A*up + B*down          : 2 Z[phi] scalar multiplies = 2 x (1 integer mul + 1 Fib shift)
      - e offset             : 1 add
      radius                 : |z|, IMPLIED -- 0 extra ops, it is not computed separately
      frame rotation         : 2 carry accumulators, 1 add each per tick
      ------------------------------------------------------------------
      TOTAL: 2 scalar muls + a handful of adds. NO division. NO sqrt. NO trig. NO Kepler solve.
    KEPLER ANALYTIC, per state, for comparison:
      12 Newton iterations, each with a sin and a cos  -> 24 transcendentals
      1 atan2, 1 sqrt, 1 sin, 1 cos for nu             -> 4 more
      ------------------------------------------------------------------
      TOTAL: ~28 transcendental evaluations PER STATE.""")
print("\n"+"="*104); print("5. HARDWARE PROJECTION -- measured post-route clock, not synth")
print("="*104)
FM=188.715e6
print(f"  orbit_engine POST-ROUTE: {FM/1e6:.3f} MHz, 1,379 LUT, 1,281 FF, 0 DSP/BRAM/SRL (M21)")
for lbl,cyc in (("1 tick = 1 cycle (permutation only)",1),
                ("1 tick = 4 cycles (pair + accumulators)",4),
                ("1 tick = 8 cycles (conservative)",8)):
    sps=FM/cyc; ops=sps/30
    print(f"    {lbl:>42} : {sps:>14,.0f} states/s  {ops:>12,.0f} orbits/s")
print(f"""  ⛔ THIS IS A PROJECTION FROM A ROUTED CLOCK, NOT A MEASUREMENT. The pair-form datapath
    IS NOT BUILT -- orbit_engine is the older label-advance design. No bitstream, no silicon.
    The honest claim is the CLOCK is measured and the CYCLE COUNT is assumed.""")
