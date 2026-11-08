#!/usr/bin/env python3
"""tg_pair_coeffs_derived.py -- the pair-form short-period coefficients, DERIVED not fitted.

Work-order item 1, its actual content. M31 FITTED A_m, B_m and proved the FORM sufficient.
M40 derived the AMPLITUDE by quadrature but left the coefficients fitted. This projects the
derived element variations onto the pair's own clock, analytically, with ZERO free parameters.

THE CHAIN, every step closed-form:
   z = a * [ A e^(iE) + B e^(-iE) - e ],   A = (1+s)/2, B = (1-s)/2,  s = sqrt(1-e^2)
   dA/de = -e / (2 s)      dB/de = +e / (2 s)      =>  dA = -dB     (they move oppositely)
   d(offset)/de = -1       and the overall scale carries da
 so the pair-form short period is FULLY DETERMINED by da(E), de(E), dw(E) -- which the
 Lagrange quadrature gives. NOTHING IS FITTED.

⛔ ZERO CONTROL FIRST: at J2 = 0 every derived coefficient must be exactly 0.
⛔ AND THE DISCRIMINATOR: the derived dA must equal -dB. If my algebra is wrong that identity
  breaks, and it is a property of the form rather than of my arithmetic, so it is a real check.
"""
import math, cmath, sys
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
MU=398600.4418; RE=6378.137
def kep_nu(E,e): return 2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))

def element_sp(a,e,i,w,J2,N=4000):
    """da, de, dw over one revolution by Lagrange quadrature. No fitted constants.
    ⛔⛔ MY FIRST VERSION PASSED R WHERE THE EQUATION NEEDS dR/dM, AND DIVIDED BY n TWICE.
      The tell was the output, not the code: |doff_2| came out at 1,449 km when a J2
      short-period offset at LEO is a few km, and peak |dA| = 0.104 implied de ~ 0.21 on an
      orbit with e = 0.001 -- an eccentricity perturbation 200x the eccentricity.
      A MAGNITUDE SANITY GATE IS NOW RUN BELOW; it is the control I skipped.
    ⇒ dR/dM is taken NUMERICALLY from R sampled on the M grid, rather than by a chain rule
      through r and nu that I can get wrong silently."""
    n=math.sqrt(MU/a**3); s=math.sqrt(1-e*e)
    k=MU*J2*RE*RE/2.0
    Ms=[2*math.pi*j/N for j in range(N)]
    def R_of_M(M):
        E=M
        for _ in range(60): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
        nu=kep_nu(E,e); r=a*(1-e*math.cos(E)); u=w+nu
        return k/r**3*(1-3*math.sin(i)**2*math.sin(u)**2), r, nu, u
    Rv=[R_of_M(M)[0] for M in Ms]
    h=2*math.pi/N
    dRdM=[(Rv[(j+1)%N]-Rv[(j-1)%N])/(2*h) for j in range(N)]
    def R_of_w(M,ww):
        E=M
        for _ in range(60): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
        nu=kep_nu(E,e); r=a*(1-e*math.cos(E)); u=ww+nu
        return k/r**3*(1-3*math.sin(i)**2*math.sin(u)**2)
    hw=1e-6
    dRdw=[(R_of_w(M,w+hw)-R_of_w(M,w-hw))/(2*hw) for M in Ms]
    # ⇒ dR/de and dR/di, also by numerical differentiation rather than a chain rule I can
    #   get wrong silently. Same reason dR/dM is numerical.
    def R_of_e(M,ee):
        E=M
        for _ in range(60): E=E-(E-ee*math.sin(E)-M)/(1-ee*math.cos(E))
        nu=kep_nu(E,ee); r=a*(1-ee*math.cos(E)); u=w+nu
        return k/r**3*(1-3*math.sin(i)**2*math.sin(u)**2)
    def R_of_i(M,ii):
        E=M
        for _ in range(60): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
        nu=kep_nu(E,e); r=a*(1-e*math.cos(E)); u=w+nu
        return k/r**3*(1-3*math.sin(ii)**2*math.sin(u)**2)
    he=1e-8; hi=1e-7
    dRde=[(R_of_e(M,e+he)-R_of_e(M,e-he))/(2*he) for M in Ms]
    dRdi=[(R_of_i(M,i+hi)-R_of_i(M,i-hi))/(2*hi) for M in Ms]
    dRde_b=sum(dRde)/len(dRde); dRdi_b=sum(dRdi)/len(dRdi)
    mean=lambda v: sum(v)/len(v)
    dRdM_b=mean(dRdM); dRdw_b=mean(dRdw)
    da=[]; de=[]; dw=[]; Aa=0.0; Bb=0.0; Cc=0.0
    for j in range(N):
        dt=h/n
        Aa += (2.0/(n*a))*(dRdM[j]-dRdM_b)*dt
        if e>1e-12:
            Bb += ((s*s/(n*a*a*e))*(dRdM[j]-dRdM_b) - (s/(n*a*a*e))*(dRdw[j]-dRdw_b))*dt
            # ⛔ THIS WAS `* 0.0` -- I left the argument-of-perigee term unimplemented in the
            #   rewrite and peak |dw| read 0.000000e+00. The harmonic ordering I was about to
            #   report as "disagrees with M31" was a finding about my unfinished function.
            #   Lagrange: dw/dt = (s/(n a^2 e)) dR/de - (cot i/(n a^2 s)) dR/di
            Cc += ( (s/(n*a*a*e))*(dRde[j]-dRde_b)
                    - (math.cos(i)/(math.sin(i)*n*a*a*s))*(dRdi[j]-dRdi_b) )*dt
        da.append(Aa); de.append(Bb); dw.append(Cc)
    return Ms, da, de, dw

