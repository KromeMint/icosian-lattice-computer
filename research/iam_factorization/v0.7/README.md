# IAM factorization v0.7: simultaneous signed residual lattice and deeper-fold recovery

Parent checkpoint: v0.6 and preregistered random 52-bit-factor tests in commit 28383e5dac0d3ebe112b116ca21e33f6089760ec. This checkpoint separates two developments: (A) an exact joint residual support prefilter; (B) deeper CRT folding of the unchanged v0.6 blind weighted scan. The large-case recovery is from B, not from any unproven geometry-based exclusion. All experiments are software, not hardware acceleration, and establish no polynomial factoring bound or P=NP result.

## 1. Unimodular signed residual theorem

Let p,q be positive odd factors; p<=q and N=pq. For adjacent reduced ratio boundaries a/b<c/d, where bc-ad=1, let U=bq-ap and V=cp-dq. In the closed gap a/b<=q/p<=c/d, U,V>=0. These are differences of the underlying cofactor strings, not absolute-value-only residues.

The map from (p,q) to (U,V) has matrix [-a,b;c,-d] and determinant -1. Its inverse is exactly p=dU+bV, q=cU+aV. Therefore gcd(U,V)=gcd(p,q), and the product norm is

    F(U,V)=cd U^2 + (ad+bc) U V + ab V^2=N.

Its binary quadratic discriminant (ad+bc)^2-4abcd=(bc-ad)^2=1. The form is split, not a proof of a new hard quadratic-form problem. Nonnegative integral solutions with the width and ratio bounds are equivalent to factor pairs. Both inverse coordinates must be retained.

For the mediant (a+c)/(b+d), the signed comparison is U-V=(b+d)q-(a+c)p. Left child has coordinates (U,V-U), right has (U-V,V). Each map is an integer determinant-one shear with inverse obtained by adding the subtracted coordinate. Equality lies on the shared boundary; either closed child is valid and deduplicated at extraction. This is an exact addition/subtraction traversal of the Stern-Brocot ratio lattice.

## 2. Joint support and safe interval clipping

For clipped ratio t in [l,r] inside a gap, p=sqrt(N/t), so U(t)=sqrt(N/t)(bt-a) is nonnegative increasing and V(t)=sqrt(N/t)(c-dt) nonnegative decreasing. Bounds use exact rational squares N(bt-a)^2/t and N(c-dt)^2/t, integer floor/ceil square roots. No floating point is used for support.

For any modulus M, enumerate all residue product pairs P,Q with PQ=N mod M (and odd P,Q if M even), map to (u,v)=(bQ-aP,cP-dQ) mod M. The determinant is a unit over every modulus, so the map is bijective. A residue u intersects integer interval [Ulo,Uhi] iff u+M ceil((Ulo-u)/M)<=u+M floor((Uhi-u)/M). Likewise for v. Keep their intersection endpoint intervals; since inverse coefficients are positive, both p and q and F are monotone on the nonnegative rectangle. Eliminate only when the width or norm N is outside the corner interval. Any true solution lies inside that rectangle; thus no false negatives. Conversely a nonempty rectangle test is not sufficient to certify an integer solution.

For each weighted atlas center, its closed ratio cell is split at neighboring mediants. Use joint support for each half, at lifted modulus sM for scale s in {1,2}; project to x=(mp+nq)/s mod M only after clipping both residuals. The lift is needed for integer division by 2. If neither half survives, remove the cell. Otherwise take the enclosing surviving ratio interval and union the projected x residues, intersect with the exact native dyadic lanes. This is a conservative plan. It preserves every true factor; any false positives still require the unchanged exact square and two-cofactor certificate.

Tests: 280 exhaustive factor-set comparisons, 6929 half-cells, 5430 empty joint supports (including empty integer rectangles), 198 child inversions; separately 420 full weighted-atlas scan comparisons, old 931 nonempty mean cells and 1134 mean positions, new 774 cells and 977 positions, all exact expected factor sets retained.

