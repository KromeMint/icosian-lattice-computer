# v0.9.7 — exact recursive geometric query schedule

This extends the v0.9.6 catalogue and folded kernels. This is a bounded
software experiment, not a polynomial-time factorization theorem.
All ten native infinite rational rotor classes are represented via
eight query states, including the external-to-catalogue golden scalar.
No target-dependent classes or factor data enter the solver.

## 1. Class compression

In the quadratic plane beta^2=-D, alpha_s=s+beta. The projective ratio
eta_s=alpha_s/conj(alpha_s) is unchanged by a nonzero rational scale.
At admissible moduli gcd(2D(s^2+D),N)=1, the overlap gcd equals the
gcd of the beta coefficient of the powered alpha with N (v0.9.6).

For D=2, beta*conj(alpha_1)=beta+2=alpha_2. Therefore
eta_2=-eta_1^-1. If M is even, eta_2^M=eta_1^-M.
Taking inverses does not alter the zero locus or gcd at any exponent
since eta is a unit. The closure sequences are equivalent after M>=2.

For D=7 or 11, alpha_1^2=(1-D)+2 beta, so
alpha_((D-1)/2)=-conj(alpha_1^2)/2. Hence its ratio is eta_1^-2.
The derived classes (3,7),(5,11) can be lifted via the parent state
and a square, without a separate envelope evolution. Factors of 2
are units at the admitted odd moduli; the bad-prime products match
up to powers. This is exact over the full composite ring, not just
over a field. The remaining two nonfinite classes (2,5),(3,15) are
retained; no claim of multiplicative independence is required.

For a base rank r at a prime divisor, lifting by M*k gives residual
r/gcd(r,M*k). Thus squared-state residual ranks divide the
corresponding unsquared residual ranks. A squared state certified
unit for all 1..B certifies its parent there as well. If the
unsquared arm has a proper factor at j<=B, then the squared arm
has some nonunit at j'<=j. A proper first gcd solves the input.
If its first gcd is full, exact stripping below finds a proper
factor unless all prime divisor ranks agree (in which case the
unsquared arm could not have given a proper factor). This argument
also holds for prime-power moduli, via the gcd coefficient ideals.
Consequently the squared-query replacement preserves bounded
factor recovery with exact stripping, not necessarily the identity
of the returned factor nor runtime.

## 2. Recursive period and prefix transport

Let M(W)=lcm(1,...,W). At increasing W the ratio h=M(W')/M(W)
is exactly the product of the prime-power events in (W,W'].
Each parent state U=alpha^M is updated to U^h, not restarted.
For golden alpha=phi, norm is 1 at even M. For quadratic planes
the norm remains a unit. The code uses the inherited specialized
golden fold and the general exact quadratic plane fold.

Let R be the order of the lifted projective ratio at any prime
factor of N. Then R'=R/gcd(R,h). If a prefix L was certified
unit, every R>L. Since R' >= R/h > L/h, floor(L/h) is a certified
unit prefix for the new lift. This bound may be zero and never
allows an unproved prefix skip. A seed unit updates the prefix
to at least 1; a proper seed gcd yields an exact factor. A full
seed gcd is sent to stripping as the first gap j=1.

## 3. Full collision stripping and safe retirement

Let E=M*k*j be the first full collision at lifted gap j, with
k=1 or 2. For each prime p|N, the projective ratio has order r_p
modulo p, and r_p divides E. The overlap gcd is a divisor of N and
is 1 iff no r_p divides the exponent; it is N iff the ratio is
identity modulo N. These facts apply also when N has repeated factors.

Represent M*k as known prime multiplier leaves (the prime-power
events and optionally 2). Remove blocks recursively. At every
step the retained E remains a full exponent. A proper gcd is
returned with an explicit powered-coefficient witness. If removing
a whole block gives gcd 1, descend; retain a leaf only when its
removal gives gcd 1. Monotonicity: if a divisor of a full exponent
gives gcd 1, every divisor of that divisor also gives gcd 1.

For any prime ell dividing the retained E, either a retained
multiplier leaf was tested or ell occurs only in the original j
part. In the latter case the original M*k*(j/ell) had gcd 1 by
the first-collision hypothesis. The final E/ell divides that
original exponent. Therefore if stripping returns no proper gcd,
gcd at E/ell is 1 for every prime ell|E, while gcd at E is N.
It follows r_p=E for every prime p|N: if a rank were a proper
divisor of E, some E/ell would be a multiple of that rank.
The ratio modulo N has order E as well. In particular every
exponent divisible by E yields gcd N, and every other exponent
yields gcd 1. This query can be retired permanently, at all later
widths, without declaring N prime. No factorization of j is needed.

This also proves terminal-lift dominance for uncapped work:
if a proper closure was possible at old width and gap <=B, then
its lifted residual cannot increase at higher W. Either a proper
first gcd at the new scale returns a factor, or full gcd stripping
returns a proper factor because the base ranks cannot all agree.
If they agreed but powers of primes were involved, full identity
at the stripped common rank would also imply no earlier proper
gcd, contradiction. Thus intermediate repeated folds do not add
coverage at fixed terminal cap with exact stripping; they may change
time-to-first-factor and cost, so measurement is necessary.

## 4. Cyclic policy and cost bounds

Lift stages start at min(32,W), double to W, and probe each
live state's signed coefficient. The cycle policy additionally
folds at the penultimate W with cap floor(B/64), then cycles
through increasing caps B/64,B/8,B at terminal W. Terminal mode
uses the same state lifts and seed probes but only folds at final W.
Within a round pick the smallest cumulative plus next estimated
packed-coordinate work; ties use catalogue order. This is a public
deterministic policy, not a proven optimal scheduler.

For prefix P and cap B, fold width s=min(ceil(sqrt(B-P)),width),
row count n=ceil(B/s)-floor(P/s), tiles t=ceil(n/width). Charge
s+t*s+n modeled coordinate units up front. A work cap, if set, is
enforced before each fold; it does not measure CPU seconds and
does not limit lift/stripping costs. All tests below are gap-capped.
A budget stop or retirement of all arms is UNKNOWN, never PRIME.

## 5. Post-run on-demand variant

terminal_lazy.py is a separate exploratory optimization after the
preregistered benchmark; original scheduler.py remains unchanged.
Compute the public event ratios once, then advance the first live
query across all widths, probing its seed at each width; if those
probes fail, fold at terminal width. Only after a no-factor result
move to the next query. Since each arm sees the same final M and cap,
the terminal-dominance proof applies unchanged; no further class
is computed after a verified proper factor. The order is the same
public catalogue order, not chosen from the observed factor ranks.

Use left-to-right binary powering. After processing a bit-prefix
of value v, the state equals alpha^v; appending bit b maps v to
2v+b by squaring and optionally multiplying alpha. This induction
proves exact equivalence to the original right-to-left powering.
Reading the bit string avoids repeated shifts of a very large
integer. The optimization changes neither the residual order,
the folded coefficient recurrence nor the factor witness.
