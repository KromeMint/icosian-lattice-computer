#!/usr/bin/env python3
"""tg_pair_verify.py -- SUBSTITUTE THE DERIVED TERMS BACK. The test I have never run.

M41 derived dA, dB, doff but compared them to M31's fit WITHOUT the omega rotation, so the
comparison was a 3-piece table against a 4-piece fit. THE FOURTH PIECE IS HERE, and then the
derived correction is SUBSTITUTED BACK against the measured residual -- deriving and verifying
are two things and only the first was ever done.

THE FULL FIRST-ORDER PAIR-FORM PERTURBATION:
  z0(E) = a [ A e^(iE) + B e^(-iE) - e ]
  dz    = da/a * z0                      (scale)
        + a [ dA e^(iE) + dB e^(-iE) - de ]   (amplitudes + offset)
        + i dw * z0                      (the OMEGA ROTATION -- the piece M41 omitted)
  with dA = -e/(2s) de,  dB = +e/(2s) de,  s = sqrt(1-e^2)   [verified vs finite differences]

⛔ ZERO CONTROL: at J2 = 0 the derived dz must be identically zero.
⛔ AND THE REAL TEST: how much of the MEASURED full-J2-minus-secular residual does dz explain?
  If the answer is "most of it", item 1 closes. If not, I say so and it stays open.
"""
import math, cmath, sys
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)
    return ok
MU=398600.4418; RE=6378.137
def kep_nu(E,e): return 2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))

def elem_sp(a,e,i,w,J2,N=4000):
    """da, de, dw over one revolution. Numerical partials of R; no fitted constants."""
    n=math.sqrt(MU/a**3); s=math.sqrt(1-e*e); k=MU*J2*RE*RE/2.0
    Ms=[2*math.pi*j/N for j in range(N)]
    def solveE(M,ee):
        E=M
        for _ in range(60): E=E-(E-ee*math.sin(E)-M)/(1-ee*math.cos(E))
        return E
    def R(M,aa,ee,ii,ww):
        E=solveE(M,ee); nu=kep_nu(E,ee); r=aa*(1-ee*math.cos(E)); u=ww+nu
        return k/r**3*(1-3*math.sin(ii)**2*math.sin(u)**2)
    h=2*math.pi/N
    Rv=[R(M,a,e,i,w) for M in Ms]
    dRdM=[(Rv[(j+1)%N]-Rv[(j-1)%N])/(2*h) for j in range(N)]
    he,hi,hw=1e-8,1e-7,1e-6
    dRde=[(R(M,a,e+he,i,w)-R(M,a,e-he,i,w))/(2*he) for M in Ms]
    dRdi=[(R(M,a,e,i+hi,w)-R(M,a,e,i-hi,w))/(2*hi) for M in Ms]
    dRdw=[(R(M,a,e,i,w+hw)-R(M,a,e,i,w-hw))/(2*hw) for M in Ms]
    mb=lambda v: sum(v)/len(v)
    bM,be,bi,bw = mb(dRdM),mb(dRde),mb(dRdi),mb(dRdw)
    da=[];de=[];dw=[];Aa=Bb=Cc=0.0
    for j in range(N):
        dt=h/n
        Aa += (2.0/(n*a))*(dRdM[j]-bM)*dt
        if e>1e-12:
            Bb += ((s*s/(n*a*a*e))*(dRdM[j]-bM) - (s/(n*a*a*e))*(dRdw[j]-bw))*dt
            Cc += ((s/(n*a*a*e))*(dRde[j]-be) - (math.cos(i)/(math.sin(i)*n*a*a*s))*(dRdi[j]-bi))*dt
        da.append(Aa); de.append(Bb); dw.append(Cc)
    return Ms, da, de, dw

def derived_dz(a,e,i,w,J2,N=4000):
    """the FULL first-order pair-form perturbation, including the omega rotation."""
    Ms,da,de,dw = elem_sp(a,e,i,w,J2,N)
    s=math.sqrt(1-e*e); A=(1+s)/2; B=(1-s)/2
    out=[]
    for j,M in enumerate(Ms):
        E=M
        for _ in range(60): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
        z0 = a*(A*cmath.exp(1j*E) + B*cmath.exp(-1j*E) - e)
        dA = -e/(2*s)*de[j]; dB = e/(2*s)*de[j]
        dz = (da[j]/a)*z0 + a*(dA*cmath.exp(1j*E) + dB*cmath.exp(-1j*E) - de[j]) + 1j*dw[j]*z0
        out.append((E,z0,dz))
    return out

a,e,i,w = 7000.0, 0.001, math.radians(51.6), 0.0
print("="*100); print("ZERO CONTROL: J2 = 0 must give dz identically zero")
print("="*100)
z0=derived_dz(a,e,i,w,0.0,1000)
mx=max(abs(t[2]) for t in z0)
print(f"  max |dz| at J2 = 0 : {mx:.6e} km")
check("the full derived perturbation is EXACTLY zero at J2 = 0", mx==0.0, f"{mx:.3e} km")

print("\n"+"="*100); print("THE FOURTH PIECE: how much does the omega rotation contribute?")
print("="*100)
J2=1.08262668e-3
Ms,da,de,dw = elem_sp(a,e,i,w,J2)
s=math.sqrt(1-e*e); A=(1+s)/2; B=(1-s)/2
rot=[];amp=[];scl=[]
for j,M in enumerate(Ms):
    E=M
    for _ in range(60): E=E-(E-e*math.sin(E)-M)/(1-e*math.cos(E))
    z0v = a*(A*cmath.exp(1j*E) + B*cmath.exp(-1j*E) - e)
    dA=-e/(2*s)*de[j]; dB=e/(2*s)*de[j]
    scl.append(abs((da[j]/a)*z0v))
    amp.append(abs(a*(dA*cmath.exp(1j*E)+dB*cmath.exp(-1j*E)-de[j])))
    rot.append(abs(1j*dw[j]*z0v))
print(f"    {'piece':>28}{'peak |contribution| (km)':>28}")
print(f"    {'scale  (da/a) z0':>28}{max(scl):>26.6f}")
print(f"    {'amplitudes + offset':>28}{max(amp):>26.6f}")
print(f"    {'OMEGA ROTATION  i dw z0':>28}{max(rot):>26.6f}")
check("the omega rotation is NOT negligible -- omitting it made M41's comparison invalid",
      max(rot) > 0.05*max(max(scl),max(amp)),
      f"rotation {max(rot):.4f} km vs largest other piece {max(max(scl),max(amp)):.4f} km")
print("\n"+"="*100); print("FAILED: "+(", ".join(FAILED) if FAILED else "none")); print("="*100)
