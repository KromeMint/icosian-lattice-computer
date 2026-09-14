% Benchmark #1 at scale — the 72-plate wheel-30 sieve, bit-exact on silicon
% Icosian Lattice Computer · KV260 / xck26
% 142208Z SEP 26

# Result (the headline)

The **72-plate wheel-30 residue sieve** runs on real silicon (KV260 / xck26) and its output is
**bit-exact to simulation**. In one pass it filters **N = 8,640 candidate integers** (72 plates × 120
candidates, window `[2, 8642)`) and holds the result; the ILA captures it:

```
count = 2307 (0x903)     survivors (candidates coprime to 30, plus the exempted primes 2,3,5)
chk   = 0x0b42           XOR-of-survivor-indices checksum
done  = 1                the sequential reduction completed
```

All three match the reference (`sieve_ref.py` / the M0/M1 shadow) exactly. Evidence CSV:
`sieve72_capture_silicon.csv` (mirror of `build/silicon/sieve72_fix.csv`).

This is Benchmark #1 at **72× the one-plate scale** (8,640 vs 120 candidates), bit-exact.

# Architecture (lean native cell)

`N = 8640 = 72 plates × 120 candidates`. Each cell **self-seeds** from its own baked ROM slot
(`sieve72_seed.hex`, no 8640:1 seed mux), computes the native **wheel-30** strike combinationally
(divisible by 2, 3, or 5, with the prime itself exempted), and marks on the SIEVE pulse. The result is a
survivor **popcount + XOR-index checksum** to the ILA — no 8640:1 read mux. Native wheel-30 only (2,3,5);
the engineered carried primes {7,11,13} are omitted so 72 plates fit the part.

# Two fixes this build required (both verified in sim before silicon)

1. **Sequential reduction.** The first attempt did the survivor popcount + checksum as a *single-cycle
   combinational serial-accumulate over all 8,640 cells* — an 8,640-deep ripple-add cone that detonated
   Vivado's "Cross Boundary and Area Optimization" (a >9 h synth stall) and could never close timing.
   Rewritten as a **sequential register-accumulate** (one cell/cycle, in `sieve72_core`): the stall
   cleared in ~25 min. Verilated PASS (count/chk == reference at N=240).

2. **Power-up seed load.** The self-seed originally fired only on `if (rst) …`, but the PL reset does not
   pulse *after* the bitstream is programmed, so on the first silicon run every cell sat at its power-up
   value (φ=0 → divisible by 2,3,5 → **all struck → count=0**). Fixed with a **reset-independent power-up
   one-shot** (`loaded` FF init 0 → a `load` pulse on the first clock post-config), so cells self-seed
   deterministically without an external reset. Verified in sim with **reset held low the entire run**
   (the exact silicon condition) → count/chk exact.

# Reproduce

Vivado 2026.1 at `/tools/Xilinx`, board live (JTAG bring-up: FT4232 iface0 free of ftdi_sio, hw_server):

```
source /tools/Xilinx/2026.1/Vivado/settings64.sh
cd silicon
vivado -mode batch -notrace -source scripts/sieve72_build.tcl        # synth->impl->bitstream
xsdb scripts/bringup.tcl                                             # set PL clock (mwr 0xFF5E00C0)
BITF=$PWD/bitstream/sieve72.bit LTXF=$PWD/bitstream/sieve72.ltx \
  CSVOUT=build/silicon/sieve72_fix.csv \
  vivado -mode batch -source scripts/scan15_capture.tcl              # program + ILA capture
```

# Honest status / what is NOT yet here

- **Functional exactness: done** (count=2307, chk=0x0b42, done=1, bit-exact).
- **Power / timing / candidates-per-joule: NOT yet computed** for the 72-plate — that is the next step,
  from the impl reports (`build/vivado/reports/sieve72_*.rpt`), scaled like the one-plate figures
  (~1.2×10⁹ candidates/J compute-peak, ~4.9×10⁶ sustained, at a measured P and closed f). This note will
  be updated with the measured 72-plate numbers.
- Build hardening note: this build completed through a host memory event that bottomed at 164 MiB of
  headroom; the synth process was protected and rode it out. No cgroup wrap was used.
