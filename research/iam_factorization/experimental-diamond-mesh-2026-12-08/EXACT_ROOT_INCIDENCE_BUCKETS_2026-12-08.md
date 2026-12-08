# Exact reuse of sieve root incidences

2026-12-08. Continuation of exact rectangle-family relation collection and live parity closure.

For a polynomial Q(x) with root classes r1,r2 modulo prime p (possibly coincident, linear, absent, or identically zero), the score pass enumerates exactly the positions satisfying each class. A second pass previously repeated this incidence enumeration after candidate selection.

Partition the finite positional interval into disjoint integer buckets of size 2^b, starting at zero. For each prime index i at or above a selected split, store the pair (i,j mod 2^b) in bucket floor(j/2^b) at each root incidence j, suppressing a second occurrence when the two root classes coincide. For all-root polynomials emit one incidence per position; for absent roots emit none. The packed encoding (i << b)|(j mod 2^b) is injective when i<2^(32-b); otherwise revert to ordinary passes. This is an exact positional co-index, not a probabilistic cache.

After selection, only buckets containing at least one selected position can contribute. For each stored event in these buckets, test exact candidate membership of its reconstructed position. If it is selected, divide its integer Q by p exactly and then remove any further powers of p. The lower prime indices continue through the existing exact incidence pass. Each candidate's prime indices are encountered in the same increasing order because emission occurs in increasing prime index. Dividing by other distinct primes preserves its remaining valuation. Thus the factor exponents and remaining integer cofactor for every selected candidate are identical to the repeated root pass, with the same score values. Relation acceptance still checks the exact modular square congruence; parity closure and exact gcd witness are unchanged.

Checked build compares every score against direct scoring, Gray root positions against independent modular evaluation, position masks against explicit membership, every root-implied division against divisibility, and every bucket prime against the residual after extraction. Fixed 32-family audit at the matched 256-bit input: 1088 candidates, 108 accepted raw relations, all checks pass.

Matched 2,048-family single-worker sample:
- Original: 4.32993 s total; score stage 2.05205 s; exact incidence stage 1.26499 s.
- Packed buckets, split prime 32768, width 512: 3.86172 s total; score stage 2.59348 s; exact incidence stage 0.255494 s.
- Both: 68281 candidates, 6563 raw, 238 smooth, 1745 single large-prime, 4580 double large-prime, 4 cycles, 242 closed. Other split and bucket sizes and deferred scoring were measured; none improved this sample's default configuration. These aggregate counts are reproducible single-worker samples and are not complete factorizations.

Matched full 256-bit run: N=91141801394037795707729180007166492276087742672266179984451922493919393579807.
    p=282018420312053348060662391622770767721
    q=323176767294807918780492388808444042567
Exact congruence witness x=28166348112147813687809039040213469827701029598747670467896085235828828247881, y=39422774882507620821574014838201595608632163237783743433569330990262761746217.
Check N=p*q, (x*x-y*y)%N=0 and gcd(x-y,N) or gcd(x+y,N) in {p,q}.
Same N and previous configuration [1,800000,262144,24,2500000,1,4,8], eight workers. New engine 33.2156 seconds (33.5211 wall); previous live-closure 37.0962 s, previous best block-closure 36.551 s. The rank-trigger matrices differ under worker interleaving: old live core closure 3.88827 s, new 6.2102 s. New collection to rank trigger ~27 s. Aggregate exact incidence stage 13.4646 s vs 72.717 s; added score/storage and cache costs offset much of the saving. Full matched run improves elapsed about 9.1% vs previous best, but does not establish a universal speedup or attain the few-second target. 

## Independent 256-bit fixture and matched replay

N=73737894218124835249869978660815957280974179593828910364433185877617770734811
p=292190469558673084956396212828776779061
q=252362420750749207777837749987306060751
Exact witness x=56117447686504872793545256198584877647490805771523302947040722945435758234693, y=17152534279205173048741893031186439369412935659507308861890825510922989631503.
Fixed-seed independent prime generation and no supplied phases to solver. N-only multiplier and seven 5,000-family samples selected config ['31', '500000', '131072', '24', '2500000', '1', '4', '8'] by raw-per-factor-base-second proxy (not a theorem about rank yield). Sum observed sample walls 11.45915 s, full wall 25.36772 s, engine 25.1178 s. All factor, primality and witness checks pass. The previous live collector replayed on the same N and selected configuration: 32.1954 s engine with a different valid witness, so measured reduction 21.98%. Different interleavings lead to slightly different stopping points. Not a few-second total solve; separate tuning time not hidden.
Independent exact verifier: PASS 250 random polynomial score arrays, 7906 exact candidate valuation vectors, 2 exact 256-bit witnesses.