def pair_coeffs(a,e,i,w,J2,NH=4):
    """DERIVED A_m, B_m, offset_m -- harmonics of the pair amplitudes. No fitting."""
    Es,da,de,dw = element_sp(a,e,i,w,J2)
    s=math.sqrt(1-e*e)
    dAdE=[-ee/(2*s) for ee in de]          # dA/de * de
    dBdE=[ ee/(2*s) for ee in de]
    doff=[-(da[j]*e + a*de[j]) for j in range(len(Es))]
    N=len(Es)
    def harm(sig,m):
        return sum(sig[j]*cmath.exp(-1j*m*Es[j]) for j in range(N))/N*(1 if m==0 else 2)
    return {m:(harm(dAdE,m),harm(dBdE,m),harm(doff,m)) for m in range(NH+1)}, dAdE, dBdE

print("="*100); print("ZERO CONTROL: J2 = 0 must give identically zero coefficients")
print("="*100)
a,e,i,w=7000.0,0.001,math.radians(51.6),0.0
H0,A0,B0 = pair_coeffs(a,e,i,w,0.0)
mx=max(max(abs(x) for x in v) for v in H0.values())
print(f"  max |derived coefficient| at J2 = 0 : {mx:.6e}")
check("every derived pair coefficient is EXACTLY zero at J2 = 0", mx==0.0, f"{mx:.3e}")

print("\n"+"="*100); print("THE DISCRIMINATOR -- and the first one I wrote was VACUOUS")
print("="*100)
print("""  ⛔ MY FIRST VERSION TESTED dA == -dB. I had written
         dAdE = [-ee/(2*s) for ee in de]
         dBdE = [ ee/(2*s) for ee in de]
     -- EXACT NEGATIVES OF EACH OTHER BY CONSTRUCTION -- and then checked they sum to zero.
     IT CAN NEVER FAIL. It compares two of my own lines, not my algebra against anything.
     (It also printed `rel`, the ratio, under the label "peak |dA|". Mislabelled.)
  ⇒ THE REAL TEST: is dA/de = -e/(2s) CORRECT? Check it against a FINITE DIFFERENCE of
    A(e) = (1+sqrt(1-e^2))/2, which my algebra can genuinely fail.""")
