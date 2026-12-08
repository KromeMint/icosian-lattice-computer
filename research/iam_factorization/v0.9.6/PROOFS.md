# v0.9.6 — native carrier Gram-plane quadratic rotors

This experimental factor search starts from the actual exact 600-cell
carrier (doubled golden quaternion coordinates), not an arbitrarily
selected list of quadratic discriminants. It inherits the ordered
coefficient and triangular convolution identities of v0.9.1..v0.9.5.
The new plane search is not claimed to be physically implemented in
IAM RTL or a complete primality algorithm.

## 1. Exact geometry and plane catalogue

The carrier.py vertices are the 120 exact unit icosians; h24() is
the rational-coordinate 24-cell subgroup. Left multiplication by
a unit vertex permutes the carrier and preserves its inner product.
The test enumerates all 14,400 carrier products and 576 H24 products.
Thus every ordered triple can be transported so its first member
is the identity without changing the Gram data (and within H24
if all three are in H24).

Take p=1, x=2(q-p), y=2(r-p) in exact real four-space;
the factor 2 simply clears coordinate denominators. In code dot4
on doubled coordinates returns the corresponding scaled dot.
Let A=x·x, C=y·y, s=x·y and D=AC-s^2.
For a nondegenerate triangle, the simple bivector B=x wedge y has
B^2=(x·y)^2-(x·x)(y·y)=-D, using Clifford multiplication.
The even algebra of this plane is the real span of 1 and B.
Restrict this first experiment to rational integer A,C,s with
D>0 and s!=0. Divide s and B by the greatest positive integer
t with t|s and t^2|D; then replace the sign of s by positive (this
only selects orientation/inverse of the same rotor). The normalized
scalar data are (s/t,D/t^2); the ratio is invariant under common
scaling. We call these normalized values s,D.

Define alpha=s+B, conjugate alpha_bar=s-B, Q=s^2+D=AC/t^2.
The ordered geometric overlap x y in Clifford algebra is s+B
before scale clearing. The exact ratio eta=alpha/alpha_bar is a
unit-norm plane rotor, with angle twice the angle of alpha.
We calculate in the isomorphic rational two-coordinate algebra
with symbol beta satisfying beta^2=-D. The actual oriented
bivector is represented by beta, not discarded. This is a scalar
projection of a true plane product, not an assertion of an
arbitrary 4D quaternion multiplication on these scalar pairs.

Among the 14,400 ordered (q,r) about p=1, 2620 satisfy the above
rational nondegenerate restriction: 13 distinct normalized classes.
Within H24 there are 412 such ordered pairs and 9 classes.
The finite-order classes (1,1),(1,3),(3,3) have exact orders
4,3,6. Every other class has nonintegral rational trace
2(s^2-D)/(s^2+D), so cannot have finite order in Q(sqrt(-D)):
a root of unity is algebraically integral, as is its inverse;
their rational sum would have to be an integer. Select the first
infinite-order class per D in lexicographic order. This forces
the public deterministic arm list (1,2),(1,5),(1,7),(1,11),(1,15)
from this restricted catalogue, given the stated selection policy.
The policy is not claimed to be uniquely forced by geometry.
The catalogue records exact vertex examples and multiplicities.

## 2. Geometry controls the split/inert sign

For any odd prime p not dividing D Q, work in
R_p=F_p[beta]/(beta^2+D). Both beta and alpha_bar are units.
If -D is a square modulo p, the two distinct roots give a product
of two copies of F_p. Conjugation exchanges them and eta maps to
(a,a^-1), so its order divides p-1.
If -D is a nonsquare, the quotient is the field F_(p^2);
Frobenius exchanges beta and -beta, eta^p=eta^-1, hence its
order divides p+1. Thus rho_D(p)|p-chi_p(-D), with chi_p the
quadratic residue sign. This differs from the golden sign chi_p(5).

