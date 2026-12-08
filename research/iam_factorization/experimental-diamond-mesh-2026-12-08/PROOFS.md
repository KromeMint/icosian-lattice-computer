# Lifted diamond relation closure — exact witness layer

## 1. Lifting a factor diamond

N is the composite to be split. Choose a positive lift k and
K=kN. Choose A>0 and b with b²=K modulo A. In the integer plane,

    Q(t)=A t²+2bt+(b²-K)/A,
    (At+b)²-K=A Q(t).

The final term is integral by construction. Reduction modulo N gives
(At+b)²=A Q(t) modulo N. In the square-A baseline, A=a² and a is
invertible modulo N, so the stored left side is (At+b)/a modulo N
and the right side is Q(t). A nontrivial gcd of a and N is already a
proper factor. In the smooth-A version, A is a product of factor-base
primes; their exact exponents are appended to the right side.

For each selected odd prime divisor p of A, a root r_p of K is found
modulo p. Write M_p=A/p and lift the signed root by
M_p (r_p / M_p mod p). Summing the independently signed contributions
gives b²=K modulo every p and hence modulo their squarefree product A.
The global sign produces the reflected polynomial, so it suffices to
hold one sign fixed. Every generated polynomial is checked exactly.

The eight tested lift choices are divisors of the carrier period 30:
1,2,3,5,6,10,15,30. A score estimates the logarithmic contribution of
small prime divisibility minus the size cost of the lift. It is a
heuristic choice based only on N and public bounds. It does not claim
that these choices are optimal, or that the native period proves an
advantage over unrestricted multipliers. The square-relation mechanism
is the established multiple-polynomial sieving method; the h30
restriction and the separate golden joint-closure audit are the native
research connections. No new asymptotic factorization theorem is claimed.

## 2. Close the parity, not an individual orbit

Each accepted relation has exact congruence
x_i²= (-1)^{e_i0} product p_j^{e_ij} a_i b_i modulo N.
The residual a_i,b_i are each 1 or a checked single prime.
A relation contributes an edge between residual vertices a_i,b_i;
a cycle has even incidence at every residual vertex. The spanning-tree
path plus a new edge is such a cycle; loops are already closed.
Relations with both residuals 1 close individually.

Retain the sign and each factor-base exponent modulo two. A binary
linear dependency among the closed rows means the full product of
the right sides has even sign exponent and even exponents at every
prime. Keep the actual integer exponents, not just their parity.
Define X as the product of the participating x_i modulo N, and Y as
the product of each prime to half its total exponent modulo N.
Then X²=Y² modulo N. Therefore N divides (X-Y)(X+Y), and a gcd of
either factor with N may supply a proper divisor.

Sieve log scores merely select work. All accepted raw relations
are verified by multiplication, every successful dependency verifies
its even exponents and square congruence, and the returned divisor
is checked to be strictly between 1 and N and to divide N exactly.
The output WITNESS line includes X,Y and the proper gcd so an
independent verifier need not trust the sieve or linear algebra.
Some dependencies give only 1 or N; the engine continues searching.

This differs from the sewn orbital phase engine: multiple relations
can close in product even when no individual phase returns within
its search budget. It is a complementary tool, not a replacement
proof for the exact closure identities of the prior build.

## 3. Independent prime certificates for recovered factors

The post-run audit can certify the factors themselves without using
the answer to influence the solver. For an odd candidate n choose
verified prime divisors q of E=n-1 with exact valuation e_q. For each
q choose a base a with a^E=1 modulo n and gcd(a^(E/q)-1,n)=1.
For any prime divisor p of n, its multiplicative order must contain
q^e_q and divide p-1. Thus L=product q^e_q divides p-1 even if
different bases are used. If L²>n no prime divisor can be at most
sqrt(n), and n is prime.

A companion order certificate uses a single integer trace t and
E=n+1. Check gcd(t²-4,n)=1, T_E(t)=2 modulo n and, for the selected
q, gcd(T_(E/q)(t)-2,n)=1. Define T_0=2, T_1=t,
T_(j+1)=t T_j-T_(j-1). For any prime divisor p, roots z,z^-1 of
X²-tX+1 satisfy T_j=z^j+z^-j. Thus T_E=2 forces z^E=1 in the
splitting field. The checked gcds force the selected q-valuations into
the order of z. That order divides p-1 or p+1, so p>=L-1. If
(L-1)²>n, n is prime. Recursively prove each q and use trial
division only at small leaves. The independent verifier checks every
congruence, prime valuation, bound and child proof by integer arithmetic;
the proposal routine may use SymPy but its output is not trusted
without the certificate.

## 4. Limits

The implementation is a research reference. The two-large-prime
residual acceptance is bounded and can discard valid relations.
Scores, factor-base bounds, polynomial caps and timeout are
work-selection and resource policies, not mathematical completeness
bounds. The implementation uses a dense incremental bitset dependency
solver and a shared mutex-protected parity mesh; it does not implement
a production block-sparse solver or cache-blocked vector sieve.
Unknown or timed-out is neither a prime verdict nor a factorization.
