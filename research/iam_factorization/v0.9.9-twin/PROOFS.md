# Twin-chord construction and synchronous quaternion displacement

## 1. Native carrier

The stored exact 600-cell unit icosians use doubled golden coordinates.
Clock generator G5*q*H partitions them into four 30-step clocks.
Use two consecutive oriented chord differences x,y on one clock and
u,v on another with equal step size in 1..5. A=x*conj(y), B=u*conj(v).
Here differences and ordered Hamilton products are literal carrier
quaternions, not imported abstract discriminants.
A simultaneous common clock shift conjugates both A and B by G5,
because H cancels against its conjugate. Thus fix start tick 0 on
the first clock, use every relative phase 0..29 on the second, six
clock pairs, five step sizes and both orientations.

For Q+=A B and Q-=A conj(B), writing A=a+v, B=b+w yields scalar
parts ab-v·w and ab+v·w, vector parts aw+bv+v×w and -aw+bv-v×w.
Each norm is norm(A) norm(B); reversing orientation changes
the scalar and plane invariants in general. Multiplying a raw
quaternion by a nonzero scalar does not change its projective rotor.

Let Q=s+v in K=Q(phi), D=v·v. Since v²=-D, the (possibly)
quartic commutative subalgebra of the quaternion algebra is
K[beta]/(beta²+D), beta representing the actual vector v.
Normalize the raw coordinate integer gcd; use s,D from this normalized
quaternion. Eta=Q/conj(Q)=Q²/(s²+D) has norm one and trace
tau=2(s²-D)/(s²+D). Its roots satisfy z²-tau*z+1.
At characteristic zero, trace(eta^k)=2 iff eta^k=1. Since its
algebraic degree is at most four, a finite-order root of unity
has order in {1,2,3,4,5,6,8,10,12}; exact trace recurrence up to
12 suffices. Exclude degenerate and finite words.
Conjugating the entire golden field maps phi->1-phi, preserves
the absolute norm and the closure witness modulo N.
Thus equal tau or its golden conjugate gives the same closure
condition at all nondegenerate modular embeddings.
Deduplication preserves one native representative per class,
not an assertion that every retained class is multiplicatively independent.

## 2. Exact closure criterion and new order families

For odd p not dividing 5 or the relevant norms, reduce K modulo p.
If (5/p)=1 then K mod p = F_p x F_p: two embeddings.
Otherwise K mod p = F_(p²). At each constituent field F_q
(q=p or p²), alpha=s+beta, beta²=-D, Q=s²+D is a unit.
For alpha^n=a_n+b_n beta,
eta^n-1 = 2 beta b_n / conj(alpha)^n.
Thus eta^n=1 iff b_n=0 in the field.
The split/inert quadratic extension gives ord(eta)|q-chi_q(-D):
if -D square, eta is (z,z^-1) in F_q x F_q;
otherwise Frobenius sends eta to eta^-1 over F_(q²).
For inert golden field chi_q(-D)=Legendre(N_K/Fp(D),p),
because q=p² and quadratic character is the norm's character.

The absolute golden norm N_K(b_n)=b0²+b0*b1-b1² detects
zero in either split embedding, or zero in the inert field.
Therefore gcd(N_K(b_n),N) is an exact composite-divisor witness.
A proper gcd is verified by division. No known factor is supplied
to the solver. Base degeneracy gcds are also exact divisors.
Lifting by M(W) contracts each order by gcd(order,M).
The union of embedding orders requires care: a full norm alias
does not automatically imply equal base ranks or permanent retirement.
The new driver records unresolved aliases and continues with other
queries. It does not call UNKNOWN prime.

The field formula admits p²-1 and p²+1 in addition to p±1.
This does not prove any order is smaller than a previous order.

## 3. Four-coordinate folded evaluation

Use the inherited ordered product identity over the modular
golden ring K_N=(Z/N)[phi]. For lifted U=alpha^M, V=conj(U),
g=U/V, Q=U V, T=U+V, and H_j=beta coefficient of U^j,
H_(j+1)=T H_j-Q H_(j-1). The same q-binomial coefficient relation
used in v0.9.6 is valid over K_N provided H_j is a unit:
a_(s-j) = -a_(s-j+1) Q^(j-1) V^(-(s-1)) H_(s-j+1)/H_j.
A golden element is a unit iff its rational norm is a unit;
inverse is conjugate divided by norm. Check every denominator
norm before inversion, and batch-invert products.
Fold as triangular convolution, exactly as v0.9.6, but each
coefficient has basis [1,phi,beta,phi*beta].
Pack at digit offsets [0,1,3,4] in stride 9; product lanes have
exponents phi^i beta^j (0<=i,j<=2), no carries with digit
width selected above the sum of at most four s products
of reduced coefficient integers. Reduce phi²=1+phi and beta²=-D.
For each folded row evaluate norm from L to K and K to Z;
its nonunit gcd detects at least one nonunit H_j.
Refine ordered j by exact recurrence. Every completed prefix
is certified by the folded identity. Full aliases are retained.

## 4. Literal synchronous twin-channel operator

For two norm-one quaternion rotors U,V in a single field,
T(X)=U X V^-1. Left and right multiplication commute, hence
T^k(X)=U^k X V^-k.
Over an algebraic closure the quaternion algebra is matrix
algebra M_2; left/right spectra of this operator are
lambda^±k mu^±k, where eigenvalues of U,V are lambda,lambda^-1
and mu,mu^-1. This can also be seen by diagonalizing both on
opposite sides of a matrix basis; the identity extends to
degenerate eigenvalues by triangularization or polynomial continuity.
The product of four factors (lambda^±k mu^±k -1) is exactly
(Tr(U^k)-Tr(V^k))². Thus displacement singularity is a shared
eigenphase, not necessarily either rotor's identity.
The absolute golden norm of the trace difference provides a
new exact gcd condition over the composite ring.
Trace sequence T_n=tr(U^n) obeys T_0=2, T_1=tau,
T_(n+1)=tau*T_n-T_(n-1) and T_(2n)=T_n²-2,
T_(2n+1)=T_n*T_(n+1)-tau.
Lift both traces and advance both recurrences in lockstep.
If lifted traces are identical in the whole ring, every later
trace difference is zero: safely omit that pair, not declare prime.
Full norm aliases are counted, and the direct reference scan
continues. Only a proper divide-checked gcd is a recovery.
The 21 paired trace classes use simultaneous golden conjugation
and swapping, not independent conjugation of each trace.

This reference cross operator is not yet folded. It is intentionally
a separate post-run experiment. Mathematical simultaneity refers to
paired state evolution; Python does not implement simultaneous
hardware execution of those two state updates.
