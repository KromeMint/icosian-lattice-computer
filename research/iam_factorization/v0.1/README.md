# IAM factorization probe — direct versus triangular multiplier

A small, deterministic test of the v0.4 nonlinear backend retained in v0.5
and the v0.5 differential fused/goal backend. Use the v0.5 source package:
https://github.com/KromeMint/icosian-lattice-computer/tree/main/research/iam_boolean/v0.5

From this directory run with the path to the extracted v0.5 Python sources:

    IAM_ROOT=/path/to/iam_boolean_v0_5 python3 -B iam_factor_probe.py
    IAM_ROOT=/path/to/iam_boolean_v0_5 python3 -B iam_factor_triangular.py

The generator selects distinct random primes with a fixed RNG seed; it
passes only their product and factor width to the solver. Independent
trial division supplies the exact ordered-pair model count (2) and every
recovered witness is checked by multiplication. Widths impose odd,
balanced factors with most significant bits set; no other factor
information is passed into either circuit. Both experiments use matched
500k work, 100k node, 100k cache, 4096 count-bit budgets.

Direct encoding: a column compressor of partial products with full and
half adders. Triangular encoding: fix low product output phases as the
columns are formed. For odd p and q, p0=q0=1, the unknown q_i occurs
linearly in column i. Set q_i to the known output bit XOR the parity of
all other terms (including incoming carry). Then propagate the complete
carry. Once all k low product bits are imposed, constrain q's high bit
and the remaining high product bits. This enforces exactly q = N/p in
the requested factor widths, not just a modular collision.

The direct encoding completed at 4–8 bits per factor; triangular encoding
completed at 4–12. Both v0.4 and v0.5 attained the same limits, and the
13–16-bit triangular examples exhausted the matched budgets. The principal
gain is the triangular reduction of free input variables, not a demonstrated
general factorization advantage of the signed quotient. Trial division is
only the independent reference; it is much simpler for these small inputs.
No hardware timing or cryptographic-scale result is claimed.

Raw results include all completed and budget-limited cases. This is a
standalone experiment; the existing compute repository was not modified.
