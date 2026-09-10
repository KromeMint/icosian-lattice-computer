# Provenance

This repository records original design, implementation, and hardware-validation work on
an exact ℤ[φ] icosian/E8 group-computer. Authorship and dates are preserved in the git
history; the milestones below establish the record.

## Milestones

- **Exact golden arithmetic + carrier RTL** — the golden ALU (`golden_mul/add/qmul`), the
  tick (`golden_tick`), the seam plate, and the 120-node in-place machine, with a
  differential-vs-oracle simulation flow. Word-width analysis established W=16 exact
  (C¹⁵=−I / C³⁰=+I with zero overflow).
- **Programmable machine + language** — the register-ISA Lattice-Machine emulator and cost
  model, and the PRIME declarative equation-solving language, both on the verified golden
  engine.
- **First silicon — 2026-09-09** — brought the design up on an AMD Kria KV260 (xck26) from
  a bare board: toolchain install, synthesis/implementation, JTAG programming, and the
  PS-PL isolation bring-up. **C¹⁵ = −I verified bit-exact on the fabric**, all 120 nodes,
  against an independent simulation reference (1024/1024 captured samples).
- **Performance — 2026-09-09** — fmax measured two independent ways (silicon clock sweep +
  static timing), ~30 MHz single-cycle; pipelined to ~90 MHz on silicon (3×) with the
  correctness re-verified on the fabric at each step. Utilization ~10% of the part.

## Verification discipline
Every optimization was gated: an exact simulation oracle with a **negative control**
(a mutation that must turn the check red), then silicon re-verification against the same
reference. No result in `silicon/` is asserted without a matching capture.

The repository-local `silicon/captures/manifest.csv` pins the expected verdict for every
raw capture. `make reproduce` rebuilds the open-source results, re-evaluates that complete
capture set, and verifies the committed binary/evidence hashes. The original successful
Vivado and sweep transcripts are retained under `silicon/evidence/`.

## Note on precedence
A timestamped commit is reasonable evidence of priority, not a legal notarization. This
record is intended to mark authorship and hold a clean, reproducible chain of the work.
