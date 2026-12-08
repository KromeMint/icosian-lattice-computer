# Post-run wide relationship-lattice audit

This is separate from the factorization algorithm. Both sample factors
were disclosed in v0.9.10's witness manifest. The audit may use them;
the original and selected rectangle solvers do not read that manifest.

## Residual order and admissible coordinate divisors

In an admissible golden-field embedding, let lambda, mu be eigenvalues
of the lifted norm-one rotors. Let their orders be r,s. The two signs
of trace equality require lambda^i=mu^(±j). Then r divides i*s and
s divides j*r, since the order of either common phase divides the
other rotor's order. Hence r/gcd(r,s) divides i and s/gcd(r,s) divides
j. For certified divisor/multiple intervals r_0|r|r_1 and s_0|s|s_1,
the weaker but rigorous divisibility conditions are

    r_0 / gcd(r_0,s_1) divides i,
    s_0 / gcd(s_0,r_1) divides j.

The lattice index lcm(r,s) lies between lcm(r_0,s_0) and lcm(r_1,s_1)
in the divisibility order. Bounds contract by gcd with M(W), the
complete period envelope. To certify an order r, check a multiple
annihilates the eigenphase and division by each prime divisor fails.
If a composite cofactor of the candidate order remains unfactored,
only the certified prime-power divisor is used as a lower bound.
All 27 roots treated as prime in these audits have recursive
Pocklington or trial-division certificates in prime_certificates.json;
the verifier uses integer arithmetic.

## Shortest relationship radius in a known prime field

For both residual orders equal to the prime ell, both eigenphases
a,b generate the same cyclic group. With known p, compute
a logarithm d such that b=a^d by baby-step/giant-step in that *known*
prime field and verify the power identity. This is not a factor
algorithm for N. The signed relationship lattice has basis
(ell,0),(d,1): its elements are the integer pairs (i,j) satisfying
i=d*j (mod ell).

Use integer Gauss reduction to obtain a basis u,v with determinant
absolute ell. If a candidate u has max-coordinate norm B, every
lattice vector x with max-coordinate norm <=B has integer coordinates
a,b in this basis and

    |a| <= floor(B*(|v.x|+|v.y|)/ell),
    |b| <= floor(B*(|u.x|+|u.y|)/ell).

This follows from Cramer's rule. Enumerate the entire finite coefficient
box, excluding zero; minimizing the maximum absolute coordinate gives
an exact shortest radius. Trace equality permits either sign by taking
absolute coordinate values.

For the 143-bit sample, seven eligible pair/embedding combinations
have equal exact residual order ell=2732680405303, a prime unchanged
as M grows from width 65536 through width 1048576. Within those seven,
the shortest radius is pair 3 at one split golden embedding:

    d=1184704224749
    u=(-276890,-466427)
    v=(-4390309,2473624)
    |det(u,v)|=2732680405303
    B=466427
    coefficient bounds |a|<=1, |b|<=0

Hence the shortest signed nonzero relation for this embedding is
exactly ±u, not merely an upper-bound estimate. This diagnostic
does not rule out earlier collisions at other embeddings or other
pair classes. Independent full quaternion powering at its disclosed
coordinates proves that the trace norm GCD on N is proper.
The conditional *search* uses only pair 3 and rounded-up axis 524288,
not these coordinates, factors, field embedding or logarithm.

For the 191-bit sample, the smallest audited exact index is
763476243770916036516803 at envelope width 65536;
it contracts to 7333572610592141129 at width 262144 and remains there
at 1048576. The sufficient square search radii from the pigeonhole
inequality are 873771276576 and 2708056980 respectively for the
equal-order combinations. They are sufficient radii, not proven
lower bounds on the shortest observed relationship. Incomplete base
rank certificates must not be interpreted as rank 1.
