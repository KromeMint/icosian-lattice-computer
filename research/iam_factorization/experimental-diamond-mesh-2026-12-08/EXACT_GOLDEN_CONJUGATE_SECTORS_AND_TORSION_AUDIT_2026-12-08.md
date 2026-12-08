# Exact golden conjugate sectors and torsion audit
2026-12-08. Follow-up to EXACT_GOLDEN_EUCLIDEAN_AND_POLYNOMIAL_CLOSURE. The algebra, matched factor tests and targeted replay are separate claims. No physical h30/600-cell deployment is asserted.

## 1. Scope correction

All previous projective arm tests compare [u]Q with [v]Q on the same orbit (valid coordinates). They test order divisibility by u-v or u+v, not four independent phase axes. Polynomial lift changes the set of integer annihilators, not the order. The prior 208/256-bit failure probe exhausted low orders only for the first curve in each of two fixtures, not the family. Undefined coordinates can yield a valid factor gcd, but not necessarily an actual affine closure.

The previous 200-bit quadratic witness has residual order 9309929, inside B2=20000000. Direct targeted linear replay with known sigma=407607898, same N, B1=250000, B2=20000000, D=30030 gives

    m=310, j=629, 30030*m+j=9309929
    delta=486934244694988463978826148552082019738050295430380693788986
    gcd(delta,N)=820837229431116403510462633247

See h30_200bit_linear_targeted_replay.txt. Runtime 1.12222 s from the known seed, NOT blind end-to-end and NOT a matched speedup. The original exact recursive prime certificate and residual order verification still apply. An initial local replay substituted the wrong identifying type in the source and did not select the intended seed; it was discarded rather than interpreted as engine failure. Correct replay command is documented below. This confirms the lift was unnecessary on that fixture, not that every polynomial witness is redundant.

## 2. Two actual sectors; no factor required to construct them

Let R=(Z/N)[alpha]/(alpha²-5), alpha=2phi-1, sigma(alpha)=-alpha, N odd, 5 a unit. Choose a,b,c,d in Z/N. Set x=a+b*alpha, y=c+d*alpha, and choose rational coefficients A,B so that B*y²=x³+A*x²+x. Put

    X0=a²+5b², X1=2ab, Y0=c²+5d², Y1=2cd
    F0=a*X0+5b*X1+a, F1=b*X0+a*X1+b
    det=X0*Y1-X1*Y0
    A=(Y0*F1-Y1*F0)/det
    B=(X0*F1-X1*F0)/det

Multiplying out the two components proves the identity. Require units b,det,B*(A²-4). All inverses are computed modulo N; a proper nonunit gcd is itself a factor, whole-modulus zero is rejected. Coefficients A and B are fixed by conjugation, unlike an arbitrary golden coefficient curve where P and its conjugate are generally not on the same curve.

For P=(x,y), the slope joining P and conjugate(P) is t=d/b; the slope joining P and -conjugate(P) is alpha*u, u=c/(5b). Montgomery chord addition gives

    xp=B*t²-A-2a, yp=t*(a-xp)-c
    xm=5B*u²-A-2a, ym=u*(a-xm)-d

The points P+=(xp,yp), P-=(xm,alpha*ym) satisfy P+=P+sigma(P), P-=P-sigma(P), sigma(P+)=P+, sigma(P-)=-P-, P++P-=2P, P+-P-=2sigma(P). Equivalently (xm,ym) is on 5B*y²=x³+A*x²+x, while (xp,yp) is on B*y²=x³+A*x²+x. Both x-only ladders use the same scalar A24=(A+2)/4, no extension-ring products in the search phase.

Over a prime p!=2,5 with nonsquare 5, the two curves are genuinely different square classes. By quadratic-character counting, C+=p+1+sum chi(B*f(x)), C-=p+1+sum chi(5B*f(x))=2(p+1)-C+, f(x)=x³+A*x²+x. The sectors intersect at most in 2-torsion. If r+,r- are point orders then L=lcm(r+,r-) divides order(P) and order(P) divides 2L, since P+ and P- are homomorphic images and their sum is 2P. Their odd-order parts do not have nontrivial intersection as subgroups, even when their orders share an odd divisor. In split fields 5 is square, the two curves are isomorphic and counts are equal; the two projected points may still have different orders, but there is no extra cardinality class. Do NOT equate conjugate sectors with actual physical carrier axes. The identity counts groups, not automatically the seed orders, and is not a direct p-recovery oracle.

Independent affine test: 40 rejected setups, 920 accepted prime/seed pairs, 1261 embedding replays. Inert: 565/579 distinct point orders, 498/579 with an odd prime divisor in minus order absent from plus. Split: 181/341 distinct orders, 50/341 new odd prime. Example p=47, A=36,B=35: (C+,C-)=(60,36), (r+,r-)=(15,18), P+=(19,13), minus represented on 5B by (6,8). Counts sum to 96=2*(47+1).

