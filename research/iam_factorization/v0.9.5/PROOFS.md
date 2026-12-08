# IAM v0.9.5-envelope — complete width-coupled period envelope

Inherits the native golden unit/order proof, lifted coefficient
recurrence, triangular convolution, and exact recursive state
identities from v0.9.1..v0.9.4. This is a second policy on the same
still-sealed fresh samples, committed before retest.

## 1. Width determines the exponent exactly

For integer W>=1 define M(W)=lcm(1,...,W). For prime q the highest
valuation among integers <=W is the largest integer a with q^a<=W.
By unique factorization

    M(W) = product_(q prime) q^[max {a>=0:q^a<=W}].

For W' >= W, every threshold q^a in (W,W'] adds exactly one
factor q to M. Sort the prime power thresholds, and update the
golden state U=phi^M by U <- U^q at each event. Induction gives
U=phi^M(W') without recomputing earlier event states. This is an
exact width-coupled recursion; unlike a prime-count atlas, all
integer periods <=W divide its exponent. No target factor data
is used. The code obtains the events by an Eratosthenes sieve
and repeated integer multiplication, with no floating point log.

Under this lift the residual rank d=rho/gcd(rho,M(W)) obeys
v_q(d)=max(0,v_q(rho)-v_q(M(W))). The component count on the
original nonfixed directions becomes K gcd(rho,M(W)), and their
product is unchanged. A prime factor of a rank greater than W
is not absorbed. A rank may have small prime powers exceeding W
and leave a residual power. There is no all-rank contraction guarantee.

## 2. Separate cheap lifting from the expensive fold

Use the public width shells from v0.9.4 but ignore the small-prime
atlas-count field; the envelope uses all integer periods through
the shell width. At each shell test gcd(F_M,N) from coefficient b
of U=a+b phi. A nonunit is the first lifted collision (j=1).
Otherwise index one is certified. If no earlier seed closes,
continue recursively to the terminal width. The terminal lift
M(W_final) is a multiple of every earlier M. Therefore, for each
prime, its contracted rank cannot increase. If a previous lift
could find a first closure within budget B, so can the terminal
lift under the same B, though a full alias may require stripping.
This justifies omitting intermediate costly scans in this policy,
not a general claim that terminal-only scanning is always faster.
At the terminal scale use the full public final gap cap and
the seeded window kernel from v0.9.4 with prefix=1. No earlier
expensive fold coverage is claimed. Earlier seed results are
logged. Scalar powers and orbit labels retain the same exact
index relation as v0.9.3.

## 3. Factor witness and full-alias recovery

For a returned first nonunit at j, directly check gcd(F_(M j),N)
using the exact integer M constructed by a balanced multiplier
product. A proper gcd gives a factor with exact witness
(period_envelope=W, extra_index=j), meaning Fibonacci index
lcm(1..W)*j. The SHA-256 digest of unsigned big-endian M
is included for reproducibility. This keeps million-bit exponents
out of the decimal result records. For a full alias, the ordered
list of prime-power events supplies a multiset of prime multipliers
whose product is M. Starting with a=M, test removing an entire
block of events, whose product is b. If gcd(F_((a/b)*j),N)=N,
remove the block. If it is proper, return the factor and its
exact witness. If it is one, split the block until singleton
events; those with a unit removal test are retained.

Every block removed is disjoint from all subsequently tested
blocks, so its product divides the remaining a when tested.
After no proper gcd, every retained leaf has a unit removal
test that stays a unit as a is subsequently reduced, by Fibonacci
divisibility. At the first lifted nonunit, all prime divisors
have original rank rho(p)=j e_p with e_p|M; full gcd at the
remaining a implies e_p|a. If e_p were a proper divisor of a,
some retained prime multiplier could be removed while retaining
p's closure, contradicting its unit leaf test. Hence all prime
divisors have common original rank a*j, and the unchanged
common-family proof applies. This argument also covers repeated
prime-power factors of N. A proper strip witness is recorded in
hex. The more costly block-strip case may have substantial
arithmetic overhead; no universal timing claim is made.

## 4. Limits and cost

The exponent is not cost-free: the number of event updates and
sum of their bit lengths grow with W, and direct witness checks
cost O(log M) modular Fibonacci doubling steps. The sieve and
event multiset use storage proportional to the width/event count;
the packed convolution still dominates many practical runs.
The width cap bounds the envelope as well as the fold. An even
lift retains the complete lifted gap bound from v0.9.3; nothing
here establishes a polynomial-time bound in input length.
