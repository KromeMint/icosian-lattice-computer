# v0.9.14 failure audit — three unresolved 256-bit prime inputs

Parent checkpoint: b0a2c8c966cce8f3a37398a17e093dcb0703c18c.
This audit reran the six unresolved final neighboring-order residuals at
the same W=4096, L=1024 settings, without modifying any solver or proof cap.
The previous adaptive sweep used the same native solver and no time cutoff.
The audit stores the full channel ledgers rather than just outcome summaries.

For every residual: 28 single-phase NO_COLLISION, 33 nonredundant
pair NO_PROPER_FACTOR, 2 dependent pair channels COVERED_BY_SINGLE.
All 1524 lift gcd checks equal 1 per residual. Every pair has zero
nonunit rows and zero aliases. Each residual covers 29360128 ordered
single gaps and 34603008 paired coordinates, 63963136 total logical
coordinates (not individually executed scalar operations).
All six completed UNKNOWN; summed solver time 31.193858 s.

| root prefix | neighbor residual bits | witnessed modulus bits | possible divisors at coupled CRT |
|---|---|---:|---:|
|9856995000|247,181|84|70121406194549|
|1081615471|219,243|51|846635701011985950205837|
|1041477248|253,237|22|363342809121592781657927709887464|

The certificate cap is 4096 candidate divisors; discrete sign grouping
reduces each root to four residue classes. Approximate additional
certified modulus widths to fall within cap, assuming four classes:
34,68,97 bits. These are not factor-width requirements or impossibility
bounds. The prior fold cap of 12 residuals was not reached (5,3,2).
No recursive node-cap or timeout was reached. Actual prime factors
of failed residuals are not determined by this negative evidence.

The tested lift is a smooth exponent M=lcm(1..W), with orbit contraction
r/gcd(r,M). A single-phase noncollision up to L² implies that the
corresponding contracted projective phase order modulo every prime
factor of the residual is beyond that scan range. Pair noncollision
likewise implies no nonunit pair difference in the tested rectangle.
No universal limit or 50% asymptotic recovery rate follows from these
six selected samples. The next task is an adaptive, source-coupled
phase/period expansion, not changing the screening verdict or merely
increasing the CRT divisor-enumeration cap.

Reproduce: `PYTHONPATH=../v0.9.12-sewn python audit.py`.