## 3. Why the generic sector family loses useful structure

The older rational generator is parameterized by sigma, t=(sigma²-5)/(4*sigma), A=(1-6*t²-3*t⁴)/(4*t³), seed x=t³, B=t³*(t⁶+A*t³+1). On nonexceptional prime residues with p>3, factor B:

    B=t³*(t²-1)²*(4t²+5)/4
    h=(sigma²+5)/(2*sigma), h²=4t²+5
    T=(t,1/(t²*h)).

Direct substitution shows T is on E. The Montgomery doubling x-coordinate is (x²-1)²/(4*x*(x²+A*x+1)); substituting x=t gives t. T is finite and not 2-torsion, so [2]T=-T and its order is exactly 3. All denominators are units under the stated nonexceptional conditions. Every nonsingular rational Montgomery curve has order divisible by 4: if A²-4 is square, the cubic has all three distinct rational roots and full 2-torsion; otherwise the characters of (A+2)/B and (A-2)/B are opposite, exactly one x=+1 or -1 lifts to a rational point doubling to (0,0). Combining the rational 3-torsion and the order-4 subgroup implies 12 divides the curve cardinality. This is not a claim that every seed has order divisible by 12. Independent exact field counts and explicit 3-torsion tests passed on 945 valid rational parameters.

The generic conjugate setup retains the Montgomery factor 4 but does not constrain the extra factor 3. This is a mathematical structural cost, not a proof that this alone caused the performance difference. In an inert field C++C-=2(p+1): both counts cannot be divisible by 3 if p=1 mod 3. Thus insisting both sectors always have the previous factor 12 would be impossible over those prime residues. Future constrained designs must distinguish this arithmetic obstruction from purported schedule redundancy.

## 4. Equal-lane matched factor tests

N-only search receives N, B1, B2, lane cap, RNG seed, family mode; fixture factors are used only by the harness/affine replay after search. Same curve search and D=210 linear stage two for all. Generic paired=two parity sectors per family, independent=one plus sector on each new independently sampled generic family, rational=older rational parameter family. Equal cap in searched lanes, not identical end-to-end operations (setup costs omitted from ring-product counter; early hit stops). 90 runs, 6 independent balanced composites per width, B1=3000 B2=300000 max 8 lanes.

| Width | paired | independent | rational |
|---|---:|---:|---:|
|64|6/6|6/6|6/6|
|80|6/6|5/6|6/6|
|96|5/6|5/6|5/6|
|112|0/6|0/6|0/6|
|128|0/6|0/6|1/6|
|Total|17/30|16/30|18/30|

Higher budget: 36 runs, 4 balanced fixtures per width, B1=10000 B2=1000000 max 24 lanes. 128-bit paired 2/4, independent 3/4, rational 3/4; 144-bit paired 0/4, independent 0/4, rational 3/4; 160-bit paired 0/4, independent 0/4, rational 1/4. 63 successful runs total, all integer gcd/products and actual affine closure replayed (51 first study, 12 second). Prime fixtures generated with nextprime and checked with SymPy; no new recursive prime-certificate database for these fixtures. No claim of improved large balanced factoring or general speed superiority. The separate older 296-bit relation collector remains a different method.

## 5. Reproduction

Private engine h30_conjugate_sectors.cpp includes existing h30_golden_euclidean_closure.cpp and changes seed construction, reuses scalar Montgomery ladder. Build g++ -O3 -std=c++17 h30_conjugate_sectors.cpp -lgmpxx -lgmp -o h30_conjugate_sectors. Run benchmark_h30_conjugate_sectors.py 4 or add hard. Public independently replayable math: python verify_h30_conjugate_sectors.py h30_conjugate_matched.jsonl h30_conjugate_hard.jsonl (with prior verifier and GF dependencies adjacent). Raw logs preserved.

For targeted replay only (not blind), make a temporary copy of legacy C++ replacing the exact source declaration Z ua=6+rng()%1000000000,ub=1+rng()%1000000000; by Z ua=key,ub=1; verify the replacement occurs once. Compile -DCLOCK_PERIOD=30030 (default POWER_LIFT=1); arguments N 250000 20000000 1 407607898 rational. Check logged sigma and gcd. The original search implementation remains unchanged.

Next mathematical target: retain rational torsion while adding a complementary order sector, and measure actual order coverage at equal scalar work. A distinct discriminant square-class selection could guarantee a nonsquare at one prime of a semiprime by a Jacobi symbol of -1, but the golden discriminant 5 must not be silently replaced or assumed inert. No new adaptive family or 600-cell physical map tested in this audit.
