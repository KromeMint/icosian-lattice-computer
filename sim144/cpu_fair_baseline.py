#!/usr/bin/env python3
"""
cpu_fair_baseline.py -- the CPU's BEST shot at the same task, so the ratio is not flattering.

⛔ WHY THIS EXISTS. substrate_census.py timed a data-driven scatter (out[perm[i]] = in[i]) and
   got 1.50e9 moves/s. That is NOT the fabric's task. The fabric's permutation is FIXED IN
   ROUTING -- it is known at build time. So the honest CPU opponent is the SAME permutation
   emitted as straight-line code with every destination a compile-time constant, which is
   strictly the strongest CPU implementation. Quoting the data-driven number against fixed
   routing would inflate our ratio the same way the doc's 15-25 W power guess did.
"""
import os, subprocess, tempfile, time, ctypes, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
src  = open(os.path.join(HERE, "scaled_perm_coupled_rd.sv")).read()
body = src[src.index("ns='0;"):src.index("always_ff @(posedge clk)")]
local, cross = [], []
for line in body.splitlines():
    m = re.search(r"ns\[\(\(\(p\+1\)%NP\)\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m: cross.append((int(m.group(2)), int(m.group(1)))); continue
    m = re.search(r"ns\[\(p\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m: local.append((int(m.group(2)), int(m.group(1))))

NCELL, NPL = 36, 6
N = NCELL*NPL*120
perm = [-1]*N
for c in range(NCELL):
    base = c*NPL*120
    for pl in range(NPL):
        for s,d in local: perm[base+pl*120+s] = base+pl*120+d
        for s,d in cross: perm[base+pl*120+s] = base+((pl+1)%NPL)*120+d
assert -1 not in perm and sorted(perm)==list(range(N))

lines = "\n".join(f"  o[{perm[i]}]=in_[{i}];" for i in range(N))
csrc = f"""
#include <stdint.h>
void tick_fixed(const uint8_t *restrict in_, uint8_t *restrict o) {{
{lines}
}}
"""
with tempfile.TemporaryDirectory() as td:
    cf, so = os.path.join(td,"t.c"), os.path.join(td,"t.so")
    open(cf,"w").write(csrc)
    t0=time.perf_counter()
    r = subprocess.run(["gcc","-O3","-march=native","-shared","-fPIC","-o",so,cf],
                       capture_output=True, text=True)
    tc=time.perf_counter()-t0
    if r.returncode!=0:
        print("NOT MEASURED -- gcc failed on the unrolled kernel:\n"+r.stderr[:2000]); sys.exit(1)
    print(f"unrolled kernel            {N:,} straight-line assignments, compiled in {tc:.1f} s")
    lib=ctypes.CDLL(so)
    lib.tick_fixed.argtypes=[ctypes.POINTER(ctypes.c_uint8), ctypes.POINTER(ctypes.c_uint8)]
    A=(ctypes.c_uint8*N)(*[i&0x7f for i in range(N)]); B=(ctypes.c_uint8*N)()
    lib.tick_fixed(A,B)
    REP=20000
    t0=time.perf_counter()
    for _ in range(REP): lib.tick_fixed(A,B)
    t1=time.perf_counter()
    fair = REP*N/(t1-t0)
    print(f"reps                       {REP:,} in {t1-t0:.3f} s")
    print(f"CPU moves/sec (FIXED perm) {fair:,.0f}")
    print(f"CPU sec per full pass      {(t1-t0)/REP*1e6:.2f} us   ({N:,} moves)")
    print()
    print("=== FABRIC, as a function of the fmax place-and-route returns ===")
    for f in (50,100,150,200):
        fab = N*f*1e6
        print(f"  at {f:3d} MHz: {fab:,.0f} moves/s = {fab/fair:8.1f}x this CPU kernel"
              f"   (1 clock = {1000.0/f:.1f} ns per full pass)")
    print()
    print("⛔ STILL NOT A COMPLETE CLAIM: this compares one fixed permutation step. It says")
    print("   nothing about a workload that needs arithmetic, and the 36 cells are independent")
    print("   so this is 36-way parallelism over 6-plate machines, not one 216-wide machine.")
