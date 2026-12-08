# IAM v0.9.4 — recursive golden lift ladder

Standalone successor to v0.9.3, which remains frozen. See PROOFS.md.
The state U=phi^M is recursively raised by r/gcd(M,r) for each new
public small-prime rank. The phase and Fibonacci recurrence seeds
are obtained directly from U; each shell uses a larger folded
search window and a cumulative exact-exclusion ledger.

```sh
python verify_recursive.py
python run.py 4181 --backend gmp
python run.py N --max-width W --max-gaps B --backend gmp
python benchmark.py
```

The --cycles-cap (default 6) and --base-atlas (default 200) parameters
define a deterministic schedule grouped by 30 input bits. This is
an experimental policy; it is not a physical bit-to-tick theorem.
The explicit max-gaps is a lifted index cap at the final scheduled
scale, not the original Fibonacci gap. Every stage records M in
hex, the certified prefix, and the carried prefix. The original
witness index is a decimal integer in the JSON output. UNKNOWN
does not imply prime. For audit use the post-run scripts and
the precommitted schedules and witnesses. No factoring oracle is
called by the solver; external SymPy is only in generation/audit.
