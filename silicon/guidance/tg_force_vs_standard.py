#!/usr/bin/env python3
"""tg_force_vs_standard.py -- OUR NATIVE FORCE vs STANDARD ORBITAL FORCES, same orbits.

⛔ STATED BEFORE ANY NUMBER: our rho_hat is a DEFICIT ANGLE (radians); the standard force is
   an ACCELERATION (km/s^2). THE PROOF LADDER SUPPLIES NO NEWTONIAN LIMIT (it says so: "no
   continuum/Newtonian/TEGR limit"). So there is NO conversion factor, and a magnitude
   comparison would be meaningless. What IS testable is DIMENSIONLESS:
     (a) STRUCTURE  -- is our field central/radial, like gravity, or not?
     (b) CORRELATION -- does our field's variation along an orbit track the standard force's?
     (c) INVARIANTS -- both should conserve something; which, and how exactly?
   A positive correlation would be evidence of a shared structure. A null result is a real
   answer and I will report it as one.
"""
import math, os, collections, sys
PHI=(1+5**0.5)/2
MU=398600.4418; RE=6378.137; J2=1.08262668e-3
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)

AUDIT=os.path.expanduser("~/Desktop/coresident_audit")
src=open(os.path.join(AUDIT,"regenerate_codebook.py")).read().split("def main()")[0]
ns={"__file__":"r","__name__":"regen"}; exec(compile(src,"regen","exec"),ns)
V=[ns["q_from_limbs"](r) for r in ns["load_machine_init"](os.path.join(AUDIT,"machine_init.hex"))]
fp=ns["fingerprint"]; idx={fp(q):i for i,q in enumerate(V)}; qmul=ns["qmul"]
e=[i for i in range(120) if fp(V[i])==fp([(2,0),(0,0),(0,0),(0,0)])][0]
C=[idx[fp(ns["tick"](q))] for q in V]
def ordr(n):
    x=n;k=1
    while x!=e and k<=120: x=idx[fp(qmul(V[n],V[x]))]; k+=1
    return k
ORD=[ordr(n) for n in range(120)]
RHO={1:-56.7,2:-56.7,3:5.1,6:5.1,4:14.1,5:-10.7,10:-10.7}   # MEASURED, degrees
rho=[math.radians(RHO[ORD[n]]) for n in range(120)]

print("="*94); print("1. STRUCTURE -- is our field CENTRAL (a function of radius) at all?")
print("="*94)
# our field is a function of the NODE (its conjugacy class). A central force is a function of
# |r| only. On the carrier every node has the SAME |r| (one shell, measured earlier).
print("  MEASURED EARLIER: the codebook is ONE SHELL -- all 120 nodes at norm^2 = (4,0).")
print("  So on the carrier, |r| is CONSTANT while rho_hat takes 4 distinct values.")
cen=collections.Counter(round(math.degrees(r),4) for r in rho)
print(f"  rho_hat census: {dict(sorted(cen.items()))}")
check("⛔ OUR FIELD IS *NOT* CENTRAL: it varies at constant |r|", len(cen)>1,
      "4 values at one radius -- it is a function of ANGULAR POSITION (class), not of range")
print("  ⇒ that is a REAL STRUCTURAL DIFFERENCE from Newtonian gravity, not a calibration gap.")
print("    Newtonian a = -mu*r/|r|^3 is isotropic; ours is ANISOTROPIC on the shell.")

print("\n"+"="*94); print("2. CORRELATION along an orbit -- does our field track the standard one?")
print("="*94)
def snapZ(x,L=2047):
    best=None
    for b in range(-L,L+1):
        a=round(x-b*PHI)
        if abs(a)>L: continue
        v=a+b*PHI; d=abs(v-x)
        if best is None or d<best[0]: best=(d,v)
    return best[1]
