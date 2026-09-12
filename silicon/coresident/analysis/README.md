# Carrier structure & scaling analysis

Reproducible analysis of the 120-icosian carrier's structure, growing out of the co-resident CROSS
audit. Every script is self-contained — it needs only `machine_init.hex` (the 120 vertices) in this
folder — and defines the tick `C = g5·q·g6` and the golden-field arithmetic at the top, matching the
RTL verbatim.

## Writeups
- `fiber_loop_incidence_grammar.md` — the two transverse loop systems (H30 tick-loops, H6 g6-fibers),
  the 20×4 incidence grammar (3 patterns), tick-invariance across all 480 valid ticks, and the proof
  that the carrier is a **9-class association scheme** (valencies = the latitude ladder).
- `structural_backprop.md` — on this substrate the whole backward pass (channel + gradient) is
  structural, and the backprop adjoint is the Galois fold (= the inverse plate = `golden_seam`).

## Scripts
```
python3 fiber_incidence.py           # 20x4 fiber x loop incidence matrix + the 3-pattern grammar
python3 grammar_invariance.py        # the 2/6/12 partition is invariant across all 480 valid ticks
python3 assoc_scheme_test.py         # Bose-Mesner closure -> 9-class association scheme, 0 violations
python3 reversible_backprop_demo.py  # no-storage reversible backprop; structural grad == finite-diff
python3 map_layer_native.py          # same on the native golden-field quaternion multiply; adjoint = fold
```

All results are measured; each writeup keeps an explicit measured-vs-design line.
