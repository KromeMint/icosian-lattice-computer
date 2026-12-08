# v0.9.4: recursive prime-rank atlas results

Predecessor v0.9.3 frozen at bd4387b7f21986c119b1c7fd0aae86cc80dcf9e3.
Source, public inputs, budgets, scales and witness commitment
preregistered at a8b5912834e02f6a1f9304d475901ecfceba32cb.
All source checksums remained unchanged.

| Case | Bits | Outcome | Total solver s | Peak KiB | Final atlas |
|---|---:|---|---:|---:|---:|
| old111 (known replay) | 111 | UNKNOWN_LIFT_BUDGET | 83.511 | 3515376 | 1600 |
| fresh56x56 | 111 | UNKNOWN_LIFT_BUDGET | 80.787 | 3515256 | 1600 |
| fresh64x64 | 127 | UNKNOWN_LIFT_BUDGET | 94.625 | 3946516 | 3200 |

All runs completed normally with final prefix 4398046511104
at final scale and earlier prefixes as recorded in JSON.
Both fresh inputs were generated conditionally on the specified
non-smoothness thresholds only (2^20, 2^24), not rank.
The known control is not a fresh trial. No IAM factors recovered
in this policy. Every reported prefix independently verified
after both policies stopped, using independently determined
original prime ranks.

| Case | True first lifted rank (all visited atlas counts) | Final prefix |
|---|---:|---:|
| old111 | 719980119916951 | 4398046511104 |
| fresh111 | 74122870774627 | 4398046511104 |
| fresh127 | 2085871838341661 | 4398046511104 |

The recursive seed updates were exact, but in these examples the
first contracted rank stayed unchanged while the atlas enlarged.
All cross-shell numerical carry prefixes in these wide runs were
zero, owing to large shell quotient t; old exclusion constraints
remain true. The previous window scans added cost: the old control's
terminal fold took 45.116 s of total 83.511 s; atlas extension at
that terminal shell took 0.041 s. The 30-bit cycle grouping is a
public policy, not forced by IAM geometry. Small-input verification:
70 exact seed transitions, 1686 recursive lifted window/transport
comparisons, 19999 complete classifications and 1300 bounded variants.

The separate v0.9.5-envelope retest uses these same two still-sealed
fresh inputs, not a new sample, and was preregistered after all three
v0.9.4 runs but before the witness reveal. It replaces atlas count
with a complete period envelope tied directly to width and only
folds once at the terminal scale. See ../v0.9.5/RESULTS.md.