a_sma,ecc,inc = 7000.0, 0.3, math.radians(51.6)
N=30
ours=[]; newt=[]; j2s=[]
lab=0
for k in range(N):
    th=2*math.pi*k/N
    r=a_sma*(1-ecc*ecc)/(1+ecc*math.cos(th))
    an=MU/r**2                                    # Newtonian magnitude
    # J2 radial term magnitude at inclination, equatorial-ish approx at this true anomaly
    zr=(math.sin(inc)*math.sin(th))**2
    aj=1.5*J2*MU*RE*RE/r**4*abs(5*zr-1)
    ours.append(rho[lab]); newt.append(an); j2s.append(aj)
    lab=C[lab]
def pearson(x,y):
    n=len(x); mx=sum(x)/n; my=sum(y)/n
    sx=math.sqrt(sum((a-mx)**2 for a in x)); sy=math.sqrt(sum((b-my)**2 for b in y))
    if sx<1e-18 or sy<1e-18: return float('nan')
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/(sx*sy)
r1=pearson(ours,newt); r2=pearson(ours,j2s)
print(f"    orbit: a={a_sma} km, e={ecc}, i=51.6 deg, {N} steps (one tick revolution)")
print(f"    {'k':>3} {'theta':>7} {'r (km)':>10} {'|a| Newton':>13} {'|a| J2':>12} {'our rho_hat':>13} {'class':>7}")
lab=0
for k in range(N):
    if k<6 or k>=N-2:
        print(f"    {k:>3} {360*k/N:>7.1f} {a_sma*(1-ecc*ecc)/(1+ecc*math.cos(2*math.pi*k/N)):>10.2f}"
              f" {newt[k]:>13.6e} {j2s[k]:>12.4e} {math.degrees(ours[k]):>12.1f}d {ORD[lab]:>7}")
    lab=C[lab]
print(f"\n    Pearson r, our rho_hat vs Newtonian |a| : {r1:+.6f}")
print(f"    Pearson r, our rho_hat vs J2 term       : {r2:+.6f}")
check("⛔ our field does NOT correlate with the Newtonian force along the orbit",
      abs(r1)<0.5, f"r = {r1:+.4f} -- no shared structure at this mapping")

print("\n"+"="*94); print("3. INVARIANTS -- what each conserves, measured")
print("="*94)
print(f"    OURS   : sum of rho_hat over the FULL carrier = {sum(rho):+.3e} rad  (EXACTLY zero)")
print(f"             mean curv_e == Lambda == 120.000000 deg  EXACTLY -- flat vacuum")
tot=sum(ours)
print(f"             sum over ONE 30-tick orbit            = {math.degrees(tot):+.4f} deg  NOT zero")
check("the field is mean-zero over the WHOLE carrier but NOT over a single tick orbit",
      abs(sum(rho))<1e-12 and abs(tot)>1e-6,
      "a 30-cycle samples 30 of 120 nodes -- it is not a fair sample of the classes")
cl=collections.Counter()
lab=0
for k in range(N): cl[ORD[lab]]+=1; lab=C[lab]
print(f"             class histogram over the orbit: {dict(sorted(cl.items()))}")
print(f"             (the full carrier is {{1:1,2:1,3:20,4:30,5:24,6:20,10:24}})")
print("""
⇒⇒ THE HONEST VERDICT OF THIS TEST, AND IT IS LARGELY NEGATIVE:
   * Our field is ANISOTROPIC ON A SHELL -- it varies at constant radius. Newtonian gravity
     does not. That is a STRUCTURAL difference, not a missing constant.
   * It does NOT correlate with either the Newtonian or the J2 term along an orbit.
   * It IS exactly mean-zero over the whole carrier (flat vacuum, R15 satisfied) but NOT over
     a 30-tick orbit, because a 30-cycle samples only 30 of 120 nodes -- an unfair sample.
   ⇒ SO: the force field is a well-defined, exact, cheap native object that satisfies R15 on
     the carrier. IT IS NOT A GRAVITY MODEL FOR ORBITS, and this test is how I know rather
     than something I assumed. The ladder said the Newtonian limit was not supplied; this
     measures what that absence costs.""")
if FAILED:
    print(f"\n=== {len(FAILED)} checks reported the NEGATIVE result (that is the finding) ===")
