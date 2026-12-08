# Fused positional score and exact root incidence extraction

2026-12-08. Continuation of EXACT_ROOT_INCIDENCE_BUCKETS_2026-12-08.md.

Given a factor base of distinct primes p_i, score at a coordinate j is the sum of root event weights (including small prime-power events), represented in the existing unsigned-short score. Partition i at a split index. The first pass emits high prime root incidences into exact spatial buckets; the base score still contains all low prime and small prime-power weights. In the previous bucket collector, high events incremented the score during emission, before candidate selection, and were revisited after the low division pass.

The fused variant performs no high score write at emission. In each spatial bucket it adds precisely its stored high contributions to the base scores, runs the same block score bound, vector mask and candidate threshold, and immediately extracts high-prime valuations for the selected candidates by revisiting that bucket's events. It completes low-prime valuation extraction in the usual second pass. Prime-power score events are unchanged, with the split constrained above 31.

For every j, all weights contributing to that coordinate are identical; addition order cannot alter the unsigned-short total (including its existing modulo-2^16 representation). Candidate selection therefore receives the same score and polynomial value. Fusing changes the temporal order, not the candidate set. For distinct primes p_i,p_l, writing Q=p_i^e*p_l^f*R with neither prime dividing R shows exact extraction of one valuation leaves the other unchanged. Thus high-before-low division gives precisely the same exponent multiset and residual as low-before-high. Negative sign is recorded before extraction. Relation identity uses exact exponent multisets and modular square verification; no change to graph/parity closure. The existing score is a heuristic selector, not a proof of smoothness, and the change does not claim otherwise.

A checked 32-family single-worker build verifies every fused score against direct root scoring; verifies Gray root phases, position bitmask membership and block cuts; verifies each implied exact division and absence of any remaining high-base prime. The independent integer-only verifier checks 250 polynomial score arrays and 17,567 selected valuations, including all-root cases, and the nontrivial square congruence witnesses below.

## Matched tests

Same 256-bit control as previous work; fixed 2,048-family single-worker samples:
| engine | seconds | accepted raw | candidates |
|---|---:|---:|---:|
| bucket | 4.36493 | 6563 | 68281 |
| fused split 8192 | 4.41024 | 6563 | 68281 |
| fused split 16384 | 3.94225 | 6563 | 68281 |
| fused split 32768 | 4.01373 | 6563 | 68281 |
| fused split 65536 | 4.18890 | 6563 | 68281 |

Complete 8-worker matched run on N=91141801394037795707729180007166492276087742672266179984451922493919393579807, config [1,800000,262144,24,2500000,1,4,8].
Previous bucket: 33.2156 s. Fused split 16384: 30.6891 s, recording exact nontrivial square witness:
    X=48086011067641877926413369809722890155740448296484471079110895815084521895119
    Y=14222563236612235032561550202295337572709866496478830257358871536929469885000
    p=282018420312053348060662391622770767721
    q=323176767294807918780492388808444042567
Verify X^2=Y^2 mod N, gcd(X-Y,N) and gcd(X+Y,N) are the two factors, and p*q=N.

Second 256-bit matched case N=73737894218124835249869978660815957280974179593828910364433185877617770734811; config [31,500000,131072,24,2500000,1,4,8].
Previous bucket: 25.1178 s. Fused split 16384: 26.7566 s (slower). Exact witness:
    X=25430254539554576806056982775619531642835034628417796988887673095865020783762
    Y=47593334301041262675787330637237257456932899246905612284640955944417315752009
    p=292190469558673084956396212828776779061
    q=252362420750749207777837749987306060751
Both runs use the same config as their previous bucket control, no factor phases supplied. Matrices differ slightly because of multithread collection order. These two results justify retaining both paths, not a universal fused speed claim.

Multicore 8,000-family samples using both existing N-only configurations:

| N prefix | engine | seconds | raw |
|---|---|---:|---:|
| 91141801 | dual_wedge_bucket_closure | 2.77244 | 26061 |
| 91141801 | fused_16384 | 2.44311 | 26047 |
| 91141801 | fused_32768 | 2.35347 | 26180 |
| 91141801 | fused_65536 | 2.28776 | 26071 |
| 73737894 | dual_wedge_bucket_closure | 1.09136 | 9435 |
| 73737894 | fused_16384 | 1.25465 | 9405 |
| 73737894 | fused_32768 | 1.35450 | 9390 |
| 73737894 | fused_65536 | 1.34601 | 9405 |

The 8,000-family sample selected fused split 65536 for the larger interval and original bucket for the smaller interval. A full large-interval replay with fused split 65536 then solved in 30.0612 s engine (30.3602 s wall). This is 9.50% below the previous 33.2156 s measured bucket run; 17.76% below the earlier 36.551 s record on the same fixture. Its new exact square witness is
    X=84182946585216642145720139304120291217563870787868093085070773838835373104058
    Y=5610380067757818978715474023524633514526423261673869802745030998074718239968
with the same p,q as the first 256-bit case. All three witnesses checked by the independent verifier. This is a sample-guided selection, not a proof that the split is optimal or a new default for every input. The smaller interval retains the previous 25.1178 s measurement; the fused path was not universally beneficial. Few-second target unresolved.