### Large-input limitation

At Q=63, the three large cases had 916,1393,1158 half-cells. For each M=120,840,9240, every original modular pair survived the rectangle and norm corner bounds. The projected overlap plan is byte-for-byte equivalent in active mean interval/lane/index contents to v0.6: 459,697,580 active cells. No large-case elimination/speedup claimed. This is the actual obstruction: residual intervals are too wide relative to these periods. A larger joint-period search must avoid materializing a combinatorially large Cartesian product.

## 3. Actual H24 carrier

The existing exact golden-pair quaternion carrier supplies the 120 vertices arranged in four H30 cycles. The rational-coordinate H24 subgroup has order 24; exact left cosets gH24 partition 2I into five 24-vertex sets. For V_u,V_v labeled by U mod120 and V mod120, equality of left-coset labels iff V_u^{-1}V_v belongs to H24. This follows directly from the definition of left cosets. All 14400 ordered pairs passed the test, using the full exact quaternion product. These are five cosets of one H24, not five conjugate subgroups.

The actual U,V certificates for all three 104-bit cases are recorded in overlap_native_witnesses.json. All three happen to lie in different left cosets from each other within their respective pair (relative overlap outside this H24). Forcing the two coordinates to share a coset would discard all three valid solutions. No such restriction is used. The geometry is a verified address/partition representation, not an established arithmetic rejection criterion.

## 4. Deeper-fold experiment and successful blind recovery

Same paired projection and progressive search code as v0.6, promise=False, Q=63, 24 prime masks, e=64, base_index=1024, identity=False, index cap 2^35, span cap 2^44, 500000 square checks, 100000 windows. Changed fold maximum 4 -> 6 and dense-lane fold threshold 100000 -> 16384. Run in parallel, with a progress-only print at each wave. No witness values read by runner.

A CRT refine r+h*j intersects x=s mod l by j=(s-r)h^-1 mod l for l coprime to h. Result lanes disjoint, exact, and all periods retain 120 divisibility. Allowing more/premature refinements reduces quotient indices at the cost of more lane creation, setup, and per-lane masks. The index metric counts work after folding, not all setup/computation cost. No guaranteed speedup.

| Case | old status | old index work | new status | new index work | new checks | old s | new s |
|---|---|---:|---|---:|---:|---:|---:|
| random A | FOUND | 33761376257 | FOUND | 21380945661 | 16735 | 48.29 | 106.95 |
| random B | FOUND | 29688435302 | FOUND | 17920203574 | 13010 | 45.88 | 110.76 |
| rough unresolved | UNKNOWN_INDEX_BUDGET | 34359694638 | FOUND | 20852778406 | 16370 | 58.24 | 113.89 |

A, B reductions 36.67% and 39.64%; hard case recovery consumes 39.31% fewer indexed positions than previous incomplete attempt. Wall time increased; old/new runs overlapped different concurrent workloads, so not a controlled timing comparison. Index counts and statuses are exact. Recovery succeeds under the unchanged original budget; old unknown logs remain at v0.6. Winning hard weights 9:7, signed y=-12007449297589; x=29485918729008472. Exact factors 3274879031078987 and 4213989454043723. All three certificates rechecked against original certified witnesses, arithmetic inversions, exact counters, and caps. The two-coordinate plan is tested independently and produces the same active lanes for these inputs, but the large benchmark runs use the unchanged v0.6 planner; the measured gain is folding policy only.

## 5. Reproduction / preservation

Standalone source dependencies are copied from v0.6 and exposed individually. From this directory, run verify_overlap.py, verify_overlap_plan.py, overlap_audit.py, run_fold.py 0/1/2. Run verify_bench.py to validate saved benchmark traces against v0.6 witness files and original logs (supports raw or compressed). Full window logs are in logs/ with SHA-256 manifest; no omitted unknown outcomes. The next target is the cost of deeper folding — reuse shared period templates and develop a support-sensitive cost policy, with controlled sequential timings. Do not infer complexity improvements from three cases.
