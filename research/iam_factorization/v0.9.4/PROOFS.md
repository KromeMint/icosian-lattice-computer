# IAM v0.9.4 — recursive, width-coupled atlas lift

This supplement inherits the exact golden order, orbit-count invariant,
full-collision stripping and triangular window proofs of v0.9..v0.9.3.
This is a scalar software lift, not a claim of a physical IAM RTL
implementation or a new complexity-class result.

## 1. Exact state recursion

Let R=Z[phi], psi=1-phi, gamma=phi/psi=-phi^2. For modulus N,
store U=phi^M in R/NR, with M a positive integer. If an ordered
catalog adds a rank r, take

    t=r/gcd(M,r),  M'=M t=lcm(M,r),  U'=U^t.

By the exponent law, U'=phi^(M') exactly. This is the identity used
at every newly absorbed rank, not a re-seeding from the original
exponent at every scale. If t=1 the new rank was already absorbed.
The set of known prime divisors of M is updated by factoring t,
an integer bounded by the new small catalog rank, not the target N.

For U=a+b phi, put theta=(-1)^M. Then

    sigma(U)=(a+b)-b phi=psi^M;
    U sigma(U)=theta;
    psi^(-M)=theta U;
    G=gamma^M=theta U^2;
    G^(-1)=sigma(G);
    V_M=2a+b, F_M=b.

These are exact ring operations, with no division by a nonunit.
The coefficient of phi in U^j is F_(Mj), by the golden Fibonacci
power identity. It follows that every recurrence seed, row start,
and triangular phase can be initialized from U, G and G^(-1) by
exponents proportional to folded indices, rather than M times
those indices. The engine records the full exponent M in hex for
audit and uses a direct Fibonacci witness check at a positive gcd.

Per prime p != 2,5 the order of gamma is its original nonfixed
orbit length rho. Under the next state multiplier t the contracted
order d and component count C obey

    d'=d/gcd(d,t), C'=C gcd(d,t).
    C'd'=Cd=p-epsilon.

The component labels from v0.9.3 retain the original index if required;
the scalar power alone is not injective on an arbitrary orbit.

## 2. Certified state transitions; no unjustified carry

Let a certified prefix (A,J) mean gcd(F_(A j),N)=1 for every
integer 1<=j<=J. For any new lift M, define q=M/gcd(A,M).
For 1<=k<=floor(J/q), A q k=lcm(A,M) k is a multiple of M k,
and q k<=J. Fibonacci divisibility F_u | F_v for u|v gives
gcd(F_(M k),N)=1. Consequently

    C(M) = max_(A,J in ledger) floor(J / (M/gcd(A,M)))

is a certified lower bound on the collision-free prefix at the new
lift. Clip to the current budget. For a nested step M'=Mt this
reduces to floor(J/t). The full ledger is retained; it encodes
the additional exact constraints rho(p)/gcd(rho(p),A)>J for every
prime divisor at each old lift. A large shell multiplier can make
every carried numerical prefix zero; that loss of reusable range
is explicitly recorded, not hidden. The ledger is not a succinct
independent certificate of an arbitrary claimed prefix: it relies
on the previously executed exact checks.

If the new seed overlap gcd(F_M,N) is one, index one is also
certified. Otherwise its first lifted collision is exactly one.
For any carried prefix C, choose the first row floor(C/s)+1;
all earlier rows are wholly certified. The boundary row is
evaluated exactly, but individual refinement begins at max(C+1,
(i-1)s+1). The coefficient construction still checks all its
F_(Mj) denominators in ascending order, so any discovered first
collision must be above C. If C equals the budget, no window is
necessary. This is an exact continuation, not a skip heuristic.

With a nonunit at j, a proper gcd is a factor. If the gcd is N,
the v0.9.3 full lifted collision stripping theorem applies:
because j is the FIRST lifted nonunit, every prime divisor has
contracted rank j; divide known lift prime factors while testing.
Either a proper gcd appears, or all prime divisors have the same
original rank L. The unchanged complete common-family search
then returns factor/prime/explicit unknown. No new claim of
primality follows from an incomplete prefix.

## 3. Width-coupled deterministic policy

The scale law is algebraic; how often to turn the knob is a policy
parameter, not a forced consequence of the 600-cell geometry.
This checkpoint uses the 30-tick period range as an initial catalog
(lcm(1..30)). For input b bits, use c=max(1,ceil(b/30)) cycles,
clipped by a public cycles_cap (default 6). The 30-bit grouping
is a chosen scheduling interval, not a physical 30-tick-per-bit
correspondence. Base atlas count A0=200. At cycle i from 0 to c-1,

    atlas_count_i = A0 * 2^i
    width_i = ceil(W / 2^(c-1-i))
    gap_budget_i = ceil(B / 4^(c-1-i)).

Here W and B are the public max-width and final lifted gap budget.
B is clipped to the complete lifted bound H=floor((floor(sqrt(N))+1)/2).
The catalog is enlarged to the indicated count of first primes,
absorbing their exact original ranks in prime order. It is a
cumulative LCM, with no reset of U or M. The base scale is the
same as v0.9.3 prime200 at default first count, since those ranks
already absorb every integer period through 30.

Fold width doubles, rank atlas doubles, and planned gap coverage
quadruples. The expensive search is done once per shell, and
stops on a verified result. A fixed cap may stop before further
scales; status UNKNOWN_LIFT_BUDGET is not a mathematical failure.
The full-bound guarantee at every even scale follows from v0.9.3.
No particular atlas frontier or schedule is guaranteed to
contract every large rank by more than the universal factor-two
complete public bound. The final nested scale has nonincreasing
rank for every prime; earlier scans with smaller budgets do not
give extra factor-coverage beyond the final larger budget. Their
possible benefit is earlier stopping with much smaller memory and
time. They add overhead on inputs that require the final scale.
Seed updates are O(log t) ring operations at each absorbed rank,
not t steps, but total atlas size and all convolution costs count.
The method remains exponential in the input bit length for the
guaranteed complete search.

## 4. Benchmark protocol

The code, width/atlas schedule, numerical targets and separate
witness digest are committed before execution. The fresh balanced
prime pairs are selected solely on the specified non-smoothness
of p-1,p+1,q-1,q+1,q-p. No rank filter or factor knowledge is
used in choosing the target-dependent schedule; only its bit
length and public budgets. Old111 is a known-input replay.
All stages and exact Fibonacci witness gcds are checked after
execution, including the actual contracted rank at each stage.
