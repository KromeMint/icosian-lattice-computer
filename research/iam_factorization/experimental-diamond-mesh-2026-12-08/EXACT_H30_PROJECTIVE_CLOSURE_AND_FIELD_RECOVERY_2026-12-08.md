# Exact h30 projective closure, lifted routes, and recovered prime-field point counts
2026-12-08 — Aaron Stewart / Prime Framework IAM. All rights reserved under the existing repository terms. No new license granted.

This extends the composite golden curve experiments and bounded inverse from earlier in the corpus. The method here is an exact two-stage elliptic-curve factoring construction over the unknown composite residue algebra; the Montgomery x-coordinate formulas, smooth-order multiplier and sign-paired stage-two comparison are established arithmetic primitives. The h30 partition and its lifts are a concrete schedule, not a demonstrated mapping to physical pentlet clocks, not a novel general factoring complexity claim. Only synthetic independently drawn prime fixtures are tested. Previous relation-collector capability (296-bit balanced) is separate from both the previous direct geometric search and the present curve-closure solver.

## 1. The two-component residue algebra

Carry the pair a+b*phi over Z/N, with phi^2=phi+1. Product and conjugation are

    (a,b)(c,d) = (ac+bd, ad+bc+bd)
    conjugate(a,b) = (a+b,-b)
    norm(a,b) = a^2+ab-b^2.

A unit pair has invertible norm and conversely, because its product with its conjugate is its scalar norm. A proper gcd(norm(d),N) is an exact factor certificate. If the gcd is N, inspect coefficient gcds; no proper gcd means unresolved, not factor. Rational lane is the same scalar-modulus arithmetic without the second component. Golden lane retains both components through every curve operation; conjugate projections are not counted as independent integer factors.

For a known prime p!=5, the golden polynomial either splits and gives two ordinary prime-field embeddings, or is inert and gives one quadratic field. Unknown factors are never passed to the engine. The curve family uses independently seeded sigma (scalar or golden pair):

    u=sigma^2-5, v=4*sigma,
    U=u^3, V=v^3,
    A24=(v-u)^3(3u+v), C24=16*U*v,
    A=4*A24/C24-2, x0=U/V,
    B=x0*(x0^2+A*x0+1).

The seed (x0,1) lies on B*y^2=x^3+A*x^2+x. Reject nonunit setup terms C24,A24,A24-C24,u,v and the numerator C24*V^3*B. The latter is U*(C24*U^2+(4*A24-2*C24)*U*V+C24*V^2). The smoothness condition is B*(A^2-4)!=0; unit guards imply it in every residue field. A proper gcd during setup is already a factor. No initial inversion is needed in the implementation.

## 2. Exact projective chord updates

Represent x(P) by (X:Z), infinity by (1:0). The group law on the affine curve comes from intersecting the line y=y0+s(x-x0) with the cubic; the sum x-coordinate is B*s^2-A-x0-x1. At a nonvertical tangent s=(3*x0^2+2*A*x0+1)/(2*B*y0). Substitution and cancellation give the x-only doubling relation x(2P)=(x^2-1)^2/(4*x*(x^2+A*x+1)). With a=(X+Z)^2,b=(X-Z)^2,e=a-b, the scaled projective form is

    X2 = C24*a*b,   Z2 = e*(C24*b+A24*e).

For two points P,Q with known difference D0=P-Q, put

    a=(Xp-Zp)*(Xq+Zq), b=(Xp+Zp)*(Xq-Zq),
    Xsum=Zd*(a+b)^2, Zsum=Xd*(a-b)^2.

This follows by eliminating the slopes of P+Q and P-Q: their x-coordinate product equals ((xp*xq-1)/(xp-xq))^2. These homogeneous expressions extend to regular limiting projective cases; (0:0) is undefined, and the engine must not treat it as a valid coordinate. Nonunit Z or cross determinants still yield only *proper gcd* factors. Independent affine replay verifies each successful claimed closure. Tests on small scalar, split and inert fields checked 2112 ladder outputs and 869 differential additions against affine coordinates and identified 91 undefined-coordinate cases explicitly rather than counting them as matches.

Stage one multiplies the seed by each prime power p^floor(log_p B1), i.e. M=lcm(1,...,B1), using a differential binary ladder retaining adjacent multiples. A proper gcd from a stage-one Z coordinate indicates a residue closure (or degeneration); the affine replay independently distinguishes that. Every successful stage-one result in this batch has an actual affine closure.

## 3. Four base arms and nonredundant lifts

For even period D with all its prime factors <=B1, every prime ell in (B1,B2] has a unique representation ell=mD +/- j, 0<j<D/2, gcd(j,D)=1. Pair opposite signs because x(-Q)=x(Q). At D=30 the four representatives are precisely 1,7,11,13. For D=210 and 2310, 24 and 240 representatives, respectively, each projects modulo sign back to one of the four base arms. For these tested periods the stage-one floor B1>=3000 ensures all period primes were included.

