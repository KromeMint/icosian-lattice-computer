# Exact golden differential chains, nonredundant parameters, and polynomial closure lifts
2026-12-08 — Aaron Stewart / Prime Framework IAM. All rights reserved under existing repository terms. No new license granted.

Follow-on to EXACT_H30_PROJECTIVE_CLOSURE_AND_FIELD_RECOVERY. Same synthetic-factor-only test discipline. The new methods exploit exact algebraic identities; differential Euclidean addition chains and polynomial extensions of stage two are established categories of elliptic-curve factoring algorithms. These experiments demonstrate specific carrier arithmetic and scheduling, not novelty of those categories or a general fast factorization algorithm. Physical pentlet implementation remains untested.

## 1. Normalized exact chord and golden split

After the existing unit checks, replace A24,C24 by A24/C24,1. In a golden pair ring inversion is conjugate times inverse norm; all nonunit norms have already been tested by gcd. The normalized doubling has five ring multiplications rather than seven (counting squares); no per-tick division. The binary control also omits the unneeded final neighboring point update. Every addition remains the exact differential formula from the preceding proof.

For scalar k>=5, choose r to be nearest k/phi using the fixed ratio 1134903170/1836311903. Initialize points A=[2]P, B=P, C=A-B=P and integer distances d=k-r,e=2r-k. Both positive when chain is selected; d*A+e*B=kP. Only x projective coordinates are maintained, so C sign is immaterial. Swap d,e and A,B as needed so d>e, replacing C by -C (same x). The allowed updates preserve the exact weighted sum and difference:

* subtract: d'=d-e, e'=e, A'=A, B'=A+B, C'=-B;
* large even d: d'=d/2, A'=2A, B'=B, C'=A+C, computed by differential addition with known difference B;
* large both-odd d,e: d'=(d-e)/2, e'=e, A'=2A, B'=A+B, C'=C.

Every update reduces d+e and keeps both positive. At d=e, return [d](A+B) via the binary chain. The final d need not equal the initial gcd because parity steps can remove common factors; the invariant is the weighted group identity, not a gcd claim. Use the chain only when the integer operation-count estimate beats binary, otherwise fall back. Values k>50,000,000 use binary, avoiding overflow from the fixed-ratio product; all tested polynomial lifted scalars are <2^63. The code reserves a cap for chain cost estimation. Exact finite field x formulas may give (0:0) on exceptional inputs. A proper gcd from such a coordinate is a valid factor; it is not necessarily an affine closure. Do not conflate these.

Independent symbolic verification: 50,000 scalars, all distance invariants passed, 44,135 selected golden routes. The binary comparison used 1,913,752 chord operations; selected routes 1,611,282, 15.80% fewer. Independent actual finite-field checks (ordinary, split and inert): 1,106 valid coordinate outputs matched affine scalar multiplication and 152 undefined-coordinate cases explicitly separated. One compiled audit also compared all 1..1000 scalar cross determinants against the binary control; this alone does not exclude simultaneous undefined outputs.

Matched 160-bit cases, same input, seeds and bounds, old projective control versus normalized binary and golden chain. Other hard experiments ran concurrently, so do not claim isolated timing superiority; exact ring multiplication counts across completed and winning curves are more informative:

| Fixture | Engine | Ring products | Wall s | Result |
|---|---|---:|---:|---|
| prior golden hit | old | 12127778 | 6.763 | factor |
| same | normalized binary |10718430|6.355|factor|
| same | golden chain |10014690|4.463|factor|
| prior negative | old |26124472|4.155|unknown|
| same | normalized binary |23305776|3.658|unknown|
| same | golden chain |21898296|4.004|unknown|

Fewer multiplications are genuine; negative-case wall time is not monotonically improved. The unit setup inversion, chain branch cost and actual product types also matter.

## 2. Curve parameter quotient and Fibonacci selection

For the existing seed sigma define t=(sigma^2-5)/(4*sigma)=u/v. Curves use x0=t^3 and A=(1-6*t^2-3*t^4)/(4*t^3), with B=x0*(x0^2+A*x0+1). For units:

    t(-sigma)=-t(sigma), t(-5/sigma)=t(sigma), t(5/sigma)=-t(sigma).

