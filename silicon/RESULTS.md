# Silicon results — AMD Kria KV260 (xck26-sfvc784-2LV-c)

The exact icosian tick machine (`golden_machine`) run and verified on real hardware.

## Correctness — C¹⁵ = −I on the fabric
After 15 in-place ticks, every node holds the antipode of its start vertex (−vertex_i),
bit-exact in W=16 ℤ[φ] arithmetic. An ILA captured `rd_q`/`rd_s` off-chip; the stream is an
exact cyclic rotation of a 120-value simulation reference (`sim/` → `dump15`):
**1024/1024 samples match, all 120 distinct antipode values, zero out-of-set.** ovf = 0.

## fmax — two independent routes agree
- **Silicon clock sweep** (divide the PL clock, re-run, re-verify): clean pass down to the
  edge divisor; the last fully-clean point is the functional fmax.
- **Static timing** (re-implement at an aggressive constraint, read achieved slack).

| Variant | Critical path | fmax (silicon) | Speedup |
|---|---|---|---|
| single-cycle tick | ~33.6 ns | ~30 MHz | 1× |
| pipelined (qmul boundaries) | ~14.9 ns | ~56 MHz | 1.9× |
| pipelined (normalize split) | ~7.1 ns | **~90 MHz** | **3×** |

Cost of pipelining: +465 flip-flops total, DSP/LUT/BRAM ~flat. The design uses **~10-11%
of the part** at every stage — ~90% of the fabric is free.

## Bring-up notes (the parts that cost time)
- **PS-PL isolation is the wall.** A stock boot that loads no PL leaves the PS-PL isolation
  up, so a JTAG-loaded fabric gets no clock — "clock enabled in a register" ≠ "clock in the
  fabric." `scripts/bringup.tcl` removes the isolation (`psu_ps_pl_isolation_removal`).
- **JTAG on the onboard FT4232H:** unbind interface 0 from the kernel `ftdi_sio` driver and
  grant libusb access to the USB node before Vivado's hw_server can see the cable.
- **Clock:** set the PL clock below fmax via the `PL0_REF_CTRL` divider; keep JTAG TCK below
  the fabric clock for the debug hub.

## Files
- `bitstream/` — `scan15.bit` (single-cycle), `scan15_pipelined.bit`,
  `scan15_pipe3_norm.bit` (+ `.ltx` debug probes).
- `scripts/` — build, bring-up, program/capture, and clock-sweep tooling.
- `captures/` — ILA CSVs (first light + the fmax sweeps).
- `rtl/` — the harness top and the annotated scan-15 testbench.
