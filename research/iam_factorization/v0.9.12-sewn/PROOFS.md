# v0.9.12 conjugate-sewn carrier proofs

## 1. Sewing before chording

Let K=Q(phi), phi²=phi+1, and sigma(a+b phi)=a+b-b phi.
Use exact golden quaternion coordinates, with Hamilton ij=k and the
stored doubled representation for 600-cell vertices. Sigma acts
componentwise and commutes with quaternion conjugation and Hamilton
multiplication. Its direct image of the 600-cell is the mirrored
orientation; only the rational 24 vertices remain in the original
vertex set. For each unordered pair of imaginary axes i,j, choose
epsilon=±1 and let J interchange those axes with signs epsilon on
both and negate the remaining imaginary axis. Each J is orthogonal,
determinant +1 on imaginary coordinates, involutive, and preserves
Hamilton multiplication. Thus tau=J sigma is a semilinear involutive
automorphism of the quaternion algebra. It maps the 120-vertex set
bijectively to itself: for the 96 non-rational vertices, sigma
interchanges the magnitudes phi and phi-1 with sign changes, and J
performs the opposite permutation parity. The 24 rational vertices
remain in their set. All six maps are explicitly checked on every
ordered pair of vertices, 86,400 comparisons total.

For q_(n+1)=G5 q_n H, its sewn rail obeys
tau(q_(n+1))=tau(G5) tau(q_n) tau(H).
Do not replace the second rail with an independently indexed vertex
on one of the original four clocks. The source orientation is carried
explicitly; these clock labels are the sorted carrier addresses, not
the user's external viewer numbering.

Let b=q-tau(q), d=r-q, A=d conj(e) where e is the subsequent
longitudinal chord on the same clock (the local word from v0.9.9).
The five constructions are b, d conj(tau(d)), b conj(b_next),
A tau(A), A conj(tau(A)). Their scalars and squared norms, or their
squared scalars and norms, are sigma-invariant:

* tau(b)=-b, so Re(b)^2 and n(b) are invariant.
* tau(d conj(tau(d)))=tau(d) conj(d), its quaternion conjugate;
  the scalar part and norm are invariant.
* tau(b conj(b_next))=b conj(b_next), since both bridges are negated.
* tau(A tau(A))=tau(A) A; the scalar part of a Hamilton product
  is symmetric, and n(A) n(tau(A)) is fixed.
* tau(A conj(tau(A)))=tau(A) conj(A), its quaternion conjugate.

If Q=s+v, D=v·v, its projective norm-one rotor eta=Q/conj(Q)
has trace t=2(s²-D)/(s²+D). The invariants above imply t is
rational, not merely an approximate real projection. In the
admissible reduction at an odd prime p, the eigenvalues of eta
satisfy z²-t z+1. In the split case their norm-one cyclic order
divides p-1, otherwise Frobenius exchanges the two roots and the
order divides p+1. A sewn word is a new rotor; its order is not
claimed to be a divisor of the order of either original rotor.

Enumerate source ticks, steps 1..5, all four clocks and all six
sewings, plus bridges at every vertex. Exclude zero scalar/vector
or finite-order traces by exact recurrence. The 32 rational traces
are actual sourced words. For even M, T_M(-t)=T_M(t), with T_k
the power-trace recurrence, so sign aliases produce the same
terminal closure and paired trace tests. This compresses to 28
terminal single states. The 35 pairs represent orientation twins,
edge/bridge, and node/bridge motifs at common source addresses;
not all-pairs over independent traces.

## 2. Single rational plane fold

For t=n/b use s=2b+n and D=(2b+n)(2b-n).
Then 2(s²-D)/(s²+D)=t. The quadratic plane
Z/N[beta]/(beta²+D) may be used to reconstruct the spectral rotor:
alpha=s+beta gives eta=alpha/conj(alpha). This is an exact spectral
representation, not the original quaternion vector orientation.
Check gcd(2D(s²+D),N) before any inversion; proper gcds are returned
and full base degeneracies explicitly logged.

The original sourced quaternion words remain in the catalogue;
direct full Hamilton powering is used for independent witness audit.
Lift alpha incrementally via prime-power envelope events M(W)=lcm(1..W).
For each nondegenerate plane, a power's imaginary coefficient
vanishes modulo a prime iff its projective phase returns. The
inherited v0.9.7 rational ordered fold scans the first nonunit
coefficient to cap L² with width L. The known-prefix full-alias
stripping proof applies here: remove known envelope multiplier
blocks, check proper gcd at each reduction, or certify common rank.
A prime dividing the first gap alone cannot be removed, by firstness.
No factor truth enters any of these operations.

## 3. Rational rectangular fold

For two lifted traces a,b, take c=a/2 in Z/N and reconstruct g=c+beta,
beta²=c²-1; norm(g)=1. Its power traces equal T_i(a) by recurrence.
For a column interval J let
P_J(z)=prod_(j in J)(z²-T_j(b)z+1).
Then P_J(g^i)=g^(i |J|) prod_(j in J)(T_i(a)-T_j(b)).
The norm of the unit factor is one; the norm of the scalar product
is its square. The row gcd therefore screens exactly its prime support;
a nonunit row is refined using the unsquared difference. Full aliases
are recorded and never treated as proper factors.

