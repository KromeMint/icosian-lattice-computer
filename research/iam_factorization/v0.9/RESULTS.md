# IAM v0.9.0 — completed preregistered baseline

Source and public test inputs were committed before the blind benchmark at [a6ae480c7ed117dacde95d74cfa2ab07bf4b54aa](https://github.com/KromeMint/icosian-lattice-computer/commit/a6ae480c7ed117dacde95d74cfa2ab07bf4b54aa). No v0.8 file changed. Witness digest, sample selection and all resource limits are in protocol.md and blind_inputs.json. All six fresh samples and the separate known control are retained.

Environment: CPU software; Python 3.12.16, x86_64, optional libgmp packed multiplication. SymPy 1.14.0 used only for input generation and witness replay. Elapsed times are individual measured runs, not controlled comparisons with other factorization algorithms.

## Fresh random non-smooth results

| Factor bits | Composite bits | N | Status | Recovered factor | First certified witness gap | Seconds |
|---:|---:|---:|---|---:|---:|---:|
| 16 | 32 | 3361761943 | FACTOR | 53069 | 13267 | 0.004555 |
| 24 | 48 | 227044515832249 | FACTOR | 15361219 | 5120406 | 0.146010 |
| 28 | 55 | 28915919239384427 | FACTOR | 195832849 | 16319404 | 0.435443 |
| 32 | 63 | 8845341537508190401 | FACTOR | 2794005787 | 399143684 | 2.742105 |
| 36 | 72 | 2522864151294565978811 | FACTOR | 39189228269 | 19594614134 | 20.856523 |
| 40 | 79 | 328331064839061196352267 | UNKNOWN_GAP_BUDGET | — | — | 7.970658 |

**Five of five full-bound samples factored. Five of six fresh samples factored overall.** The 40-bit-factor case was explicitly capped and remains unknown. The old 111-bit input is a separate known, much more tightly bounded regression, also unknown. No external solver recovery is credited.

Largest successful sample: 2522864151294565978811 = 39189228269 × 64376469319. The gcd witness occurs at exact first nonunit gap 19594614134. The two individual primes have exact ranks 19594614134 and 21458823106. Fold width 224117; 224117 baby and 224116 giant direction evaluations, 87431 polynomial rows reached, and 64824 individual overlap checks. Elapsed 20.856523 seconds. A logical coverage prefix of 19594614133 before the first collision does not mean that many separate scalar operations were executed.

## Why the capped runs stopped

| Case | Covered gaps | Actual first nonunit gap (post-run only) | Full public-bound width |
|---|---:|---:|---:|
| rough_40x40 | 4294967296 | 289264429309 | 756969 |
| v0.8_frozen_budgeted | 16777216 | 28079224676761089 | 217499078 |

Both true first nonunit gaps exceed the preregistered bounds. The exact diagnostics use the revealed prime witnesses after the run, not as solver inputs. Do not tune a subsequent blind test to those witness-only ranks. The next research target is public-bound block scheduling and streamed multipoint evaluation, keeping the scalar proof and family fallback unchanged.

## Verification

- Complete classification 2..20000: 19,999 decisions, no false primes or factors; independent sieve and direct recurrence validate every claimed collision-free prefix.
- 2,500 randomized budget/partial-row tests; no incorrect decision.
- Ten same-family composite controls recovered; explicit inadequate-family-budget control remains unknown.
- All first 200 prime signatures and signed scalar periods verified directly.
- 2,500 random native scalar identity checks; inherited four H30 clocks and 360 row-address assignments verified.
- Independent exact polynomial arithmetic, packed backend and end-to-end Python/GMP agreement checks passed.
- Prior 1,136,821-direction theorem census and 99,999-integer classification census rerun successfully.
- Witness digest, exact seed replay, trial-division primality, all five non-smoothness conditions, recovered products and resource budgets independently verified.

Raw evidence: benchmark_results.json, benchmark_run.txt, witnesses.json, benchmark_audit.txt, verification.txt, prime_math_verification.txt, post_run_diagnostic.py/.json/.txt. No code or protocol was changed between preregistration and the fresh trial.

The earlier versions remain provenance. This result does not establish a new asymptotic factorization record, an efficient arbitrary-width factoring algorithm, or a hardware acceleration claim.
