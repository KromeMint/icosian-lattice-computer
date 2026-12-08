# IAM v0.9.2 — ordered coefficient recurrence and tiled golden evaluation

This supplement inherits the native ordered endpoint transform, signed
golden overlap, unit-content gcd lemma, complete prime-family driver and
coverage theorem of v0.9.1 (unchanged). It proves the two new exact
optimizations. The arithmetic kernel is not a physical RTL implementation.

## 1. Ordered coefficient relation

Work in R=Z[phi], phi^2=phi+1, psi=1-phi, delta=phi-psi, gamma=phi/psi=-phi^2.
Let P_s(X)=prod_(j=0)^(s-1)(X-gamma^j)=sum_(k=0)^s a_k X^k.
Shifting the ordered root interval by one proves

    (X-gamma^s) P_s(X) = gamma^s (X-1) P_s(X/gamma).

Comparing coefficient X^k yields

    (1-gamma^(s-k+1)) a_(k-1) = gamma^(s-k)(gamma^k-1) a_k.

With j=s-k+1, a_s=1, and gamma^m-1=delta psi^(-m) F_m,
this becomes, in Q(phi),

    a_(s-j) / a_(s-j+1)
      = -gamma^(j-1) psi^(-(s-2j+1)) F_(s-j+1)/F_j
      = (-1)^j psi^(-(s-1)) F_(s-j+1)/F_j.

Consequently, putting c_0=1 and c_j=c_(j-1)F_(s-j+1)/F_j,

    a_(s-j) = (-1)^[j(j+1)/2] psi^[-j(s-1)] c_j.

All c_j are rational integers: the left-hand coefficient belongs to R,
the signed psi power is a unit over R, and R intersect Q = Z.
Thus the relation is an integer-ring identity, independent of numerical
approximations or a field assumption about the eventual modulus.

For gcd(N,5)=1, the denominator F_j is invertible in Z/NZ exactly when
gcd(F_j,N)=1. All denominators are visited in ascending order j=1..s,
including within each fixed block, before the block's inversion. If
gcd(F_j,N)>1 we found the first nonunit gap, because all previous j
were verified units. No later denominator is inspected first and no
division by a nonunit occurs. If gcd=N, the unchanged common-family
driver handles it. This works for composite N and repeated prime powers.

Otherwise a block of denominators d_1,...,d_l has unit product.
Store prefix products Q_j, invert Q_l once, and traverse backwards:
d_j^-1=Q_(j-1)*Q_j^-1 and Q_(j-1)^-1=Q_j^-1*d_j.
Hence only one modular inversion per block, bounded auxiliary storage,
and O(s) modular multiplications/gcd tests to generate coefficients.
Use forward Fibonacci recurrence for denominators and reverse recurrence
for numerators. The signed golden phase advances by a fixed unit
psi^[-(s-1)] and a sign of period four, so every coefficient is generated
in its exact indexed order. This does not claim a new identity for
arbitrary unstructured ordered lists.

## 2. Triangular window transport (no lost row information)

For s fixed, lambda=gamma^s, t_m=m(m-1)/2, let

    A_(s-k)=a_k lambda^(-t_k)     for 0<=k<=s
    B_m=lambda^(t_m).

As in v0.9.1, the convolution coefficient C_(s+i)=lambda^t_i P_s(lambda^i).
For a window of rows i=h,...,h+r-1, form

    B'_m=B_(h+m), 0<=m<s+r.

Then (A*B')_(s+i-h)=sum_(k=0)^s A_(s-k) B_(i+k)
=lambda^t_i P_s(lambda^i). The index range 0<=i+k-h<s+r holds
for every term, proving exact equivalence. The triangular phase starts
at lambda^t_h, jump lambda^h; evolve phase*=jump, jump*=lambda.
A is constructed once in descending coefficient order; its triangular
phase descends by multiplying by lambda^(k-1) as k decreases. Thus the
ordered sequence survives window partitioning. A single known unit
lambda^-t_i restores each exact evaluation. Subsequent windows reuse A.

Every row is the product of golden differences at index gaps
(i-1)s+1,...,is. By the v0.9.1 proof its content gcd is a unit
iff each individual Fibonacci gap is a unit. Inspect each nonunit
row in ascending individual gap order, clipping the final padded row
to B. Return the first proper or full gcd, or certify the entire
covered prefix as collision-free. No interior interval is skipped.
The smaller-width cap changes the rectangular geometry rather than
mathematical coverage; explicitly set --max-gaps to scan beyond width^2.

## 3. Limits and memory

Let B be the gap budget, s the width, r=ceil(B/s), t the tile row count.
Constructing A requires O(s) modular operations plus batch-inversion
costs. Each of ceil(r/t) tiles requires O(s+t) coefficient generation,
one exact packed integer product with O((s+t)(log N+log s)) bits,
and O(t) gcd checks. A direct gap refinement costs at most s Fibonacci
steps for an actual collision (plus at most one padded final row).
The no-carry slot bound is the original v0.9.1 three-lane proof.

Working coefficient storage is O(s+t) instead of O(s+r). Actual GMP
temporaries and bit-size-dependent buffers must be accounted for.
With full B=floor(sqrt(N))+1, balanced width s~N^(1/4) is still
exponential in input bit length. Holding s,t fixed bounds working
memory relative to N's coefficient bit width but increases the number
of windows and total time. No claim of polynomial-time factoring,
P=NP, or a bound on rank smaller than the established p+1.

## 4. Experimental integrity

The random sample generation and public numerical budgets were committed
before the benchmark. The solver receives only N and public budget
parameters, not the factor witnesses or ranks. Sample prime pairs
are distinct and pass only the specified largest-prime-factor
threshold for each of p-1,p+1,q-1,q+1,q-p. The private witness manifest
is separately committed by SHA-256 of canonical JSON; it is revealed
after completion for verification. No sample selection using rank.
The first launcher failed before any solver ran because GNU time was
unavailable; the committed harness amendment replaces it with wait4
resource accounting, without changing solver, inputs or caps.