Use the same chirp identity ik=C(i+k,2)-C(i,2)-C(k,2) as v0.9.10.
Scalar polynomial products use a single packed lane, plane products
three lanes (degrees 0,1,2 of beta). Modulo N coordinates are reduced
before packing. Each lane's integer coefficient is bounded by twice the
shorter polynomial length times (N-1)^2. The digit padding in the
implementation exceeds these bounds. Reduce beta²=c²-1 after decoding.
No inversion of a phase difference or of the reconstructed beta
discriminant is needed. Ordered rectangular expansion retains the prior
column polynomial and tests only the new disjoint blocks.

For the squarefree semiprime test domain, a pair with u=±(t²-2)
has terminal phase traces T_{2j}(t_M) after the even lift. Its equality
with T_i(t_M) is equivalent at a prime to the phase return at i±2j.
If i=2j, equality is an identity on both factors, not a proper gcd.
Otherwise the positive absolute gaps are at most 3L<=L² for L>=3.
A completed single-phase scan (or a proven common-rank retirement)
therefore covers its potential proper factors; the combined schedule
does not redundantly fold these two dependent pairs. Pair-only
benchmarks still test them directly. This pruning equivalence is stated
for the squarefree semiprime research domain, not a completeness claim
for arbitrary repeated prime powers.

All runs have finite, explicit coordinate caps, no time cutoff.
Unknown is not a prime proof; no polynomial-time factorization or
hardware simultaneity is claimed.

## 4. Five H24 partitions (post-initial benchmark geometry audit)

Reproduce all conjugates g H24 g^-1 of the rational subgroup, obtaining
five 24-cell subgroups, and transport each through each tau.
The rational H24 is fixed as a set. Each of the six sewings exchanges
exactly two of the four remaining subgroups and fixes the others.
Their permutation action realizes the six distinct transpositions
of those four non-rational subgroups. This is an exact finite
enumeration, not an assertion that the six chosen sewings coincide
with the external viewer orientation labels. The subgroup observation
was not used to tune the preregistered benchmark or its extension.

The independent orbit audit constructs the 24 automorphisms
generated by the six sewings and their induced permutations of the
four non-rational H24 subgroups. This is a faithful S4 action (24
distinct permutations). Each transported clock partition yields the
same 32 trace and 35 pair classes. This establishes catalogue
invariance under these tested transports, not a new factorization bound.

## 5. Prime-testing adapter (post-benchmark follow-on)

For odd prime p other than 5, the roots phi and phi' of X²-X-1
are distinct in F_p or F_(p²); their ratio has order dividing
p-(5/p). Binet's identity proves F_(p-(5/p))=0 (mod p).
For odd candidate N coprime to 5, epsilon(N)=(5/N) is computed
by N mod 5. Failure of that Fibonacci congruence proves
compositeness, while a proper residue gcd supplies a divisor.

For a sourced rational trace t=a/b, reject a candidate by proper gcd
of b(a²-4b²) with N, or skip an everywhere-degenerate phase.
Otherwise reduce t modulo N. Define T_0=2,T_1=t,
T_(k+1)=tT_k-T_(k-1); T_k=z^k+z^(-k) at either root of
z²-tz+1, by induction. If N=p is prime, chi=(t²-4/p)
and z^(p-chi)=1. Write E=N-chi=2^s d with d odd.
In a field of odd characteristic, z^d is a 2-power root of unity.
It is either 1, or one of its first s repeated powers equals -1.
Consequently T_d=2 or T_(2^j d)=-2 for 0<=j<s.
Failure is a deterministic composite witness; proper gcds of
T_(2^j d)±2 are independently checked divisors.
The test is necessary, not sufficient. Compression t -> -t
preserves this strong condition: at odd d it swaps the two
initial signs, and every subsequent powered trace is the same.

### Sewn order lower-bound certificate

Let N be odd, t=a/b with gcd(b(a²-4b²),N)=1, and E=N±1.
Suppose T_E(t)=2 modulo N. Let q range over distinct certified
prime divisors of E, with exact valuation e_q=v_q(E), and
gcd(T_(E/q)(t)-2,N)=1 for every selected q. Put
L=product q^(e_q). If (L-1)^2>N, then N is prime.

Proof: Take an arbitrary prime divisor p of N. In the splitting
field of the polynomial z²-tz+1 over F_p, every root is nonzero;
the other root is its inverse. Since its discriminant is nonzero
modulo p, the order r of z divides p-1 or p+1. The equation
T_E=2 gives (z^E-1)^2=0 after multiplying by z^E, so r divides E.
Each checked gcd rules out T_(E/q)=2 modulo p, hence rules out
r dividing E/q. This forces the full q-valuation e_q into r.
The q are distinct, hence L divides r and L<=p+1.
Thus p>=L-1>sqrt(N). Every composite integer has a prime
divisor at most sqrt(N), a contradiction. QED.

This is an order-based primality certificate (of Lucas/Pocklington
type), not a claim of a new general primality theorem. It is applied
to the exact sourced sewn phase. The verifier recomputes the
congruences and gcds, the prime status of the listed q by exact
trial division, valuations and the bound; no truth input or
probabilistic oracle. The proof search only factors the two
neighbor integers N±1 up to a user-configurable trial bound.
A failed proof search is UNRESOLVED, not a prime/composite judgment.
The optional existing golden fold is independent; factor mode can
add proper divisors to already established composite witnesses.
The certificate and prime profile do not imply an efficient
general factoring algorithm.
