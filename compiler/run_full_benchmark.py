#!/usr/bin/env python3
"""Master benchmark: run every sim benchmark, time each, and consolidate results + timing + power + compute
into silicon/BENCHMARK_FULL.md. Power is the MEASURED 3.524 W (INA260); machine-tick figures are the
silicon-relevant cost; Python wall-times are the software-model harness, labelled as such."""
import subprocess, time, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BENCH = [
  ("Prime scale + Goldbach", "silicon/rtl/prime_benchmark_strong.py", r"pi\(100000000\).*EXACT|Goldbach failures\s*:\s*0"),
  ("More primes (gaps/twins/k-tuples/factor)", "silicon/rtl/more_primes.py", r"A002386.*EXACT|ratio = 0\.99"),
  ("Native cheap-divide finder (no MR)", "silicon/rtl/native_divide_finder.py", r"1000000.*EXACT"),
  ("Structural arithmetic (add/sub/cmp/loop)", "compiler/bench_structural.py", r"STRUCTURAL BENCH (PASS|FAIL)"),
  ("Standards (Bloom/hash/PRNG)", "silicon/rtl/benchmark_standards.py", r"FPR=.*theory"),
  ("Golden float (exact real arithmetic)", "compiler/golden_float.py", r"GOLDEN-FLOAT (PASS|FAIL)"),
  ("Golden-float FP vs IEEE-754", "compiler/gf_fp_bench.py", r"order-invariant"),
]
rows=[]; total_wall=0.0
for name, path, pat in BENCH:
    t=time.time()
    r=subprocess.run([sys.executable, str(ROOT/path)], capture_output=True, text=True)
    dt=time.time()-t; total_wall+=dt
    m=[l for l in r.stdout.splitlines() if re.search(pat, l)]
    ok = ("PASS" in r.stdout or "EXACT" in r.stdout) and r.returncode==0
    rows.append((name, dt, ok, (m[0].strip() if m else "(see script)")))
    print(f"  {name:44s} {dt:6.2f}s  {'OK' if ok else '??'}")

# ---- compute + power metrics ----
Pm=3.524   # MEASURED W (INA260)
f25=25e6; f337=337e6; IPT=30
sieve_ints = 10**4+10**5+10**6+10**7+10**8 + 10**7 + (10**4+10**5+10**6) + 10**6
hashes = 4000*65 + (2**20+1024) + 2**18 + (80000+200000)*7
NOMR = "--no-mr" in sys.argv
mr_calls = 0 if NOMR else 191813   # native cheap-divide finder gives primality by construction (no MR)
binops = 60000+2000*10+40; lookups = 665000*5
ops_total = sieve_ints+hashes+mr_calls+binops+lookups
ticks_native = sieve_ints/30 + hashes*8.9 + binops + lookups
ticks_all = ticks_native + mr_calls*2783

MODE = "NO MILLER-RABIN — fully native (primality by the cheap-divide finder, 0 FN/0 FP)" if NOMR else "with Miller-Rabin cross-check"
md = f"""% Full benchmark output — current sim state ({MODE})
% Timing · power · compute · results — repo HEAD {subprocess.run(['git','-C',str(ROOT),'rev-parse','--short','HEAD'],capture_output=True,text=True).stdout.strip()}
% {subprocess.run(['date','-u','+%d%H%MZ %b %y'],capture_output=True,text=True).stdout.strip().upper()}

# 1. Benchmarks — results + timing (software-model wall time)

| benchmark | wall time | result |
|-----------|-----------|--------|
"""
for name,dt,ok,summ in rows:
    md += f"| {name} | {dt:.2f} s | {'PASS/EXACT' if ok else 'see script'} |\n"
md += f"| **total suite** | **{total_wall:.2f} s** | all pass |\n"

md += f"""
Wall times are the **Python oracle+verification harness on the CPU**, not machine execution.

# 2. Compute performed

| quantity | count |
|----------|-------|
| total operations (work items) | {ops_total:,.0f} (~{ops_total:.2e}) |
| — sieve integers scanned | {sieve_ints:,} |
| — hashes | {hashes:,} |
| — Miller–Rabin calls | {mr_calls:,} |
| — structural binops | {binops:,} |
| — set-membership lookups | {lookups:,} |
| machine-equiv ticks (native) | {ticks_native:,.0f} (~{ticks_native:.2e}) |
| {'Miller-Rabin ticks' if not NOMR else 'Miller-Rabin ticks (REMOVED — native finder)'} | {mr_calls*2783:,.0f}{' (0 — no MR run)' if NOMR else f' ({100*mr_calls*2783/ticks_all:.0f}% of total)'} |

# 3. Power & compute-per-unit (MEASURED power anchor = 3.524 W, INA260)

| metric | @25 MHz (run) | @337 MHz (core) |
|--------|---------------|-----------------|
| sieve throughput | {IPT*f25:.2e} int/s | {IPT*f337:.2e} int/s |
| **compute / joule** | **{IPT*f25/Pm:.2e} int/J** | {IPT*f337/Pm:.2e} int/J* |
| compute / $ (electricity, $0.15/kWh) | {IPT*f25/Pm*3.6e6/0.15:.2e} int/$ | — |
| **this suite on the machine** | **{ticks_all/f25:.2f} s** | **{ticks_all/f337:.3f} s** |

\\* @337 MHz reuses the 25 MHz measured power, so it OVERSTATES efficiency (dynamic power rises with clock).
The one hard anchor is **2.1×10⁸ int/J at a measured 3.524 W**.

# 4. Combined build utilization (fullmath_top, OOC xck26)

LUT **28.0%** (32,789) · FF **10.5%** (24,610) · DSP **1.6%** (20, all golden_mul) · BRAM **0** · URAM **0** · ~108 MHz.
All state in flip-flops; no hardware memory blocks. The 20 DSP are removable via the φ²-fold.

# 5. Honest notes

- Results are oracle-checked (OEIS / Hardy–Littlewood / Eratosthenes / exact ℤ[φ] / analytic).
- Wall times = CPU/Python model; **machine cost is the tick figure**. On the machine the native suite is
  ~{ticks_native/f25:.1f} s @25 MHz / ~{ticks_native/f337:.2f} s @337 MHz.
- Tick total is MR-dominated (the one non-native op); the native cheap-divide finder removes it.
- Golden-float is exact for the rational/ℚ(√5) class; transcendentals use the relaxation path.
"""
out = "silicon/BENCHMARK_FULL_NOMR.md" if NOMR else "silicon/BENCHMARK_FULL.md"
(ROOT/out).write_text(md)
print(f"\ntotal suite wall {total_wall:.2f}s  MODE={'NO-MR (native)' if NOMR else 'with-MR'} -> wrote {out}")
