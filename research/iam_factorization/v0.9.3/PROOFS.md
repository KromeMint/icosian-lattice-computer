# IAM v0.9.3 — orbit-count exclusion and atlas lift

The exact scalar, projective rank, ordered endpoint and tiled-convolution
proofs from v0.9 through v0.9.2 are inherited. This supplement treats the
new exponent lift. It is a software experiment, not physical H30 hardware
and not a claim of a new complexity-class result.

## 1. Certified exclusion by orbit count

For each prime p other than 2 and 5, let epsilon=+1 for p≡±1 mod 5
and -1 for p≡±2 mod 5. The original projective nonfixed orbit length
rho(p) is the Fibonacci rank, and p-epsilon=K rho(p).
If gcd(F_d,N)=1 for every 1<=d<=B, then every prime divisor p of N
has rho(p)>B. If N is composite, a smallest prime divisor p<=sqrt(N)
therefore has K<=(floor(sqrt(N))+1)//(B+1).
This is an exclusion of candidate smallest-prime families; it does not
imply the larger prime divisor has the same orbit-count bound.

## 2. Exact lift and invariant

In R=Z[phi], psi=1-phi, delta=phi-psi, gamma=phi/psi=-phi^2.
For p not dividing 5, delta is a unit modulo p, and
gamma^d-1=delta psi^(-d)F_d. Hence the order of gamma modulo p
is rho(p). For any positive integer m, order(gamma^m)=rho/gcd(rho,m),
since rho | m j iff rho/gcd(rho,m) | j.

Put e=gcd(rho,m), d=rho/e. On each original nonfixed projective orbit,
the step-m map partitions the rho ordered positions by their residue mod e;
each component has length d. There are e components per original orbit.
Writing K_m=eK gives K_m d=K rho=p-epsilon. When d=1 the lifted
components are newly fixed points; K_m counts components on the original
nonfixed set, not just nonfixed components of the lifted map.
The original ordering is recoverable given the component residue, the
lifted index and the original rho: index r+m j mod rho with 0<=r<e,
0<=j<d. Powering is not a globally one-to-one map on a cyclic group
when e>1; the labels are essential. The implementation searches the
contracted rank and does not retain an arbitrary vertex list.

If original exclusion extends through B, and lifted exclusion through J,
every prime divisor has rho>B and d>J. For the smallest prime divisor,
K<=H/(B+1) and K e<=H/(J+1), where H=floor(sqrt(N))+1.
One may select possible e|m and reject combinations violating these bounds.
Neither K nor e is assumed known.

For any m, d divides (p-epsilon)/gcd(p-epsilon,m), since rho divides
p-epsilon and the order map on divisors preserves divisibility. For odd
p and even m, p-epsilon is even, so d<=(p+1)/2. Thus a complete
lifted search through floor(H/gcd(2,m)) is sufficient for prime/composite
classification. There is no guaranteed stronger contraction for all
prime ranks, because their gcd with m may be 1.

## 3. Public atlas knobs

identity: m=1.
clock30: m=lcm(1,2,...,30)=2329089562800 (all periods through one
30-tick clock, not a claim that all these periods occur physically).
prime200: m=lcm(rho(p): p among the first 200 primes).
All ranks in the small atlas are computed exactly by stripping divisors
of p-epsilon and confirming the minimal period, plus base 2,5.
The lift is a fixed, public integer independent of target N and its
factor witnesses. atlas.json records the ranks, scales and prime divisors.
If gcd(F_m,N)=1, no prime divisor can belong to any original rank
dividing m: one exact overlap eliminates the entire catalog of divisors.
For other ranks the shared factor e is removed by the exponent lift.
Large prime factors of the original rank may remain; an atlas is not
an unlimited compression or an oracle for unknown periods.

## 4. Lifted Fibonacci subsequence and ordered coefficients

Let H_j=F_(mj), V_m=phi^m+psi^m=2F_(m+1)-F_m, theta=(-1)^m.
The roots phi^m and psi^m satisfy X^2-V_m X+theta=0. Consequently

    H_(j+1)=V_m H_j-theta H_(j-1).