Equal t gives the same curve and seed. Negated t gives A'=-A,B'=-B,x0'=-x0; x'=-x,y'=y maps the full group and seed, preserving every closure. In golden pairs conjugating sigma conjugates every coordinate and norm; split conjugates exchange embeddings, inert conjugation is a field automorphism. Thus canonicalize t under sign and golden conjugation, not every sigma independently. This is an exact whole-modulus equivalence, not a test for unknown per-prime coincidences. Optional bounded curve-parameter ledger implements the quotient before stage one, after unit checks; it is distinct from a visited-orbit table. Prime control p=101, 120 candidate seeds, removed 83 redundant valid curves and returned UNKNOWN (not a false composite factor). The large benchmark runs below did NOT use the optional canonical ledger.

Independent small field audit: 1,804 valid seed parameters, 350 canonical classes, 5,412 sign/inverse equivalence checks, 988 inert conjugate pairs, 239 split-conjugate pairs; all actual checked point multiples agreed.

A second family uses exact pair evolution (a,b)->(b,a+b), independent seeds every ten curves. Golden lane preserves the pair; rational lane uses trace 2a+b, not the norm (absolute norm repeats and would be redundant). Matched 18 fixtures per mode (six each of 96,112,128 bits, 8 curves, B1=10000,B2=1000000): rational 11/18, Fibonacci rational 10/18, golden 8/18, Fibonacci golden 10/18. All 39 successful closures passed affine replay. Neither family consistently dominates; no statistical general superiority claim. The exact parameter quotient remains true regardless of selection yield.

## 3. Square and shifted-square closure

Let a=mD, b=j with the same h30-derived arm representatives, D=30*7*11 or 30*7*11*13 (30030) or 210. Test the same prime-mask condition on a-b or a+b as before; compare [u]Q and [v]Q x-coordinates with u=a^2+c,v=b^2+c, c=0 or 1. For valid projective points the determinant vanishes iff [u-v]Q=0 or [u+v]Q=0. Thus

    u-v=(a-b)(a+b),
    u+v=a^2+b^2+2c.

The difference retains every old prime-order closure and may handle combined factors; the sum can have prime factors outside [B1,B2]. It does not make all larger primes reachable. A different c preserves the same difference but changes the sum. There is redundancy on the shared difference; do not claim all extra comparisons are independent. The prototype recomputes lifted giant and baby positions with scalar chains (no exact quadratic x-only rolling recurrence claimed). Fixed route point counts are phi(D)/2, hence 24,240,2880 for 210,2310,30030. The 128-determinant batch and public sieve are retained. More routes are a genuine memory/work tradeoff.

First matched study: 32 fresh 80--128-bit fixtures, 4 curves per run, B1=3000,B2=300000, D2310. Linear and square each 11/32, identical success set; no beyond-bound result. Larger matched study: 144 independently generated 48/64/80-bit fixtures (48 per width), B1=300,B2=10000,D210, 2 curves. 432 trials, 204 exact factors, 228 unresolved:

| Lift | Factors | Actual phase closures | Undefined-state factor only | Residual beyond B2 |
|---|---:|---:|---:|---:|
| linear |67|62|5|0|
| square |69|62|7|4|
| shifted square |68|59|9|2|

All proper gcds and integer products were independently replayed. Undefined projective cases are identified by independent affine replay, not labeled valid returns. Six beyond-bound witnesses (five distinct fixture/prime-order combinations): 15881,12473,12269,11677 (twice, different lift),10337. Three fixtures missed by linear were solved by a lifted route. For example residual prime 15881 with D210,m23,j17: a=4830,b=17, a-b=4813 is a scheduled prime; u+v=23329189=15881*1469. The independently recovered point after stage one has exact order 15881, so this is true extra coverage beyond B2=10000. Stage-two polynomial closures are verified by evaluating both signs in the field, factoring the annihilator, and reducing to minimal order. Four of six beyond-bound witnesses appear in the square family, two in the shifted family; the 11677 hit is shared, not independent evidence of two distinct residual orders. Small statistical samples do not establish overall factoring rate gains.

