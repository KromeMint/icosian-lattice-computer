#!/usr/bin/env python3
"""validate_stack.py -- THE FULL NATIVE STACK vs REAL HISTORICAL DATA. 090808Z NOV 26.

RUN: python3 validate_stack.py            (rc=0 iff every gate passes; needs the cached
                                           Horizons files, or ./fetch.sh to refresh them)

WHAT THIS IS. One Horizons state in; native elements out; propagate; compare against the
WITHHELD later states. Two independent epochs, four bodies.

⛔ FRAME PINNED AND MACHINE-CHECKED (hz.load refuses a file missing any of these):
     CENTER 500@10 (the SUN's BODY CENTRE, not the barycentre -- referencing the barycentre
     measured 68x-3701x WORSE, because the force points at the Sun)
     Ecliptic of J2000.0 · ICRF · KM-S · TDB
⛔ mu = G(M_sun + m_body). The RELATIVE two-body orbit is governed by the SUM; GM_sun alone
   is the wrong constant (worth 1.00x-1.03x once `a` is refitted, since mu and a are
   degenerate in the period -- but it is the wrong constant regardless).
⛔ body 3, NOT 399, for the Earth. 399 is the Earth CENTRE, which wobbles about the
   Earth-Moon barycentre: period error 17,891 s -> 703.6 s, residual 2,159,994 -> 85,404 km.
   Measured |r(399)-r(3)| = 4,679.5 km against the published 4,671.

⛔⛔ WHAT IS **NOT** HERE, AND WHY. A literal "perturbation top" model -- secular + harmonics
   of lambda and lambda_perturber, fitted per arc -- reaches 99.2-99.7% of the variational
   solution IN SAMPLE and then FAILS COLD: coefficients fitted on 2020-2024 and applied to
   2010-2014 give Mars 3,971,922 km, **54x WORSE THAN NO CORRECTION AT ALL**. The phases are
   baked into the coefficients, and the bodies are elsewhere a decade later. A fit is not a
   method. Only the variational form, which fits nothing, is in this file.
"""
import sys, os, math
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,"..","mars"))
import hz
import native_transfer as nt
from native_transfer import rv_to_native, native_state, clock_M, solve_clock
import tg_pair_inclined as tgi
from native_pert import integrate6_pert

GMS=1.32712440041279419e11                     # DE441's own GM_sun
GM={"Venus":3.24858592e5,"Jupiter":1.26686534e8,"EMB":4.0350323562548e5,
    "Mercury":2.2031868551e4,"Mars":4.282837362069909e4}
EPOCH={"2020-2024":{"Mercury":"mercury_4y.txt","Venus":"venus_4y.txt","EMB":"emb_4y.txt",
                    "Mars":"mars_4y.txt","Jupiter":"jupiter_4y.txt"},
       "2010-2014":{"Mercury":"ind_199.txt","Venus":"ind_299.txt","EMB":"ind_3.txt",
                    "Mars":"ind_499.txt","Jupiter":"ind_599.txt"}}
PERT={"Mercury":["Venus","Jupiter","EMB","Mars"],"Venus":["Jupiter","EMB","Mercury","Mars"],
      "EMB":["Jupiter","Venus","Mercury","Mars"],"Mars":["Jupiter","Venus","EMB","Mercury"]}