Its reverse recurrence is also exact since theta=±1.
For g=gamma^m, P_s(X)=prod_(j=0)^(s-1)(X-g^j),
the shift identity of v0.9.2 still holds. Comparing coefficients gives

    (1-g^j) a_(s-j) = g^(j-1)(g^(s-j+1)-1) a_(s-j+1).

Use g^j-1=delta psi^(-mj) H_j to derive

    c_0=1, c_j=c_(j-1) H_(s-j+1)/H_j,
    a_(s-j)=(-1)^[j+m*j*(j-1)/2] psi^[-m*j*(s-1)] c_j.

These c_j are rational integers by the same ring-unit argument as
v0.9.2; modulo N the batch inverse is performed only after each
denominator has been checked in ascending lifted index. A nonunit
denominator is the first lifted closure. The generator now advances
by the lifted Fibonacci recurrence and exact golden phase.
The triangular convolution and tile transport are unchanged with
lambda=g^s. Each row is a unit times the rational product of H_j
for its consecutive lifted gaps. Scan the row in ascending j using
the same lifted recurrence to find the first nonunit.
A returned witness index is m*j; it is not in general the first
original closure gap. A proper factor must satisfy gcd(F_(m*j),N)
and exact division. No unvisited ordinary gaps are claimed covered.

## 5. Full lifted collisions and original rank recovery

At the first lifted nonunit index j, suppose gcd(F_(mj),N)=N.
For every prime divisor p, d_p=rho(p)/gcd(rho(p),m)=j, because
they all close at j and none at smaller lifted indices.
Thus rho(p)=j e_p, with e_p|m. For every divisor a of m,
p|F_(aj) iff e_p|a. Begin a=m and attempt to divide a by each
known prime divisor ell of m, repeatedly. Test gcd(F_((a/ell)*j),N).
A proper gcd gives a factor; a full gcd permits replacing a by a/ell;
a unit gcd prohibits that removal. If the process ends without
a proper gcd, all prime divisors have e_p=a. Indeed each e_p divides a,
and if any e_p properly divides a there is an ell|a with e_p|a/ell,
which would yield a nonunit gcd for that removal. Removing other prime
factors cannot turn a previous unit test into a nonunit, by divisibility
of Fibonacci indices. Minimality follows. This proof works for
repeated prime powers: an intermediate proper gcd is also a factor,
and full gcd implies each prime individually closes.
Hence all prime divisors have original rank L=aj. The inherited
common-family lower bound and candidate enumeration apply to L,
not merely the contracted rank j (which may be 1).
If no proper factor and full candidate enumeration exhausts, prime;
budget caps remain explicit unknown.

## 6. Resource implications

The lift increases the exponent seed costs by O(log m) ring operations,
not by m. After seeding, coefficient strings and row refinements use
constant-size ring residues and the subsequence recurrence. The public
full-bound guarantee improves by at most the proved factor two here;
actual original ranks may contract dramatically depending on shared
divisors. Tiling and width limits remain as in v0.9.2. A lift may return
an original factor with a different rank than the original earliest
closure. No assertion of polynomial-time complexity or universal
speedup follows. Fresh inputs are selected on non-smoothness only,
and publicly committed ahead of runs; known99 is explicitly a replay.

## 7. Nested lift knob and exclusion transport

For a second lift by t, m' = m t; its contracted rank is
d_(m')=d_m/gcd(d_m,t), and K_(m')=K_m gcd(d_m,t).
This gives an exact compositional ladder with the same invariant
K_(m')d_(m')=p-epsilon. If the old lifted walk is certified
collision-free through J, then the new one is automatically collision-free
through floor(J/t), since an old period divides t times any closing
new index. This lower bound may be weak; tighter transfer requires
information about possible shared divisors. Larger atlas exponents
have a real seed cost proportional to their bit length. No arbitrary
information-compression or universal speedup is implied.
