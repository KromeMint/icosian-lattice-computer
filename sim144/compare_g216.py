#!/usr/bin/env python3
"""
compare_g216.py -- gate for a golden-216 board run. Checks on SILICON exactly what the sim
bench proved: both layers have period 30, both taps are live, and ovf stays clear.

  period 30 on the LABEL tap   -- the 600-cell addressing still closes
  period 30 on the PAYLOAD tap -- the Z[phi] seam involution still closes (6 fires = id)
  non-triviality               -- a constant tap would pass periodicity vacuously
  ovf == 0                     -- no a-b width overflow at W=8

--selftest builds a synthetic period-30 capture and a corrupted one; the corrupted one MUST
be caught. A gate that has never failed on purpose is not a gate.
"""
import csv, os, re, sys, argparse

def parse(path):
    rows = list(csv.reader(open(path)))
    hi = next(i for i,r in enumerate(rows) if any("probe0" in c for c in r))
    hdr = rows[hi]
    def col(p):
        for i,c in enumerate(hdr):
            if p in c: return i
        raise KeyError(p)
    ci = {k: col(f"probe{n}") for k,n in (("lab",0),("pay",1),("tick",2),("st",3),("cell",4))}
    def num(v):
        v=v.strip()
        if v.lower().startswith("0x"): return int(v,16)
        if re.fullmatch(r"[01]+",v) and len(v)>1: return int(v,2)
        return int(v)
    out=[]
    for r in rows[hi+1:]:
        if len(r) <= max(ci.values()) or not r[ci['lab']].strip(): continue
        try: out.append({k:num(r[i]) for k,i in ci.items()})
        except ValueError: continue
    return out

def check(s, label, P=30):
    if len(s) < 2*P:
        print(f"{label}: NOT MEASURED -- {len(s)} samples, need >= {2*P}")
        return None
    bad = 0; checked = 0
    for k in ("lab","pay"):
        for t in range(len(s)-P):
            checked += 1
            if s[t][k] != s[t+P][k]: bad += 1
    labs = {x["lab"] for x in s[:P]}
    pays = {x["pay"] for x in s[:P]}
    ovf  = sum(1 for x in s if (x["st"] >> 3) & 1)
    print(f"{label}: {checked} period-30 comparisons, {bad} violations")
    print(f"  distinct label-tap values in one lap: {len(labs)}  payload: {len(pays)}"
          f"   {'OK' if len(labs)>1 and len(pays)>1 else 'FAIL -- taps constant'}")
    print(f"  ovf samples: {ovf}  {'OK' if ovf==0 else 'FAIL -- a-b overflowed'}")
    fails = bad + (0 if len(labs)>1 and len(pays)>1 else 1) + (0 if ovf==0 else 1)
    return fails

def synth(P=30, n=200, corrupt=None):
    s=[{"lab":(7*(t%P)+1)&0xff, "pay":(13*(t%P)+5)&0xff, "tick":t%P, "st":0, "cell":0}
       for t in range(n)]
    if corrupt is not None: s[corrupt]["lab"] ^= 1
    return s

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("csvs",nargs="*")
    ap.add_argument("--selftest",action="store_true"); a=ap.parse_args()
    if a.selftest:
        print("=== SELF-TEST (no board) ===")
        g=check(synth(),"positive control (clean period-30)")
        b=check(synth(corrupt=77),"negative control (one label corrupted)")
        ok = g==0 and b and b>0
        print(); print("SELF-TEST", "PASS" if ok else f"FAIL g={g} b={b}")
        return 0 if ok else 1
    if not a.csvs:
        print("usage: compare_g216.py <g216_cell*.csv> | --selftest"); return 2
    tot=0
    for p in a.csvs:
        n=check(parse(p), os.path.basename(p))
        if n is None: return 1
        tot+=n
    print(); print(f"VERDICT = {'PASS' if tot==0 else 'FAIL'}  ({tot} failures, {len(a.csvs)} captures)")
    return 0 if tot==0 else 1

if __name__=="__main__": sys.exit(main())