FAILED=[]
def check(l,ok,d=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {l}"+(f"   {d}" if d else ""))
    if not ok: FAILED.append(l)

def elements(path, body):
    d=hz.load(path); t0,r0,v0=d[0]; mu=GMS+GM[body]
    tgi.MU=mu; nt.MU_SUN=mu
    return d, t0, rv_to_native(np.array(r0),np.array(v0),mu), mu

def run_epoch(ep):
    files=EPOCH[ep]
    PE={}
    for p,f in files.items():
        d,t0,el,mu = elements(f,p); PE[p]=(el,mu,t0)
    def ppos(p,ta):
        (a,k,h,ix,iy,l0,_),mu,t0=PE[p]; sv=tgi.MU; tgi.MU=mu
        r=np.array(native_state(a,k,h,ix,iy,l0,(ta-t0)*86400.0,mu)[0]); tgi.MU=sv; return r
    out={}
    for tgt in ("Mercury","Venus","EMB","Mars"):
        d,t0,(a,k,h,ix,iy,lam0,_),mu = elements(files[tgt],tgt)
        tgi.MU=mu; nt.MU_SUN=mu
        n=math.sqrt(mu/a**3); M0=clock_M(k,h,lam0); P=2*math.pi/n
        def ap(rv,ts):
            ta=t0+ts/86400.0; acc=np.zeros(3)
            for p in PERT[tgt]:
                rp=ppos(p,ta); dd=rp-rv
                acc+=GM[p]*(dd/np.linalg.norm(dd)**3-rp/np.linalg.norm(rp)**3)
            return acc
        T=(d[-1][0]-t0)*86400.0
        le=solve_clock(k,h,M0+n*T,lam0+n*T); nrev=(le-lam0)/(2*math.pi)
        sol=integrate6_pert(a,k,h,ix,iy,lam0,le,0.0,ap,N=int(400*max(1,nrev)))
        ts=np.array([s[1] for s in sol]); drs=[s[2] for s in sol]
        kep=[];cor=[]
        for (t,r,v) in d[1:]:
            dt=(t-t0)*86400.0
            rp,_=native_state(a,k,h,ix,iy,lam0,dt,mu)
            i=min(max(int(np.searchsorted(ts,dt)),0),len(drs)-1)
            kep.append(np.linalg.norm(rp-np.array(r)))
            cor.append(np.linalg.norm(rp+drs[i]-np.array(r)))
        out[tgt]=(a,P/86400.0,nrev,max(kep),max(cor))
    return out

def main():
    print("="*98)
    print("THE NATIVE STACK vs JPL HORIZONS (DE441) -- one state in, 4 years out")
    print("="*98)
    allout={}
    for ep in EPOCH:
        print(f"\n  EPOCH {ep}")
        print(f"    {'body':>8} {'a (km)':>14} {'P (d)':>10} {'revs':>6} "
              f"{'Kepler alone':>14} {'+ variational':>14} {'gain':>7} {'resid/a':>10}")
        o=run_epoch(ep); allout[ep]=o
        for b,(a,P,nrev,kp,cr) in o.items():
            print(f"    {b:>8} {a:>14,.0f} {P:>10.3f} {nrev:>6.2f} {kp:>11,.0f} km "
                  f"{cr:>11,.0f} km {kp/cr:>6.1f}x {cr/a:>10.2e}")
    print("\n  -- the number that matters: corrected residual as a fraction of a --")
    fr=[c/a for o in allout.values() for (a,_,_,_,c) in o.values()]
    print(f"     across 8 body-epochs: min {min(fr):.2e}  max {max(fr):.2e}  "
          f"spread {max(fr)/min(fr):.1f}x")
    check("the variational correction improves on bare Kepler for every body, both epochs",
          all(k/c>1.0 for o in allout.values() for (_,_,_,k,c) in o.values()))
    check("the corrected residual is under 1e-4 of a everywhere", max(fr)<1e-4,
          f"worst {max(fr):.2e}")
    check("and it holds on the SECOND epoch, which was never used to develop the method",
          all(k/c>3.0 for (_,_,_,k,c) in allout["2010-2014"].values()),
          "min gain %.1fx"%min(k/c for (_,_,_,k,c) in allout["2010-2014"].values()))
    print("\n  ⛔ LIMITS, stated: this is HOST arithmetic. The variational form is NOT in RTL.")
    print("     The remaining residual is the FIRST-ORDER TRUNCATION -- converged under 16x")
    print("     refinement, so it is the expansion's limit, not precision. GR is not carried")
    print("     (Mercury's 43\"/century is ~480 km of its ~2,700 km, now a leading term).")
    print("\n"+("=== FAIL" if FAILED else "=== PASS")+f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0

if __name__=="__main__":
    sys.exit(main())