For Q=[M]P, retain [j]Q for each arm. Walk [mD]Q by differential addition using the previous two points and [D]Q. If one candidate prime ell=mD +/- j kills Q in a residue field, then [mD]Q=+/-[j]Q, hence

    delta = X_(mD)*Z_j-X_j*Z_(mD) = 0 in that residue field.

Conversely, for valid field projective points, delta=0 implies equality up to sign (including infinity), so one of mD-j,mD+j kills Q. If both possible signs are prime, the x comparison need only be evaluated once. A prime candidate on one sign does not guarantee the vanishing sign is that prime; the independent replay checks both. In the golden algebra a single vanishing embedding suffices for the norm gcd. Stage two processes at most 128 determinants per batch, multiplies them in the residue algebra, and isolates a proper gcd by replaying individual determinants if the product norm has nonunit gcd. No retained visited-orbit table; fixed comparison points plus rolling two giant points, a bounded determinant batch, and a public prime sieve. The sieve and the 128 entries are real memory, not physical carrier memory or RAM-free execution.

## 4. Blind synthetic test results

Generate independent next-primes using fixed RNG seeds, select only requested bit lengths, p!=q and a balanced box for balanced tests; no selection by smoothness or deliberate closeness. N, B1, B2, curve cap, seed and mode are the only solver inputs. Post-run product and independent prime tests are performed by the harness. The previously failed 126/128 fixtures are replays, not new random trials. Concurrent batches use wall times including contention. The matched lift sample runs sequentially with identical input, bounds, seed and curve mode; a different D can change batching order of hits, so same wall comparisons are illustrative, not universal.

| Batch | Trials | Factored | Unresolved |
|---|---:|---:|---:|
| matched scalar/golden, 64--128 bits, B1=3000,B2=300000,4 curves |30|15|15|
| balanced 112--144, B1=20000,B2=2000000,20 mixed curves |6|3|3|
| unequal 160--320, small factors 48--64 bits, 16 mixed curves |8|5|3|
| escalated balanced 126--160, B1=100000,B2=8000000,48 curves |8|7|1|
| matched D=30,210,2310 on 160-bit positive and neg, cap8 |6|3|3|
| fresh balanced 176/192, D=2310,B1=200000,B2=16000000,64 curves |4|3|1|
| Total projective |62|36|26|

These are solver trials, not 62 distinct integers, since matched comparisons and increased budgets reuse fixtures. All 36 successful gcd witnesses reproduced actual field closures under independent affine addition. 26 unresolved are not primality certificates. Selected outcomes (wall seconds):

| Width | Smaller factor bits | Outcome | Mode of successful curve | Time |
|---:|---:|---|---|---:|
|126|63|old direct timeout, now factor|rational, stage1|15.468|
|128|64|old direct timeout, now factor|rational, stage1|0.923|
|128|64|fresh factor|rational, stage2|3.721|
|144|72|3/3 factored in escalated batch|rational|0.506,4.951,28.420|
|160|80|2/3 factored|golden and rational, stage2|9.984,83.328|
|176|88|2/2 factored|rational stage2 and golden stage1|12.145,92.588|
|192|96|1/2 factored|rational stage2|82.489|
|192|96|unresolved after 64 curves|mixed|132.272|
|256|64|one unequal factor|rational stage2|5.643|

The 128-bit old direct scan completed its 600-second cap unresolved, as did 126. Both now have N-only curve-closure solves. That is a different algorithm, not a new direct weighted-direction record. The 192-bit product certificate:

    N=3265780537980961599094742645809199116053462997218364804367
    p=49754955734668054517164127971
    q=65637291597577372491378408677
    sigma=419924679, D=2310, m=116, j=829
    2310*116-829=267131; 2310*116+829=268789
    delta=186376835526833895832518448287362989794825273788085226406
    gcd(delta,N)=p, [267131]([M]P)=0 mod p.

The 160-bit golden stage2 witness:

    N=866667852582028308976304286920853472856460686251
    p=1043912527328204486509399, q=830211181391014454694349
    sigma=(990617305,928196007), D=30,m=80037,j=7
    delta=(608652627557812727618928425454023025804787527668,
           25179533021729701134802232035371013750134675994)
    norm(delta) mod N=135574639843907502327354987996057824237304001845
    gcd(norm(delta),N)=p; root=85889686436456462982657
    actual residual closure at 2401117=30*80037+7.

Matched positive 160-bit fixture (8-curve cap): D30 4.938s, D210 3.551s, D2310 3.500s. Same curve id 3 (zero-indexed), same proper factor. Matched unresolved fixture: 6.861,4.960,4.343s respectively. These show a measured schedule improvement, not an asymptotic gain. The 176-bit golden success came from stage one, so the larger stage-two period must not be credited with generating that success.

## 5. Actual dual Fibonacci conic and trace readout

For g=phi^2=(1,1), norm(g)=1. Preserve the full golden pair through every prime-power multiplication. Tr(a,b)=2a+b and conjugate(g)=g^-1. Thus T(k)=Tr(g^k)=g^k+g^-k and

    T(0)=2, T(1)=Tr(g)
    T(k+1)=T(1)*T(k)-T(k-1)
    T(2k)=T(k)^2-2, T(2k+1)=T(k)*T(k+1)-T(1).

