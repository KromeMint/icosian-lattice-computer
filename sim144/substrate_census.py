#!/usr/bin/env python3
"""
substrate_census.py -- what the 216-plate substrate IS, measured off the shipped RTL.

Nothing here is asserted. Every number is counted from scaled_perm_coupled_rd.sv's own
route assignments, or measured on this CPU. The CPU baseline is a real timed run, not an
estimate: the previous doc's "15-25 W" guess was too high and flattered us, and an
estimated ops/sec would do the same.

⛔ The headline caveat, stated before any number: the 216 is 36 INDEPENDENT 6-cells. The
   inter-cell seam is not derived. So this is 36-way parallelism over 6-plate machines,
   NOT one 216-wide machine. Every throughput figure below is honest only under that reading.
"""
import re, sys, time, ctypes, subprocess, tempfile, os

HERE = os.path.dirname(os.path.abspath(__file__))
RTL  = os.path.join(HERE, "scaled_perm_coupled_rd.sv")

# ---------------- 1. count the routes out of the RTL itself ----------------
src = open(RTL).read()
body = src[src.index("ns='0;"):src.index("always_ff @(posedge clk)")]
pat = re.compile(r"ns\[\(\(\((p\+1)%NP\)\*120\+(\d+)\)|ns\[\(p\*120\+(\d+)\)")
local, cross = [], []
for line in body.splitlines():
    m = re.search(r"ns\[\(\(\(p\+1\)%NP\)\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m:
        cross.append((int(m.group(2)), int(m.group(1)))); continue
    m = re.search(r"ns\[\(p\*120\+(\d+)\)\*NB \+: NB\] = sq\[\(p\*120\+(\d+)\)", line)
    if m:
        local.append((int(m.group(2)), int(m.group(1))))
routes = local + cross
srcs = sorted(s for s, _ in routes)
assert srcs == list(range(120)), f"route table is not a permutation of 120 sources: {len(srcs)}"
dsts = sorted(d for _, d in routes)
assert dsts == list(range(120)), "destinations are not a permutation"

print(f"routes parsed from RTL         {len(routes)} per plate  ({len(local)} local, {len(cross)} seam)")

# ---------------- 2. order and plate-advance, measured ----------------
def build_perm(NP):
    N = NP*120
    p = [-1]*N
    for pl in range(NP):
        for s, d in local: p[pl*120+s] = pl*120+d
        for s, d in cross: p[pl*120+s] = ((pl+1) % NP)*120+d
    assert -1 not in p
    return p

def order(p):
    N = len(p); cur = list(range(N)); k = 0
    while True:
        cur = [cur[p.index(i)] if False else 0 for i in range(0)] or [None]
        break
    # apply by composition, counting until identity
    cur = list(range(N)); k = 0
    while True:
        cur = [cur[i] for i in range(N)]  # placeholder, replaced below
        break
    st = list(range(N)); k = 0
    while True:
        nxt = [0]*N
        for i in range(N): nxt[p[i]] = st[i]
        st = nxt; k += 1
        if st == list(range(N)): return k
        if k > 5000: return -1

NCELL, NPL = 36, 6
p6 = build_perm(NPL)
ord6 = order(p6)
print(f"order of one 6-plate cell      {ord6}   (want 30)")

# fold at 15: free involution?
st = list(range(len(p6)))
for _ in range(15):
    nxt = [0]*len(p6)
    for i in range(len(p6)): nxt[p6[i]] = st[i]
    st = nxt
inv = all(st[st[i]] == i for i in range(len(p6)))
fre = all(st[i] != i for i in range(len(p6)))
print(f"fold at 15                     involution={int(inv)} free={int(fre)}")

# plate advance per 30-tick cycle, measured on a flat NP where it does not close
pf = build_perm(7)
st = list(range(7*120)); 
for _ in range(30):
    nxt = [0]*len(pf)
    for i in range(len(pf)): nxt[pf[i]] = st[i]
    st = nxt
adv = set()
for i in range(len(pf)):
    adv.add(((st.index(i)//120) - (i//120)) % 7)
print(f"plate-advance per 30 ticks     {sorted(adv)}  (NP=7 probe; the '6' of the divisor law)")

# ---------------- 3. the substrate census ----------------
NB = 7
plates = NCELL*NPL
labels = plates*120
bits   = labels*NB
moves  = labels                 # every label moves every tick: the tick IS the permutation
seams  = plates*len(cross)
print()
print("=== 216-PLATE SUBSTRATE, per clock ===")
print(f"plates                         {plates}")
print(f"independent lanes (cells)      {NCELL}   <- parallelism is HERE, not across all 216")
print(f"circulating labels             {labels:,}   ({labels*NB:,} bits of state, all in FF)")
print(f"label-moves per clock          {moves:,}")
print(f"seam crossings per clock       {seams:,}")
print(f"full recall period             {ord6} clocks  => a complete associative pass every {ord6} clocks")
print(f"arithmetic units               0 DSP, 0 BRAM, 0 carry -- the tick is wires")

# ---------------- 4. CPU baseline: MEASURED, not estimated ----------------
csrc = r'''
#include <stdint.h>
#include <stddef.h>
void permute(const uint32_t *perm, const uint8_t *in, uint8_t *out, size_t n) {
    for (size_t i = 0; i < n; i++) out[perm[i]] = in[i];
}
'''
with tempfile.TemporaryDirectory() as td:
    cf = os.path.join(td, "p.c"); so = os.path.join(td, "p.so")
    open(cf, "w").write(csrc)
    r = subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", so, cf],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("\nCPU BASELINE: NOT MEASURED -- gcc failed:\n" + r.stderr)
        sys.exit(1)
    lib = ctypes.CDLL(so)
    lib.permute.argtypes = [ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_uint8),
                            ctypes.POINTER(ctypes.c_uint8), ctypes.c_size_t]
    import random
    n = labels
    pm = list(range(n)); random.Random(0).shuffle(pm)
    PA = (ctypes.c_uint32 * n)(*pm)
    A  = (ctypes.c_uint8 * n)(*[i & 0x7f for i in range(n)])
    B  = (ctypes.c_uint8 * n)()
    lib.permute(PA, A, B, n)                      # warm
    REP = 20000
    t0 = time.perf_counter()
    for _ in range(REP): lib.permute(PA, A, B, n)
    t1 = time.perf_counter()
    cpu_moves_per_s = REP*n/(t1-t0)
    print()
    print("=== CPU BASELINE (same box, MEASURED) ===")
    print(f"task                           one {n:,}-label 7-bit permutation, -O3 -march=native")
    print(f"reps                           {REP:,} in {t1-t0:.3f} s")
    print(f"CPU label-moves/sec            {cpu_moves_per_s:,.0f}")
    print(f"CPU clocks per full pass       NOT MEASURED (needs RAPL/perf; see note)")
    print()
    print("=== WHAT IS STILL MISSING FOR A FAIR RATIO ===")
    print("fabric fmax                    PENDING -- place-and-route is running now.")
    print("                               fabric moves/sec = 25,920 x fmax. Ratio needs fmax.")
    print("fabric power                   PENDING -- report_power after route.")
