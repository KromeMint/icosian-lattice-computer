# Native prime-family closure: v0.9 proof obligations

Let T(a,b)=(b,a+b) over Z/NZ, v=(1,0), F_0=0,F_1=1. The mathematical source note proves the scalar shift law, golden norm, projective fixed-direction classification, and prime family identity.

## 1. Signed overlap and phase

T^k v=(F_(k-1), F_k), including k=0 with F_(-1)=1. det(T)=-1, T^2=T+I and T^d=F_(d-1)I+F_d T. Thus for j<=k,

$$
\det(T^jv,T^kv)=(-1)^j F_{k-j}.
$$

In a prime field p, the exact projective rank L=rho(p) is the least positive zero of F_d mod p. The zero indices are precisely multiples of L: scalar powers of the invertible matrix T form a subgroup of its finite cyclic group. The p+1 projective points consist of f fixed directions and K uniform orbits of length L, so

$$
p=KL+\epsilon,\quad \epsilon=f-1.
$$

Here epsilon=-1 for p=2,3 mod 5, +1 for p=1,4 mod 5, and 0 for p=5. The odd-prime full matrix return is completely determined by L:
- odd L: T^L=cI, c²=-1, hence M=4L;
- even L: A=T^(L/2) is nonscalar but A²=cI. Cayley–Hamilton forces trace(A)=0; hence c=-det(A)=(-1)^(L/2+1). M=L if L=2 mod 4; M=2L if L=0 mod 4.
- p=2: M=L=3.

## 2. First-nonunit closure theorem (no factorization of the exponent)

For N>1, let G(d)=gcd(F_d,N), and H=floor(sqrt(N))+1. Suppose N is composite. A smallest prime divisor p satisfies p<=sqrt(N), and its rank L_p divides p-epsilon(p) by the preceding formula, so L_p<=p+1<=H (including p=5, rank 5). Therefore G(L_p)>1.

Consequently if G(d)=1 for every 1<=d<=H, N is prime. If the first d with G(d)>1 gives a proper gcd, this is a factor. If that first d=L gives G(L)=N, every prime divisor p of N has rank exactly L. Indeed each p divides F_L, and a smaller rank would contradict G(d)=1 for d<L. This proves that all prime divisors belong to one common family **without factoring L or N±1**.

For odd N coprime to 5, every such p is of the form p=kL+epsilon(p), with k>=1. If L is odd then k is even. Hence the lower bound B(L)=L-1 (L even) or 2L-1 (L odd) holds. If B(L)^2>N, N is prime. Otherwise the finite candidate list with d=kL±1, 3<=d<=floor(sqrt(N)), gcd(d,10)=1 and the appropriate epsilon residue, contains the smallest prime divisor if N is composite. Exhaust that list to prove prime, return a divisor if found, or stop with UNKNOWN_FAMILY_BUDGET. It is safe to test composite candidate values; any hit is a proper factor.

Importantly, same-family closure is not in itself primality. For 4181=37*113 the common rank is 19; for 5777=53*109 the common rank is 27. Direct candidate restriction resolves both prior failure controls. This extension does not promise an efficient worst-case family fallback.

## 3. Coverage by folded native directions

For a positive budget B<=H let s=ceil(sqrt(B)), r=ceil(B/s). The baby indices j=0..s-1 and giant indices is, 1<=i<=r, represent every gap d=1..B uniquely by d=is-j. The last row may contain padded gaps above B; these are not credited as covered.

Every seed direction is primitive because T is invertible. A nonzero nonunit coordinate exposes a proper gcd with N; for this orbit it is exactly a Fibonacci gcd at the corresponding exponent, independently certified. Otherwise a direction has either affine representative (1,x) with unit denominator or infinity (0,1) with unit second coefficient. For two affine representatives, the signed determinant differs from x-r_j only by a unit, preserving gcd with N. Two infinities give zero determinant; exactly one infinity gives a unit determinant.

Construct the monic polynomial P(X)=product(X-r_j) over the affine babies. At each affine giant x, gcd(P(x),N)=1 if and only if every affine pair in that row has unit determinant. If gcd is nontrivial, it can represent one full collision or several partial collisions, so inspect the individual overlaps in increasing gap order. Infinity pairs are handled separately. The first nonunit row can be searched individually in O(s) checks; earlier completed rows certify the gap prefix. The direct baby prefix also detects any earlier nonunit Fibonacci coefficient. A proper coefficient gcd discovered during giant construction may validly terminate earlier than the planned rows (possibly at a padded coordinate), and is logged separately, without crediting unexamined prefixes.

Thus the implementation proves exactly the first-nonunit theorem when it completes, or returns an explicit bounded unknown. Full coverage of the gap prefix is distinct from the candidate fallback budget.

## 4. Exact polynomial arithmetic in composite modulus

All coefficients are reduced in [0,N-1]. A product coefficient is at most min(len(A),len(B))*(N-1)^2. Packing into integer digits of width w bits strictly exceeding log2 of that bound guarantees no carry between slots. Multiplying packed positive integers and unpacking then reducing gives exact polynomial multiplication. The two packed integer backends must agree bit for bit.

For polynomial evaluation, a monic product tree of linear factors X-x permits remainder propagation to each leaf. Division by a monic polynomial works over any commutative residue ring, even with zero divisors. Reversal yields a polynomial with constant 1, invertible as a formal series; Newton iteration g'=g(2-bg) doubles the number of correct inverse coefficients, by 1-bg'=(1-bg)^2. No inverse of an arbitrary ring coefficient is taken. Monic division and exact high-term cancellation are checked in code.

With s about N^(1/4), the product/remainder trees use O(M(s) log s) modular polynomial arithmetic under a fast multiplication model, with O(s log s) coefficient storage in the present implementation; M(s) denotes the cost of polynomial multiplication, not signed scalar period. Candidate family fallback and coefficient normalization costs are separate. Actual timings depend on the backend and instance. This is not a new asymptotic factorization record.

## 5. Scope and clock mapping

The exact inherited carrier contains 120 unit icosians in four H30 cycles with antipodes at tick 15. Logical row i maps to lap=floor((i-1)/120), tick=floor(((i-1) mod 120)/4), clock=(i-1) mod 4. This is a bijection per lap, not an assertion that finite H30 alone generates all arbitrary periods or that hardware executes in constant time. Future work may use those disjoint lanes for concurrent exact block evaluation, but no hardware benchmark is claimed.
