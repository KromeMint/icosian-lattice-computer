# IAM factorization v0.2 — signed paired-wheel and mean-phase projection

This is a standalone exact Python experiment following the earlier IAM
triangular multiplier probe and IAM Boolean v0.5. The existing native
golden-pair carrier reference is copied unchanged from v0.5 (compute repo:
https://github.com/KromeMint/icosian-lattice-computer/tree/main/research/iam_boolean/v0.5).
No changes to that repository or FPGA implementation are made here.

## 1. Exact signed lift

Assume positive odd N, balanced k-bit factors, and gcd(N,30)=1 for the
unit-wheel mode. Handle small factors 2,3,5 before this mode in a general
factorizer. At modulus M=30*2^j, let p,q be the canonical residues and
carry the *full signed integer* d with N=pq+Md. Each unit r mod 30 gives
exactly one partner s=N*r^-1 mod 30.

For bit lifts t,u in {0,1}, substituting (p+tM)(q+uM) into the
invariant gives d'=(d-tq-up-tuM)/2. Since M even and p,q odd,
integrality is equivalent to t XOR u=d mod 2. Exactly two of the
four potential transitions are admissible. Induction proves that
each actual factor pair has a path and each generated transition
preserves the invariant. The same proof holds for M=2*2^j.

The four branch slots 2t+u correspond to the four H30 clock orbits
of the native carrier. The truth mask is XNOR (even d) or XOR (odd d).
Phase tagging uses d' mod 30, with exact phase transport
(d-tq-up-tuM mod 60)/2 (where the numerator is the even representative
modulo 60). Division by 2 needs the doubled modulus; knowing only
d mod30 would lose information. The full signed d is retained; the
phase residue is not an order relation or a sign of d.
The actual carrier reference verifies the 120 ticks, antipodes,
gate truth words and phase addresses. Branch slots are software
labels attached to four physical orbits, not a measured FPGA
implementation of the lifting algorithm. In particular +15 in the
clock is geometric antipode, not integer negation mod30.

## 2. Support and symmetry

For k-bit factors, both lie in [L,H]=[2^(k-1),2^k-1].
Choose the unordered representative p<=q. Its allowable p interval is
[max(L,ceil(N/H)),min(H,floor(sqrt(N)))], with the corresponding
q hull [max(L,ceil(N/pmax)),min(H,floor(N/pmin))].
At residue r modulo M, snap the interval to the first/last attainable
integer in that residue. If empty, reject. Tighten p by the q bounds
using ceil(N/qmax),floor(N/qmin), and reciprocally tighten q.
Each change is necessary for the equality pq=N, hence cannot remove
a genuine factor. A singleton residue interval determines exactly
one candidate; divide N and validate its partner and both residue
constraints. The upper and lower hulls are conservative; passing the
hull is not a proof of a factor.

Exchange (p,q) <-> (q,p) is an involution preserving the signed gap.
Canonicalize the unordered residues and check BOTH possible
orientations against ordered factor intervals; comparing residue
values is not itself a legitimate comparison of actual factors.
A child can be sorted with its swap tag retained. Equal canonical
children are redundant; no valid unordered pair is lost. The search
terminates because doubling the modulus eventually makes each
bounded interval contain at most one residue representative.
EXACT means all factor pairs in the stated widths were enumerated.
UNKNOWN_BUDGET is explicitly incomplete, even if a checked factor
has already been found.

## 3. Sum/difference coordinate and exact mean-phase projection

Let actual odd factors be p=a-b, q=a+b, with a,b integers. Then
N=a^2-b^2. With p<=q, a=(p+N/p)/2 decreases as p increases toward
sqrt(N). Therefore search a in [ceil(sqrt(N)), floor((pmin^2+N)/(2pmin))].
A candidate satisfies the necessary phase condition that a^2-N is
a square residue modulo M. The exact nonnegative gap D=a^2-N
obeys the finite-difference step D(a+h)=D(a)+h(2a+h).
Use only permitted phases and then isqrt(D) for exact verification.
This is wheel-filtered Fermat factorization: the finite-difference
implementation and phase labeling do not make it a new universal
factoring algorithm.

Exact connection with the paired residue lift: let M be even and
N coprime to 2M. Project unit pairs r,s modulo 2M satisfying rs=N
mod 2M to their mean a=(r+s)/2 modulo M and difference
b=(s-r)/2 modulo M. Then

    a^2-b^2 = rs = N (mod 2M).

Squares of residues modulo M are well-defined modulo 2M since
(a+M)^2-a^2=2aM+M^2 is divisible by 2M. Conversely, if
a^2-b^2=N mod 2M, set r=a-b,s=a+b mod 2M. Their product is N;
oddness and the unit condition follow. Their mean is a mod M.
Thus *exactly* the projected mean residues are

    {a mod M : (a^2-N) mod 2M belongs to {b^2 mod 2M : b mod M}}.

The doubled phase modulus is essential. This yields an implementable
phase filter (paired_phase_projection) without explicitly enumerating
every paired root. With M=120 the four 30-phase clocks are addressed
by (floor((a mod120)/30), a mod30); within a clock address increments
are the native ticks. When changing clock slots the code uses an
explicit software address, not an alleged physical inter-clock edge.
Additional powers of two enlarge the filter (e.g. M=1920).
All surviving candidates still require an exact square and full product.

## 4. Results

All test factors are independently sampled distinct primes with seeded
random generation (except two earlier reference products), not selected
to make the factor differences small. Width assumption is supplied
equally to the competing methods. All complete counts or factor sets
match independent references. Time includes phase preprocessing but
is a single Python run, not hardware timing or a controlled statistical
speed comparison.

Paired method: all 20 test semiprimes through 24-bit factors finish
with H30 at 500,000 visited states; plain binary lift finishes 18/20.
On the 18 common cases, binary visits 605,777 states vs H30 318,760.
Ordinary wheel trial division is faster in Python. A trial division
test and a paired-state visit are not equivalent operations.

Sum/difference: 28 semiprimes through 32-bit factors (64-bit products),
500,000 square tests per instance:

| Modulus | Exact completed |
|---:|---:|
| 1 (unfiltered Fermat) | 19 |
| 30 | 21 |
| 120 | 23 |
| 1920 | 24 |

Among the 19 completed unfiltered cases, square checks are 827,184
unfiltered, 262,378 at mod30, 72,049 at mod120, and 62,268 at mod1920.
The four remaining mod1920 cases all completed under a separately
reported 10-million-check recovery budget. The two 64-bit products:

* 9310009137096905801 = 2924217869 * 3183760429, 3,376,512 full checks.
* 14042989124939798627 = 3520377433 * 3989057819, 1,163,504 full checks.

For a first-factor task the exact paired-phase projection found these
after 34,483 and 244,000 square checks, respectively. In 17 first-factor
comparisons, projected search was faster in 9 single-run trials but
the independent Pollard-rho baseline was faster overall. Times are
not proof of asymptotic improvement. Equal-width and reasonably close
factors favor Fermat, and larger differences can make it costly.
The methods still have exponential worst-case search in input bit length;
no cryptographic-scale or polynomial-time factorization claim follows.

## 5. Reproduction

Python 3.10+; standard library only. Run from this directory:

    python3 -B verify_wheel.py
    python3 -B verify_square.py
    python3 -B verify_projection.py
    python3 -B benchmark_wheel.py
    python3 -B benchmark_square.py
    python3 -B recovery_square.py
    python3 -B first_factor_comparison.py
    python3 -B paired_wheel.py 8317481 12 --trace

Results include all failures, independent factors, limits, timings, count
metrics and an example trace. The final checks cover 514 factor-set controls,
20,000 signed lifts, all 120 carrier ticks/antipodes, 1,200 additional
factor-set controls in five phase-search modes and 299 exact paired-mean
projection comparisons. No external hardware execution is claimed.