## 4. Hard balanced cases and diagnosed limits

Six fresh blind linear cases B1=500000,B2=40000000,D2310,96 planned curves each, cap360s, concurrent. All reached cap unresolved; completed curve counts: 208 idx0=80, 208 idx1=91, 224 idx0=74, 224 idx1=33 (mixed), 240 idx0=84, 256 idx0=67. Total 429 completed curves. No factor was planted, smoothness was not selected, factors are disclosed only after solver runs. Exact primality proofs cover the two diagnostic fixtures; other failed-fixture primes were generated by nextprime and independently probable-prime checked. Timeout is neither proof of primality nor proof of impossibility.

Post-run diagnosis on the first curve of 208 idx0 and 256 idx0, both prime residues independently: replay M=lcm(1,...,500000) in the actual field, compare the compiled projective x state to the independent affine state, then use m=6325, baby j=0..m-1, giant i=1..ceil(40000000/m). Every positive k<=40000000 has representation i*m-j. No baby duplicates or qualifying giant collisions in any of the four prime fields proves no order <=40000000 in those particular residual states. This diagnostic table is post-run verification work, not part of the factor search or a claim of RAM-free implementation. Other attempted curves were not individually order-counted.

Four fresh quadratic cases, D30030, B1=250000,B2=20000000,128 planned curves, cap240s. Actual outcomes:

| Width | Index | Mode | Outcome | Wall s | Completed preceding curves |
|---:|---:|---|---|---:|---:|
|200|2|rational|factor|117.285|49|
|200|3|fib-rational|TIMEOUT|240.012|74|
|208|2|rational|TIMEOUT|240.016|92|
|208|3|fib-rational|TIMEOUT|240.009|108|

200-bit balanced factor certificate (both factors 100 bits):

    N=1008113473180658422531803394621890143555703394547194105518677
    p=820837229431116403510462633247
    q=1228152716561521407804220935691
    sigma=407607898, zero-indexed curve 49, D=30030,m=269,j=14471
    a=8078070, b=14471, a-b=8063599, a+b=8092541
    delta=722686941356443204173877408023431363495642123636396168603614
    gcd(delta,N)=p
    u+v=65255424334741=421*16649*9309929
    actual residual order=9309929 (prime), independently verified.

This actual residual order lies *inside* B2=20000000; hence the success establishes the quadratic implementation at higher width, not that polynomial extension was necessary on this case. A linear route with the same curve and bounds could detect that residual prime eventually. This is a new prime-curve-path milestone, not a replacement for the separate prior balanced 296-bit relation collector. All other larger runs remain unresolved.

## 5. Recovered 100-bit field and fixed route count

As in the prior count proof, the verified residual prime ell=9309929 divides the cardinality C on the recovered p field. The curve's short-cubic conversion is exact. Restrict C to ell multiples in the exact Hasse interval, solve [j]([ell]P)=-[ceil(L/ell)]([ell]P), validate actual annihilation, reduce to a minimal point order and use uniqueness in the original interval. A fixed set of 30 Fibonacci routes and two moving states produces an independent candidate; no known group order input. Exact twist count is independently certified. New witness:

    p=820837229431116403510462633247
    C=820837229431117571655998892096
    twist=820837229431115235364926374400
    seed_order=102604653678889696456999861512
    narrowed interval=389262122 candidates
    fixed-route steps=123112, retained routes=30, 0.837746 s

Timing starts after factor search and affine witness setup, includes order reduction and uniqueness verification, not twist construction or prior factor finding. Exact recursive prime proof DB includes all successful integer-factor pairs, diagnostic field primes, and group-order factor primes; 687 proof nodes for 211 requested primes, largest width 128 bits (diagnostic field). Partial n-1 certificates are accepted only when their certified product F divides n-1 and F^2>n with the required witnesses. Each prime divisor of F is recursively verified. This is also independent exact primality evidence for the new 100-bit factors. Scope: no general point count oracle on arbitrary unknown 100-bit curves, and no factorization of arbitrary 256-bit balanced products demonstrated. The hard tests indicate further progress requires order coverage or better family structure, not merely faster chord operations.
