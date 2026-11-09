#!/usr/bin/env python3
"""lambert.py -- universal-variable Lambert solver + planetary mean elements.

⛔ THE PLANETARY ELEMENTS ARE EXTERNAL CALIBRATION, typed from published J2000 mean values.
   Same class as MU/J2/RE in F17's consistency layer (M39). They are NOT a measurement of the
   native method, and the ephemeris error they carry is NOT the method's error. Anything that
   depends on them is labelled as such.
⛔ NO NETWORK. No ephemeris library is installed and I did not fetch one.
"""
import math
MU_SUN = 1.32712440018e11          # km^3/s^2
AU     = 1.495978707e8             # km

# a (AU), e, i (deg), RAAN (deg), argp (deg), M0 (deg) at J2000; rates per century omitted.
# Published mean elements -- EXTERNAL, typed, cited as approximate.
PLANETS = {
 "earth": dict(a=1.00000011, e=0.01671022, i=0.00005,  raan=-11.26064, argp=102.94719, M0=100.46435),
 "mars":  dict(a=1.52366231, e=0.09341233, i=1.85061,  raan=49.57854,  argp=336.04084, M0=355.45332),
 "mercury":dict(a=0.38709893,e=0.20563069,i=7.00487, raan=48.33167, argp=77.45645, M0=252.25084),
 "venus": dict(a=0.72333199, e=0.00677323, i=3.39471,  raan=76.68069,  argp=131.53298, M0=181.97973),
 "jupiter":dict(a=5.20336301,e=0.04839266, i=1.30530,  raan=100.55615, argp=14.75385,  M0=34.40438),
 "saturn":dict(a=9.53707032, e=0.05415060, i=2.48446,  raan=113.71504, argp=92.43194,  M0=49.94432),
}
# GM of the perturbing bodies, km^3/s^2 -- EXTERNAL calibration, same class as MU_SUN.
C_LIGHT = 299792.458          # km/s -- published
GM = {"earth":398600.4418, "mars":42828.375214, "venus":324858.592,
      "jupiter":126712764.8, "saturn":37940585.2}

def kep2rv(a_km, e, i, raan, argp, M, mu=MU_SUN):
    E = M
    for _ in range(100):
        E -= (E - e*math.sin(E) - M)/(1 - e*math.cos(E))
    nu = 2*math.atan2(math.sqrt(1+e)*math.sin(E/2), math.sqrt(1-e)*math.cos(E/2))
    p = a_km*(1-e*e); r = p/(1+e*math.cos(nu))
    rp = [r*math.cos(nu), r*math.sin(nu), 0.0]
    vp = [-math.sqrt(mu/p)*math.sin(nu), math.sqrt(mu/p)*(e+math.cos(nu)), 0.0]
    def rot(v):
        cR,sR=math.cos(raan),math.sin(raan); ci,si=math.cos(i),math.sin(i)
        cw,sw=math.cos(argp),math.sin(argp)
        x = (cR*cw - sR*sw*ci)*v[0] + (-cR*sw - sR*cw*ci)*v[1]
        y = (sR*cw + cR*sw*ci)*v[0] + (-sR*sw + cR*cw*ci)*v[1]
        z = (sw*si)*v[0] + (cw*si)*v[1]
        return [x,y,z]
    return rot(rp), rot(vp)

def planet_rv(name, t_days):
    p = PLANETS[name]; a = p["a"]*AU
    n = math.sqrt(MU_SUN/a**3)
    M = math.radians(p["M0"]) + n*t_days*86400.0
    return kep2rv(a, p["e"], math.radians(p["i"]), math.radians(p["raan"]),
                  math.radians(p["argp"]), M)

# ---- universal-variable Lambert (Bate/Vallado form) ----
def _C2(z):
    if z > 1e-6:  return (1-math.cos(math.sqrt(z)))/z
    if z < -1e-6: return (math.cosh(math.sqrt(-z))-1)/(-z)
    return 0.5 - z/24.0 + z*z/720.0
def _C3(z):
    if z > 1e-6:
        s=math.sqrt(z); return (s-math.sin(s))/(s**3)
    if z < -1e-6:
        s=math.sqrt(-z); return (math.sinh(s)-s)/(s**3)
    return 1/6.0 - z/120.0 + z*z/5040.0

def lambert(r1, r2, dt, mu=MU_SUN, prograde=True, tol=1e-10, itmax=200):
    """returns v1, v2 for the transfer from r1 to r2 in time dt (s)."""
    n1=math.sqrt(sum(x*x for x in r1)); n2=math.sqrt(sum(x*x for x in r2))
    cs=sum(a*b for a,b in zip(r1,r2))/(n1*n2)
    cz=r1[0]*r2[1]-r1[1]*r2[0]
    dnu=math.acos(max(-1,min(1,cs)))
    if (cz<0) == prograde: dnu = 2*math.pi - dnu
    A = math.sin(dnu)*math.sqrt(n1*n2/(1-math.cos(dnu)))
    z=0.0; lo,hi=-4*math.pi**2, 4*math.pi**2
    for _ in range(itmax):
        c2,c3=_C2(z),_C3(z)
        y = n1+n2 - A*(1-z*c3)/math.sqrt(c2)
        if A>0 and y<0:
            lo=z; z=0.5*(z+hi); continue
        x = math.sqrt(y/c2)
        t = (x**3*c3 + A*math.sqrt(y))/math.sqrt(mu)
        if abs(t-dt) < tol*max(dt,1.0): break
        if t < dt: lo=z
        else:      hi=z
        z=0.5*(lo+hi)
    c2,c3=_C2(z),_C3(z)
    y = n1+n2 - A*(1-z*c3)/math.sqrt(c2)
    f = 1 - y/n1; g = A*math.sqrt(y/mu); gd = 1 - y/n2
    v1=[(r2[k]-f*r1[k])/g for k in range(3)]
    v2=[(gd*r2[k]-r1[k])/g for k in range(3)]
    return v1,v2,t