Also norm(g-1)=2-Tr(g); stage-one gcd(T(1)-2,N) is exact. After stage one, for any norm-one g, T(u)-T(v)=(g^u-g^v)*(1-(g^u*g^v)^-1). In a field, trace equality thus means sign-paired equality or inverse. For split prime p the two roots carry reciprocal g, so no second conjugate trace log is necessary; for inert p use Frobenius conjugation. The order divides p-1 or p+1, respectively. The four h30 sign-paired comparisons use a scalar trace recurrence as a *lossless sign-invariant readout* of the norm-one state, not as a replacement for the full pair in the carrier. This equivalent conic is limited by smoothness of these particular field orders and does not expose arbitrary hard factors.

At B1=100000,B2=8000000, 1/14 matched wide cases factored (192-bit unbalanced, 56-bit smaller factor, 0.098s; residual closure tick 422923). 13 unresolved. Independent replay checks the full pair and 512 trace exponent identities across arbitrary odd moduli. No rate or superiority claim. This path is a cheap additional pretest, not a replacement for the projective curve family.

## 6. Close the loop: factor recovery feeds exact point counting

After a factor p is found, its actual residue embedding is determined independently from the stored pair. Stage-two affine replay proves the residual Q=[M]P is killed by the prime ell and is nonzero (the engine checked proper/nonunit Z at every stage); hence ell divides the group order. This is post-factor geometric information, not a way to know p beforehand. Convert B*y^2=x^3+A*x^2+x to a short cubic with X=B*x+AB/3,Y=B^2*y, a=B^2-(AB)^2/3, b=2*(AB/3)^3-B^2*(AB/3). The known field has p>3 and B!=0; this is an invertible curve coordinate change.

If the exact group cardinality C lies in [L,U]=[p+1-floor(sqrt(4p)),p+1+floor(sqrt(4p))], then C=ell*k, with k in [ceil(L/ell),floor(U/ell)]. Find a candidate annihilator by setting R=[ell]P and solving for j=k-ceil(L/ell) in the narrowed interval: [j]R=-[ceil(L/ell)]R. Initial table collision provides a control. A second solver uses 30 fixed positive Fibonacci step sizes and their point translations; retains one tame endpoint, one wild state, distances and those fixed routes. No actual group order, hidden count or target tick supplied. A collision candidate is accepted only if the original point is killed and candidate lies in the interval. Factor candidate C, remove prime powers from the seed order, and prove each proper prime quotient fails to kill the seed. Only if there is a unique multiple of that exact seed order in [L,U] is C proven. If distance wraps, a candidate may fail and the solver retries; no unproved no-wrap assumption is necessary to certify success. Independent Jacobian point multiplication verifies each seed order and its proper reductions.

For the independent twist, choose a nonsquare z and transform coefficients to a*z^2,b*z^3. Predict C'=2(p+1)-C, but prove the twist count independently through exact point-order witnesses whose lcm admits exactly one multiple in [L,U]. All factor primes in the resulting point-order decompositions have recursive certificates. Counts:

| p bits | p | C | C' | Residual ell |
|---:|---:|---:|---:|---:|
|80|1043912527328204486509399|1043912527328988800060868|1043912527327420172957932|2401117|
|88|244313470105601722947901103|244313470105599530202281760|244313470105603915693520448|5031683|
|96|49754955734668054517164127971|49754955734668240834656810672|49754955734667868199671445272|267131|

| p bits | Before interval | After interval | Table entries | Fixed route points | Fixed-route steps | Time s |
|---:|---:|---:|---:|---:|---:|---:|
|80|4086881505163|1702075|1305|30|9092|0.0701|
|88|62522120259071|12425688|3526|30|29161|0.1925|
|96|892232756490529|3340056963|57794|30|349747|2.4651|

Fixed-route times start after factor search and affine phase setup; include candidate order reduction/uniqueness verification, not independent twist computation. Initial 88-bit table count+setup+twist took 3.168s; repeated run 2.740s; all logs in count witness files. The 96-bit field count+twist is independently certified, not a 96-bit prime-order logarithm result. The combination recovers a field, its prime residual, cardinality, twist and precise seed order, then carries a bounded inverse without a history table.

## 7. Reproduction and scope

Public verifiers: verify_h30_projective_closure.py, verify_h30_dual_fib_closure.py, verify_h30_prime_certificates.py, verify_h30_recovered_field_counts.py. All use previous exact golden arithmetic or independent affine point operations. Prime proof file covers 415 recursive proof nodes, including 93 requested fixture/order primes. All balanced tested prime factors through 96 bits have recursive exact primality proofs; the 8 larger unequal cofactors were checked by SymPy probable-prime testing and exact multiplication, not included in recursive proof scope. The 36 projective factor closures, one conic closure and three exact field/twist counts passed replay. The four h30 base residue classes are an arithmetic partition; physical deployment and hardware speed remain untested. Smooth-order dependence remains; results are not a general fast algorithm for arbitrary balanced 256-bit products, and no change to the previous 296-bit relation-collector result is claimed. The separate 124-bit direct geometry record remains unchanged.