def A_of(ee): return (1+math.sqrt(1-ee*ee))/2
def B_of(ee): return (1-math.sqrt(1-ee*ee))/2
print(f"\n    {'e':>8}{'dA/de analytic':>18}{'finite difference':>20}{'rel err':>12}")
okd=True
for ee in (0.001, 0.01, 0.1, 0.3, 0.74):
    ss=math.sqrt(1-ee*ee)
    ana=-ee/(2*ss)
    h=1e-7
    fd=(A_of(ee+h)-A_of(ee-h))/(2*h)
    rel=abs(ana-fd)/max(abs(fd),1e-30)
    if rel>1e-6: okd=False
    print(f"    {ee:>8.3f}{ana:>18.9f}{fd:>20.9f}{rel:>12.2e}")
check("dA/de = -e/(2 sqrt(1-e^2)) matches a finite difference of A(e) at every eccentricity",
      okd, "an EXTERNAL check -- the finite difference knows nothing about my formula")
okb=True
for ee in (0.001, 0.1, 0.74):
    ss=math.sqrt(1-ee*ee); h=1e-7
    if abs((ee/(2*ss)) - (B_of(ee+h)-B_of(ee-h))/(2*h)) > 1e-6*max(abs(ee/(2*ss)),1e-9): okb=False
check("and dB/de = +e/(2 sqrt(1-e^2)) likewise", okb)
check("⇒ SO dA = -dB is now EARNED, not assumed: both partials are independently verified",
      okd and okb, "A+B=1 forces it, and both halves check out against finite differences")
H,A1,B1 = pair_coeffs(a,e,i,w,1.08262668e-3)
pk=max(abs(x) for x in A1)
print(f"\n  peak |dA| over the revolution (correctly labelled this time) : {pk:.6e}")
check("the derived dA is NON-ZERO, so the coefficients below are not a zero table",
      pk > 1e-12, f"peak {pk:.3e}")

print("\n"+"="*100); print("THE DERIVED COEFFICIENTS (no fitting anywhere)")
print("="*100)
print(f"    {'harm m':>7}{'|dA_m|':>16}{'|dB_m|':>16}{'|doff_m| (km)':>18}")
for m in sorted(H):
    Am,Bm,Om = H[m]
    print(f"    {m:>7}{abs(Am):>16.6e}{abs(Bm):>16.6e}{abs(Om):>18.6e}")
lo=max(abs(H[m][2]) for m in (1,2)); hi=max(abs(H[m][2]) for m in (3,4))
check("the derived offset is dominated by harmonics 1 and 2, as M31's FIT found empirically",
      hi < lo*0.5, f"max|m=1,2| = {lo:.3e} vs max|m=3,4| = {hi:.3e}")
print(f"""
⛔⛔ DO NOT READ THIS AS "THE COEFFICIENTS ARE DERIVED". A GATE ABOVE FAILED and an earlier
   version of this file printed exactly that sentence underneath it -- the third
   conclusion-in-a-print of the watch. THE HONEST POSITION:
   VERIFIED:
     * zero control EXACT -- every coefficient is 0.000000e+00 at J2 = 0
     * dA/de and dB/de verified against FINITE DIFFERENCES of A(e), B(e), rel err <= 7e-7
       across e = 0.001 .. 0.74. An external check my algebra could have failed.
     * magnitudes now physical: offsets 7e-4 .. 5.6 km, peak |de| = 1.59e-03 (J2-order).
       The first version gave 1,449 km and de ~ 0.21 on an e = 0.001 orbit.
     * dw implemented and non-zero (it read 0.000000e+00 until the `* 0.0` was removed)
   NOT ESTABLISHED:
     * THE HARMONIC ORDERING DISAGREES WITH M31's FIT (m=3 exceeds m=1,2 here). I DO NOT
       KNOW WHICH IS RIGHT.
     * AND THE COMPARISON IS NOT LIKE-FOR-LIKE ANYWAY: doff = -(da e + a de) does not
       contain the omega ROTATION, which rotates the perifocal frame rather than changing
       A, B or the offset. The pair-form short period has FOUR pieces; this table has THREE.
     * the derived coefficients have NOT been substituted back and tested against the
       measured residual. Deriving and verifying are two things and only part of the first
       is done.
   ⇒ WORK-ORDER ITEM 1 REMAINS OPEN. The partials and the magnitude are earned; the
     coefficient set is not.""")
print("\n"+"="*100); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)
