# IAM v0.9.2 — width and resource frontier results

## Provenance and protocol

The predecessor v0.9.1 is frozen at f5a0e804350269dddc79f89e569251941ed441e4.
Source and original public sample budgets were committed at
fb7f67cfb9bcb8c2ea28b89507b0c1a91439e575 before benchmark execution.
The first launcher failed immediately (missing GNU time), before any
solver ran; b969008bec7b456fa228be4e1bf303db92ebe9b2 records the harness-only
amendment. No solver or sample changes. The expanded 99-bit budget and
first four raw results were committed at a34f89e6c5ace08129113ce6fd11596eb086d4a1
before the extension ran, and before the witness reveal.

Random distinct balanced prime pairs are selected conditional only on
non-smooth p-1,p+1,q-1,q+1,q-p (threshold in public manifest).
No rank-based rejection. The solver receives N and public caps only.
The witness digest in blind_inputs.json matches the subsequently
revealed witness file. All runs sequential; Python/libgmp, 7 GiB
virtual-address-space limit, exact packed arithmetic only.
Peak RSS from wait4 and solver wall times are single-run measurements.
See environment.txt, raw JSON, and audit logs.

## Fresh trials and budget extension

| Case | N bits | Public N | Gap budget | Outcome | Factorization | Solver s | Peak GiB | Tiles |
|---|---:|---|---:|---|---|---:|---:|---:|
| rough_42x42 | 83 | 9090553202619619326115789 | 3,015,054,427,804 | FACTOR | 2896290182119 × 3138688677931 | 27.171 | 2.160 | 1 |
| rough_44x44 | 88 | 157762058778014100277502279 | 12,560,336,730,280 | FACTOR | 10910886222209 × 14459142508231 | 52.129 | 3.891 | 1 |
| rough_46x46 | 91 | 2029902543160007054807928181 | 45,054,439,771,903 | FACTOR | 40320804928697 × 50343800098973 | 65.760 | 4.621 | 1 |
| rough_50x50 | 99 | 546417474965129894023117288693 | 4,398,046,511,104 | UNKNOWN_GAP_BUDGET | — | 36.866 | 2.984 | 1 |
| rough_50x50_extended | 99 | 546417474965129894023117288693 | 17,592,186,044,416 | UNKNOWN_GAP_BUDGET | — | 115.888 | 5.045 | 2 |

For every successful result, the audit checks the exact recovered
product, primality of both generated factors, first rank, and gcd
(F_L,N). For every completed UNKNOWN_GAP_BUDGET, it independently
checks that the first rank exceeds the covered prefix. The extension
is a budget escalation on one existing input, not a fifth distinct
fresh input. Actual number of tiles visited depends on closure location.
A planned full public bound does not mean the entire bound was evaluated
after a factor was found.

## Post-run rank diagnostics (not engine inputs)

| Case | rho(p) | rho(q) | First rank | Public full bound |
|---|---:|---:|---:|---:|
| rough_42x42 | 2,896,290,182,118 | 3,138,688,677,930 | 2,896,290,182,118 | 3,015,054,427,804 |
| rough_44x44 | 5,455,443,111,104 | 14,459,142,508,230 | 5,455,443,111,104 | 12,560,336,730,280 |
| rough_46x46 | 2,240,044,718,261 | 8,390,633,349,829 | 2,240,044,718,261 | 45,054,439,771,903 |
| rough_50x50 | 342,623,613,923,449 | 199,350,487,225,617 | 199,350,487,225,617 | 739,200,564,775,982 |

## Known-input memory control

Same 79-bit N=328331064839061196352267, same full public bound
573001801777, same first gap 289,264,429,309 and exact factors.
Not a new blind recovery.

| Version | Width | Tiles | Time s | Peak KiB |
|---|---:|---:|---:|---:|
| v0.9.1 | 756969 | 1 | 17.612731 | 1117284 |
| v0.9.2 | 262144 | 5 | 16.329733 | 330692 |

Peak reduction 70.40%; v0.9.2 reached
289,264,429,308, greater than four width-squared blocks.
This is an end-to-end single-run comparison of the two kernels,
not controlled repeated statistical timing. The v0.9.1 value comes
from its published native79_full_streamed.json; v0.9.2 uses wait4.
The new algorithm deliberately reduces width and reuses the
packed coefficient string across windows.

## Actual limit

For the 99-bit input the full public bound is 739,200,564,775,982; the actual
first rank is 199,350,487,225,617 (known only after completion).
Expansion uses width 4,194,304, tile rows 2,097,152, and planned
coverage 17,592,186,044,416. The extension examined
17,592,186,044,416 gaps (2.380% of full bound).
A balanced full-bound s=27,188,244 would require roughly 12.76 GiB
for packed A+B+C alone (84-byte slots), exceeding the address-space
guard even before GMP allocations. The extension's tiled geometry
would require 85 tiles to exhaust H. We did not attempt
a full 99-bit search or OOM test. No mathematical breakdown or
universal bit-size ceiling follows from these measurements.

The next scaling constraint is now the count and cost of exact
convolution windows. Reducing coefficient width or splitting the
coefficient axis and accumulating partial exact convolutions can
bound memory further, but increases repeated work. Full coverage
still has exponential bit complexity. No P=NP, polynomial-time
factoring, or conventional factorization-record claim.