For alpha^k=A_k+B_k beta, eta^k-1=2 beta B_k alpha_bar^-k.
If gcd(2D Q,N)=1, all factors other than rational B_k are units.
Multiplication by a unit preserves the coefficient content ideal
modulo N. Thus gcd(content(eta^k-1),N)=gcd(B_k,N), an exact proper
gcd is a divisor of N. A proper gcd of the base bad-prime product
2D Q also yields a factor directly; when the whole modulus divides
it, that arm is marked degenerate. No inversion of a nonunit.

Each plane has its own orbit rank rho_D(p) and its own count
(p-chi_p(-D))/rho_D(p). Under M the same rank contraction
rho_D/gcd(rho_D,M) holds, and the count increases by that gcd.
The plane may expose a different p±1 family, which is not obtained
merely by raising the original golden generator. All arms may still
share an unfavorable sign or large rank factor on particular primes;
there is no guaranteed improvement for every input.

## 3. Recursive period envelope and general coefficient recurrence

Use the complete envelope M=lcm(1..W_lift) from v0.9.5.
Events multiply M by each prime at its prime-power threshold;
compute U=alpha^M recursively for each deterministic plane.
A unit gcd of the beta coefficient certifies gap one. A proper
gcd at the seed returns a factor; a full gcd is recorded as alias.

Let V=conj(U), Q_M=U V, g=U/V. Q_M is a scalar unit.
Let H_j be the beta coefficient of U^j; roots U,V imply

    H_(j+1)=Tr(U) H_j - Q_M H_(j-1).

Reverse recurrence uses Q_M^-1. For ordered P_s(X)=prod_(k=0..s-1)
(X-g^k), use the shift identity

    (1-g^j) a_(s-j)
       = g^(j-1)(g^(s-j+1)-1) a_(s-j+1).

Since g^j-1=2 beta H_j V^-j, cancellation gives

    a_(s-j)/a_(s-j+1)
       = -Q_M^(j-1) V^(-(s-1)) H_(s-j+1)/H_j.

Interpret the ratio form as the cross-multiplied coefficient
identity when the coefficient itself is zero. The implementation
multiplies the preceding coefficient by the RHS (no division by
that coefficient). Denominators H_j are checked for a gcd in
ascending order; each inverse is taken only when it is a unit.
Within a block one inverse of the product suffices. Any failed
denominator is the first nonunit lifted gap. Constant phase
-V^(-(s-1)) and scalar Q_M^(j-1) advance recursively. No claim that
the intermediate rational quotient must be integral is needed.

The triangular evaluation convolution is unchanged with lambda=g^s.
Pack the two reduced coefficients in three no-carry slots, yielding
ordinary aa, cross and bb lanes. Reduce as (aa-D bb,cross) modulo N.
Total digit bound chosen for cross term sums prevents any carry
between lanes. For each row, the product of g^k-g^j is a unit
times the product of H_(k-j). Any nonunit decoded row is refined
in increasing lifted index with the H recurrence; a proper gcd
is checked by exact division and original powered coefficient.
A complete NO_COLLISION prefix is certified for this plane only.
The planned folded cap is per plane; changing planes does not
transfer prefixes because the generators differ.

## 4. Limits/protocol

All seed overlaps are probed before any expensive folded scans.
If none recover, scan each admissible plane in fixed D order.
The independent lift-width and fold-width knobs are public.
A full alias in this first multi-plane driver is not stripped;
it is retained as FULL_ALIAS_UNRESOLVED and scanning continues
with other planes. No PRIME result is issued by this driver.
This is a deliberately bounded factor experiment.
The degree-two split/inert order mechanism is related to classical
quadratic-unit factoring; no historical novelty or polynomial-time
claim is made. Exact provenance: prior v0.9.5 outputs, geometric
catalogue, new sources, known and fresh sample commitments are
preserved. Fresh balanced primes are selected only by the
non-smoothness predicate on p±1,q±1,q-p. The first 127-bit control
is a known-input replay; no factor delivered to the solver.
