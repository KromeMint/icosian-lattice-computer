% Runtime-programmable window — one bitstream sieves any span, bit-exact on silicon
% Icosian Lattice Computer · KV260 / xck26
% 141816Z SEP 26

# Result

The recurrence sieve's window is now a **runtime register**, not a synthesized parameter. A single bitstream
was programmed **once** and then swept across four windows purely by writing `nmax` over a VIO — no rebuild,
no reprogram. Every result is **bit-exact to the software oracle** (survivor count, XOR-index checksum, and
tick count all match):

| window `[2, nmax)` | survivors | index-checksum | ticks | vs oracle |
|--------------------|-----------|----------------|-------|-----------|
| 8,642              | 1,664     | 0x00086f       | 288   | exact     |
| 30,002             | 5,761     | 0x004046       | 1,000 | exact     |
| 300,002            | 57,547    | 0x00162c       | 10,000| exact     |
| 3,000,002          | 575,431   | 0x3512c8       |100,000| exact     |

One fabric, **span 8,642 → 3,000,000 (a 347× range)**, selected at run time. The 8,642 row reproduces the
earlier fixed-parameter silicon result (1,664 / 0x086f) exactly — the programmable core is a strict
generalization, not a re-tune.

# What changed vs the fixed recurrence build

- `nmax` is a **VIO output probe** into the core; `count`, `chk`, `ticks`, `done` are **VIO input probes**
  out. The host loop is: set `nmax`, raise `go`, poll `done`, read results, drop `go` to re-arm. No ILA /
  trigger dance — the VIO both drives and reads.
- The run **self-terminates** when every one of the 8 resident spokes has ticked past `nmax` (`any_alive`
  goes low), so the window end is the *only* knob — the tick count is derived, not supplied.
- Seeds are re-loaded from FF-INIT constants on **every** `go`, so each run starts clean with no
  reset-pulse dependency and windows can be swept back-to-back (the 8,642 window was re-run last in sim and
  reproduces exactly).
- Widened to 24-bit (`n`, `count`, `chk`, `ticks`) to carry spans to ~6M on the same 8 cells.

# Measured (placed/routed, xck26)

- **Utilization: 1,232 LUTs (1.05%)**, 1,663 regs (0.71%), 0 DSP — *smaller* than the fixed recurrence build
  (1,413 LUTs) because the VIO readout is lighter than the ILA it replaces. Still window-unbounded.
- **Timing:** met at 25 MHz, WNS **+12.75 ns** → critical path ~27 ns.
- **Power:** 2.509 W total on-chip — *vectorless estimate, not a wattmeter*; dominated by the PS + debug
  fabric, not the ~1% compute.

# Why this is the scaling claim

The all-spatial `sieve72` needed one cell per candidate and hit the host-synth-RAM wall at 8,640. The fixed
recurrence removed the per-candidate cost but still baked the window into the bitstream. **This build removes
the last coupling:** span is now a number you write at run time. The 3,000,002 window advances 3,000,000
integers in 100,000 ticks on the *same* 1,232-LUT fabric that does the 8,642 window — proven on real silicon,
not just in simulation. Candidates/joule is unchanged from the recurrence architecture (~3.0×10⁸ sustained,
30 integers/cycle) and now holds at **any** window without a rebuild.

# Correctness

Correct prime pre-filter — **zero false negatives** (any prime >5 is coprime to 30 → survives; 2,3,5 exempt),
verified against the oracle at every window. The software model is proven to the same recurrence out to
6,000,002 (1,150,854 survivors, still 0 FN) — the fabric will match by construction; only the 24-bit width
bounds the current bitstream (raise the widths to go further, still 8 cells).

# Reproduce

```
source <vivado>/settings64.sh ; cd silicon
vivado -mode batch -notrace -source scripts/sieve_recur_prog_build.tcl      # synth->impl->bitstream (VIO, small)
xsdb scripts/bringup.tcl                                                    # PL clock
BITF=$PWD/bitstream/sieve_recur_prog.bit LTXF=$PWD/bitstream/sieve_recur_prog.ltx \
  CSVOUT=$PWD/build/silicon/sieve_recur_prog_sweep.csv \
  WINDOWS="8642 30002 300002 3000002" \
  vivado -mode batch -notrace -source scripts/sieve_recur_prog_sweep.tcl    # program once, sweep via VIO
```

Silicon capture: `silicon/rtl/sieve_recur_prog_sweep_silicon.csv`.

# Honest status / next

- **Bit-exact on silicon, runtime-programmable: done** — one bitstream, four windows, all exact.
- Power is an estimate; the win is *one fabric, any span, at run time*.
- Next levers (not built): parallel banks (1% LUT leaves enormous room for many engines); deeper wheel
  (17,19,23,…) for a tighter filter; an on-chip primality stage after the pre-filter; measured power via the
  board INA sensors.
