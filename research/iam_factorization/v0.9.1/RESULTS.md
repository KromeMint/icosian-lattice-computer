# v0.9.1 native fold verification and known-input replays

The earlier v0.9 known samples were replayed sequentially on the CPU, using the same public integers and bounds and the same optional GMP packed integer backend. Timings are single-run observations (not repeated controlled estimates). Raw comparison outputs are stored in baseline_replays.json (captured original replay stdout) and native*_streamed.json. No source reads the witness manifest.

| Input | Bound | v0.9 seconds | v0.9.1 kernel seconds | v0.9 peak KiB | v0.9.1 peak KiB | outcome |
|---|---:|---:|---:|---:|---:|---|
| 72-bit | 50228121121 | 21.302570 | 5.383532 | 412988 | 310060 | same first gap and factor |
| 79-bit | 4294967296 | 7.905558 | 1.228348 | 119700 | 103180 | same bounded no-collision result |
| 79-bit full public bound | 573001801777 | not run | 17.612731 | not run | 1117284 | factor |

The final 79-bit replay recovered 578528858617 × 567527548451 = 328331064839061196352267 at gap 289264429309. The full-bound width 756969 was computed only from N. Both recovered factors were rechecked by modular Fibonacci gcd and multiplication. This is a known-input recovery, not a fresh blind trial. The earlier 79-bit capped and 111-bit capped results remain in v0.9, unchanged. The 111-bit full-bound test has not been attempted.

Implementation history: the initial three-product golden convolution recovered the 72-bit case in 6.025290 s / 477396 KiB and reached the 79-bit cap in 1.494725 s / 151920 KiB. Initial memory was worse than v0.9. A packed two-lane/three-slot convolution reduced this to 5.877110 s / 413500 KiB and 1.378399 s / 131244 KiB; that version also recovered the full 79-bit case in 19.249393 s / 1479792 KiB. Direct ordered coefficient generation and window-only decode then gave the final results above.

Verification: all 14400 ordered endpoint reconstructions, 1440 directed shadow-overlap chords to ordered edges, 1600 modular fold/gcd checks, direct symbolic product evaluations, six Python/GMP/direct golden convolution comparisons, 2399 first-nonunit scans (2..3000 excluding multiples of 5), 19999 complete integer classification tests, 2500 bounded variants and ten same-family controls passed. Counts are computed rather than rounding 2399 to 2400. See fold_verification.txt and engine_verification.txt. The benchmark timings are kernel times; the new driver is separately regression-verified.
