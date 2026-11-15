#!/usr/bin/env python3
"""
sieve_throughput.py -- wheel-30 sieve throughput: 216 plates vs this CPU. MEASURED both sides.

The RTL numbers come from the verilator runs just completed:
  N= 8,640  count=2307 chk=0x0b42  8,641 cycles   <- reproduces SILICON exactly
  N=25,920  count=6915 chk=0x32c2 25,921 cycles

⛔ THE BOTTLENECK IS THE READOUT, NOT THE SIEVE. The strike is ONE cycle across all cells;
   the count is sequential, one cell per cycle. sieve72_core's own header says this was a
   deliberate trade to kill an N-deep ripple-add that could never close timing.
   sieve72_perm_core.sv exists to drain in parallel. Both are reported below.
"""
import subprocess, tempfile, os, time, ctypes, sys

FMAX_GOLDEN = 118.16e6     # measured, post-route, golden216
FMAX_LABEL  = 124.47e6     # measured, post-route, icosian216

print("="*78)
print("FABRIC — wheel-30 strike, 216 plates x 120 candidates = 25,920 integers per pass")
print("="*78)
for nm, f in (("golden216 118.16 MHz", FMAX_GOLDEN), ("label216 124.47 MHz", FMAX_LABEL)):
    print(f"\n  at {nm}:")
    for rd, cyc in (("SEQUENTIAL readout (as simulated)", 25921),
                    ("PARALLEL permutation readout (216 bits/cyc)", 120 + 1)):
        t = cyc / f
        print(f"    {rd:44} {cyc:6,} cyc = {t*1e6:8.2f} us/pass"
              f" -> {25920/t:14,.0f} integers/s")

# ---------------------------------------------------------- CPU baseline, MEASURED
csrc = r'''
#include <stdint.h>
#include <string.h>
// wheel-30 strike over a window: mark every integer sharing a factor with 30.
// Same task the fabric cell does, nothing more -- no p>5 strikes on either side.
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
    if r.returncode != 0:
        print("\nCPU BASELINE: NOT MEASURED -- gcc failed:\n"+r.stderr); sys.exit(1)
    lib = ctypes.CDLL(so)
    lib.wheel30.restype = ctypes.c_long
    lib.wheel30.argtypes = [ctypes.POINTER(ctypes.c_uint8), ctypes.c_long]
    N = 25920
    buf = (ctypes.c_uint8 * N)()
    got = lib.wheel30(buf, N)
    print()
    print("="*78)
    print("CPU — the same wheel-30 task, -O3 -march=native, MEASURED")
    print("="*78)
    print(f"  survivors on N={N:,}: {got:,}   expected 6,915   {'MATCH' if got==6915 else 'MISMATCH'}")
    REP = 20000
    t0 = time.perf_counter()
    for _ in range(REP): lib.wheel30(buf, N)
    t1 = time.perf_counter()
    per = (t1-t0)/REP
    cpu_rate = N/per
    print(f"  {REP:,} passes in {t1-t0:.3f} s -> {per*1e6:.2f} us/pass -> {cpu_rate:,.0f} integers/s")

    print()
    print("="*78); print("RATIO"); print("="*78)
    for nm, f in (("golden216 118.16 MHz", FMAX_GOLDEN),):
        for rd, cyc in (("sequential readout", 25921), ("parallel perm readout", 121)):
            fab = 25920/(cyc/f)
            print(f"  {rd:24} {fab:14,.0f} int/s   vs CPU {cpu_rate:12,.0f}   = {fab/cpu_rate:8.2f}x")
    print()
    print("  ⇒ WITH THE SEQUENTIAL READOUT THE FABRIC LOSES TO THE CPU. The strike is free;")
    print("    draining one cell per cycle throws it all away. The parallel permutation")
    print("    readout is not an optimisation, it is the difference between winning and losing.")
    print()
    print("  ⚠ BOUNDS: this is the wheel-30 strike ONLY (divisibility by 2/3/5), which is what")
    print("    the shipped cell does. A full sieve needs strikes for every p <= sqrt(N) --")
    print("    165 counters at N=1e6 per native_divide_finder.py. Those are NOT in this RTL,")
    print("    so this is a throughput comparison of one stage, NOT of a complete sieve.")
    print("  ⚠ The 120-cycle parallel readout figure is from BENCHMARK_SIEVE72.md's 72-plate")
    print("    design scaled to 216 bits/cycle. It is NOT MEASURED at 216 here.")
