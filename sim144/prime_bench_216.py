#!/usr/bin/env python3
"""
prime_bench_216.py -- the wheel-30 sieve on the REAL 216 (18 engines x (6 fwd + 6 inv)).

STRUCTURE (verified 020900Z):
  216 plates = 108 forward (tick C) + 108 inverse (C^-1), ring-coupled at the 12 Q8 seam nodes.
  F o G = identity. The fold re-synchronises all 432 seam taps at t = 0, 15, 30 and NOWHERE
  else (control: 0/200 random inverse pairs reproduce it).

WHAT THE SIEVE IS ON THIS MACHINE
  a wheel-30 strike: one cycle, all cells in parallel, marks every candidate sharing a factor
  with 30. Survivors = the 8 residues coprime to 30, plus the exempted primes 2,3,5.
  Readout is the PERMUTATION drain: NP survivor bits per cycle, 120 cycles total (measured in
  verilator at both 72 and 216 plates: 2,307 and 6,915 survivors, the 72 case reproducing the
  SILICON capture count 0x0903 exactly).

⛔ HONEST SCOPE, stated before any number:
  - the wheel-30 strike removes multiples of 2/3/5 ONLY. A complete sieve needs a strike for
    every prime <= sqrt(N) -- pi(sqrt N)-3 cheap-divide counters, which are NOT in this RTL.
  - the fabric number below is therefore the WHEEL-30 STAGE, not a complete sieve.
  - the op is not a MAC. Per OP_SEMANTICS.md the honest unit is the exact reversible certified
    group action; ~150 mul-adds is an EQUIVALENCE, not a throughput claim.
  - the corpus records THREE baseline artefacts that each cost an order of magnitude, and the
    surviving cross-architecture claim is ~9x a GPU at 19 W. Do not quote a bigger ratio.
"""
import subprocess, tempfile, os, time, ctypes, sys

FMAX = 118.16e6          # measured post-route on the orbit-coordinate 216
PLATES, CAND = 216, 120
PER_PASS = PLATES*CAND   # 25,920 integers screened per pass
STRIKE, DRAIN = 1, 120   # measured in verilator
CYC = STRIKE + DRAIN

print("="*78)
print("FABRIC — wheel-30 stage on the 216")
print("="*78)
print(f"  plates                        {PLATES}  (108 forward + 108 inverse)")
print(f"  integers screened per pass    {PER_PASS:,}")
print(f"  strike                        {STRIKE} cycle, all cells in parallel")
print(f"  permutation drain             {DRAIN} cycles, {PLATES} survivor bits/cycle   [MEASURED]")
print(f"  cycles per pass               {CYC}")
print(f"  at the measured {FMAX/1e6:.2f} MHz     {CYC/FMAX*1e6:.2f} us/pass"
      f"  ->  {PER_PASS/(CYC/FMAX):,.0f} integers/s")
print()
print(f"  self-certification            FREE: the inverse ring re-agrees with the forward ring")
print(f"                                at t=0,15,30 across all 432 seam taps (control 0/200)")

# ---------------------------------------------------------------- CPU baseline, measured
csrc = r'''
#include <stdint.h>
#include <string.h>
long wheel30(uint8_t *mark, long n) {
    memset(mark, 0, n);
    for (long i = 0; i < n; i++) {
        long v = i + 2, r = v % 30;
        if (((r % 2 == 0) && v != 2) || ((r % 3 == 0) && v != 3) || ((r % 5 == 0) && v != 5))
            mark[i] = 1;
    }
    long c = 0;
    for (long i = 0; i < n; i++) if (!mark[i]) c++;
    return c;
}
'''
with tempfile.TemporaryDirectory() as td:
    cf, so = os.path.join(td,"w.c"), os.path.join(td,"w.so")
    open(cf,"w").write(csrc)
    r = subprocess.run(["gcc","-O3","-march=native","-shared","-fPIC","-o",so,cf],
                       capture_output=True, text=True)
    if r.returncode: print("CPU: NOT MEASURED\n"+r.stderr); sys.exit(1)
    lib = ctypes.CDLL(so); lib.wheel30.restype = ctypes.c_long
    lib.wheel30.argtypes=[ctypes.POINTER(ctypes.c_uint8), ctypes.c_long]
    buf=(ctypes.c_uint8*PER_PASS)()
    got=lib.wheel30(buf, PER_PASS)
    REP=20000
    t0=time.perf_counter()
    for _ in range(REP): lib.wheel30(buf, PER_PASS)
    t1=time.perf_counter()
    cpu_rate=PER_PASS*REP/(t1-t0)
    print()
    print("="*78); print("CPU — the SAME wheel-30 stage, -O3 -march=native, MEASURED"); print("="*78)
    print(f"  survivors on {PER_PASS:,}: {got:,}   oracle 6,915   {'MATCH' if got==6915 else 'MISMATCH'}")
    print(f"  {REP:,} passes in {t1-t0:.3f} s -> {(t1-t0)/REP*1e6:.2f} us/pass -> {cpu_rate:,.0f} integers/s")

    fab = PER_PASS/(CYC/FMAX)
    print()
    print("="*78); print("STAGE COMPARISON (matched task, same work both sides)"); print("="*78)
    print(f"  fabric  {fab:>16,.0f} int/s      CPU  {cpu_rate:>16,.0f} int/s      ratio {fab/cpu_rate:.1f}x")
    print()
    print("="*78); print("TIME TO SIEVE A RANGE (wheel-30 stage only)"); print("="*78)
    print(f"  {'N':>12} {'passes':>9} {'cycles':>12} {'fabric':>12} {'CPU':>12}")
    for N in (10**6, 10**7, 10**8, 10**9):
        p = -(-N//PER_PASS); c = p*CYC
        print(f"  {N:>12,} {p:>9,} {c:>12,} {c/FMAX*1e3:>10.2f} ms {N/cpu_rate*1e3:>10.2f} ms")
    print()
    print("  ⛔ These are the wheel-30 STAGE. A complete pi(N) additionally needs a strike per")
    print("     prime <= sqrt(N): pi(sqrt N)-3 counters (165 at 1e6, 1,229 at 1e8), NOT in this")
    print("     RTL. The algorithm-level battery already does complete pi(N) exactly to 1e8")
    print("     (5,761,455, EXACT vs OEIS A006880) -- in Python, on the CPU, not on the fabric.")
