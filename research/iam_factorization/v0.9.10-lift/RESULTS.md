# v0.9.10-lift results (2026-12-08)

Frozen source and inputs committed before the benchmark:
5de8513e158569598d7357ba2dc0876bb803ab1b.
One old-sample smoke test preceded that commit. No target-specific
phase choice. All 21 paired trace classes in frozen order. The fresh
batch uses first-accepted rough semiprimes, the selection requires
nontrivial residuals after excluding primes through 512 from p±1,
q±1 and q-p; wide samples use threshold 2^18. Truth commitment in
inputs.json, witness file revealed for small audit after small trials;
the wide solver never accesses this file. All prior versions frozen.

## Small batches

M=lcm(1..256). Rectangle W=64 (4096 logical positive pairs per
carrier pair); diagonal matched: 4096 equal-coordinate pairs;
diagonal axis: 64 equal-coordinate pairs. Terminal diagonal reference
has fewer seed stages (all rectangle wins are actual rectangle wins).

| Batch | Rectangle | Diagonal 4096 | Diagonal 64 | Rect exclusive | Diag exclusive |
|---|---:|---:|---:|---:|---:|
| 64 former rough 47–48-bit | 45 | 25 | 0 | 20 | 0 |
| 64 fresh rough 47–48-bit | 45 | 30 | 0 | 15 | 0 |

Observed total solver times (seconds; concurrently with wide run):
replay rectangle 7.891, matched diagonal 7.579, axis diagonal 1.826;
fresh rectangle 7.936, matched diagonal 6.863, axis diagonal 1.802.
Equal logical caps are not equal wall time or proven asymptotic work.
On the old batch 14 rectangular wins were new relative to v0.9.9's
original-eight arm control. Ninety witnesses with i!=j; none is
a coincident individual identity return at a matching component.
All 90 independent full quaternion witness gcds verified, all
successful factor products match the respective prime truths.
5,833 folded row identity comparisons and 368 complete recursive
rectangle comparisons, including 95 full-alias refinements.

Example fresh id rough48_2, N=92860630669253, pair 4, (i,j)=(61,15).
p=9481789, q=9793577. Matched embedding phi=8939885 in F_p:
both lifted orders 4177 (exact post-run order audit). Thus the
relationship index is 4177 and (64+1)^2=4225>4177, with both orders
>64. The diagonal 4096 budget failed; the non-identity relative
return recovered the proper factor. See witness_audit.json,
nonreturn_audit.json and nonreturn_log.txt.

## Wide resource and coverage tests

Frozen wide protocol: envelope 2^16, axis 2^14, 21 pairs, per-input
120-second timeout. Fresh 143-bit and fresh 191-bit both hit TIME_LIMIT
(120.103 and 120.105 s). No completed-width claim for these timed out
processes. The remaining known-control runs under this exact protocol
were interrupted/not completed when changing to the smaller cached
diagnostic, so they are NOT additional unknown-at-cap results.

Exploratory post-preregistration optimization: cache all 33 distinct
trace/conjugacy classes and reconstruct a formal norm-one plane at the
terminal trace. Replays all 64 fresh small outcomes and exact 45
coordinate witnesses. With envelope 2^16 and axis 2^12, all 21 pairs
completed on four wide targets, each 21*4096²=352,321,536 logical pairs.
No full aliases and no proper gcd. Timing includes geometry, lifts,
folding and gcds; concurrent workloads for some runs.

| Target | Bits | Status | Seconds |
|---|---:|---|---:|
| Fresh rough144_0 | 143 | UNKNOWN | 29.660 |
| Fresh rough192_0 | 191 | UNKNOWN | 36.987 |
| Known135 | 135 | UNKNOWN | 27.875 |
| Known192 | 192 | UNKNOWN | 38.495 |

No new wide factor. No evidence of polynomial-time factorization or
hardware acceleration. The proven relation index and the off-diagonal
witnesses explain the new coverage; the experiments do not prove that
all large-input relationship lattices are short enough to reach.
All wide cached ledgers and timeout records retained.

Next: selective exact multi-axis rank contraction, adaptive width
based on public geometric invariants, and reducing trace-cache/packed
convolution cost. Do not extrapolate small-batch coverage to 192 bits.

The two combined small raw logs were split losslessly into ordered
eight-row shards. reassemble.py verifies the original SHA-256 hashes.
