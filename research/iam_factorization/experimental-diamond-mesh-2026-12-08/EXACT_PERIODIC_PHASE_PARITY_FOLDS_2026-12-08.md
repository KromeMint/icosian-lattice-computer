# Exact periodic score sewing and parity folds

These are implementation reductions for the existing exact compiled dual-rectangle relation collector. They are not new number-theoretic information, and their acceptance remains certified by the original modular square identities.

## 1. Periodic score field

For each local root incidence (j0,period P,weight w), the sieve adds w at j congruent to j0 mod P. The root powers contribute additional incidence events at their exact lifted periods. Let T be a common multiple of selected event periods, constrained to a modest tile length, and define

    tile[k] = sum_{events with period dividing T} w*[k=j0 mod P].

For every integer j, selected contribution equals tile[j mod T]. Thus repeating this tile and applying the remaining events directly gives exactly the original score vector, including all selected prime-power levels and any all-sites event (period 1). The addition uses the same unsigned 16-bit representation as the prior implementation, so equality holds even as arithmetic modulo 65536; valid factor acceptance does not depend on score overflow or heuristic quality. This does not claim exact smoothness selection: the inherited logarithmic score/threshold is a heuristic and every accepted relation is independently verified.

The implementation selects a bounded tile period using lcm of available small-prime/power periods, copies the tile across the interval, then applies unsewn incidences. Root phases and signed CRT family order are unchanged. VERIFY_TILE compares every complete score vector against the direct scalar incidence update.

## 2. Packed candidate rank

For each consecutive block of 32 u16 scores, produce a mask whose k-th bit is 1 iff score[k]>=cut. This is exactly the scalar prefilter; the implementation uses AVX-512BW when supported, AVX2 or scalar fallback. Visit the set bits in increasing order and apply the unchanged final threshold. VERIFY_MASK compares each mask to the scalar test. VERIFY_BLOCK checks that interval-prefilter skipped points would also fail the previous estimate.

If accepted candidate sites are j_0<...<j_(a-1), store a bitvector W of membership, and for each occupied word w store the rank B_w of its first set bit. Then the exact candidate array index for site j with membership bit set is

    rank(j)=B_floor(j/64)+popcount(W_floor(j/64) & (2^(j mod64)-1)).

Absent bit: no candidate. This gives exact incidence lookup without an integer location array the length of the interval. The rank formula counts earlier set bits inside the same word; no duplicate candidate hypothesis is created. VERIFY_MASK checks the rank against a full direct index map.

Independent public verifier: iam_periodic_phase_parity_verifier_2026_12_08.py. 400 randomized full score-array and packed rank tests passed. The C++ verified build also compares Gray roots and block bounds. Complete matched single-worker factor tests at 128,160,192 bits retained all stats and exact witnesses. Wall time is not universally reduced: compact rank lookup adds overhead to the extraction stage on some sizes. At the 280-bit matched 8,000-family configuration sample, old elapsed 4.335 s, new 3.094 s; candidate-selection stage aggregate 4.97764 -> .356269 s. Different thread scheduling means the sampled family prefixes and raw counts varied slightly. Stage timers include waiting on shared locks and are not isolated CPU timings.

## 3. Sparse parity contraction

Let R_i be a row of prime-exponent parities over GF(2) for a closed relation. A dependency is exactly a selection vector x satisfying XOR_i x_i R_i=0.

For a column c with support S, select a pivot a in S. The column equation forces

    x_a = XOR_{i in S except a} x_i.

Substituting this equation into all other columns removes the pivot variable and column c. For each i in S except a, replace R_i by R_i XOR R_a; other rows unchanged. A degree-one column forces its only row coefficient to 0. The pivot contraction is a bijection between the original dependency space and the contracted dependency space, because the removed variable is uniquely recovered by the displayed equation. This works for degree two, three, or higher; limiting degrees and choosing short pivots merely control fill.

Track every replaced row using a provenance DAG: the replacement stores the two prior row ids and denotes their XOR. During expansion, toggle selected core nodes and process the DAG in reverse creation order, XORing into its children. Repeated provenance paths cancel in GF(2); neither duplicate paths nor exponential raw tree expansion are required. Original closed-row selection bits are then handed to the unchanged exact factor-witness verifier.

Independent exhaustive nullspace comparison on 400 small random parity matrices passed. In the first C++ experimental batch filter, low degree 1/2/3 contractions reduced the 192-bit successful matrix from 6819 rows x 6887 columns to 5736 x 5704; factor recovered. First run at same previous 256-bit N: 86.3545 s versus 136.279 s previous compiled run (different public interval/config and implementation); this is not an isolated optimization comparison. Crucially the initial sparse scheduler attempted a premature matrix: at 31600 closed rows, its 28.5589 s batch found no factor; at 32238 rows, its 28.9832 s batch found a factor. This repeated effort must not be called nonredundant.

## 4. Rank-guaranteed scheduling

Compute each closed row's sparse parity list once, and retain it. Maintain the set U of all coordinates appearing with odd parity in at least one row. If R is the number of closed rows, their span has dimension at most |U|. Therefore

    R > |U|

guarantees a nonzero dependency by dimension alone, without a speculative dense solve. It does not guarantee a nontrivial factor, and dependencies can exist earlier than this sufficient condition. The strategy deliberately waits for this bound rather than repeatedly trying early. If a batch has only trivial factor witnesses, collect additional rows before retrying. The new filter also experimentally contracts degree up to five when its pivot-fill estimate (d-2)*row_length <=48 for d>=3; exact elimination proof unchanged.


### Matched 256-bit revisit

Same previously benchmarked integer:

    N=91141801394037795707729180007166492276087742672266179984451922493919393579807
    p=282018420312053348060662391622770767721
    q=323176767294807918780492388808444042567

Both sparse runs used the same public configuration (multiplier 1, factor-base bound 800000, halfinterval 262144, LP scale 24, cap 2500000, double LP, compiled method 4, eight workers). The first sparse scheduler tried two batches; the rank-guaranteed scheduler waited for R=31749, |U|=31748, then performed exactly one batch. The final degree<=5 filtered core had 28192 rows x 28175 columns, 1,527,300 nonzero entries, 672 forced rows, 5648 merges, 1.08972 s sparse phase, 27.7849 s whole dependency batch. The successful factor was recovered on the second dependency.

| Method | Main engine s | Notes |
|---|---:|---|
| Old 256 compiled baseline |136.279|Earlier configuration, halfinterval 65536|
| First sparse scheduler |86.3545|Same new config as next row, two batches|
| Rank-guaranteed scheduler |57.7835|One batch, second dependency succeeds|

All inputs to executable were N and public config; this is a revisit of a previously factored fixture, not a new holdout. Different scheduler changes stopping counts and the wider interval differs from the historical configuration. No isolated attribution for full 136->58 s improvement is claimed. Process wall 58.109 s for final revisit; no tuning time charged for that specified config. Original factor certificate checked exactly, and independent prime tests passed.

    X=49016866871167509125676458915917551342363519203645464771642802946747004276241
    Y=36097808461732793174965687542904951427490772693444489798837297199888513506734

X^2=Y^2 mod N. The gcd of X-Y or X+Y with N gives a proper factor; both factors multiply exactly back to N. No duplicate raw relation accepted (duplicates=0).

The 27.78 s batch is now nearly half of the main-run time. Dense dependency work, not merely phase-address traversal, remains a practical bottleneck. The next implementation target is smaller/sparser core elimination and reduced lock waits, while preserving the exact provenance certificate. No few-second 256-bit result achieved.
