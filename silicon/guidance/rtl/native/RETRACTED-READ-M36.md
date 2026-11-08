# ⛔⛔⛔ THE RTL IN THIS DIRECTORY IS RETRACTED. READ M36 (commit) BEFORE USING ANY NUMBER.

`native_tick.sv` multiplies raw ℤ[φ] limbs with no normalisation. Measured on the codebook:
`|g5|² = |g6|² = 4`, so **every tick multiplies the norm by 4 and the limbs by 2**.

```
tick  0 -> max|limb|          2   (2 bits)
tick  6 -> max|limb|      4,096  (13 bits)
tick 11 -> max|limb|  8,388,608  (24 bits)  <- OVERFLOWS W=24
tick 12 -> max|limb| 16,777,216  (25 bits)
```

**At W=24 it overflows in ~12 ticks — less than half a revolution. It cannot run an orbit.**

The synthesis numbers taken from it (M34: 195,548 LUT / 13,824 FF / 0 DSP / 195.2 MHz /
2-cycle latency; M35: the width sweep) are real measurements *of this module*, but the module
is incomplete, so **the comparison against `kepler36` is not valid** and its ratios must not be
quoted.

The correct form is the one the architecture has specified all along: **(label, φ-exponent)** —
the label advances by a *permutation* ("32 LUT at any plate count; the permutation IS wires")
and the scale advances by an *exponent add*. Both bounded. That is cheaper than this, not
dearer.

⛔ **Synthesis reports area and timing for whatever you give it. It has no opinion about whether
the thing computes an orbit.** A clean FF gate, zero DSP and a good fmax told me nothing about
correctness, and three milestones were written off them.
