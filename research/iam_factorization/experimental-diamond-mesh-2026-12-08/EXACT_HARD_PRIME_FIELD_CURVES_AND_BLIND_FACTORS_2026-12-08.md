# Hard prime-field curve certificates and blind factor controls
2026-12-08 · Aaron Stewart / Prime Framework IAM · mathematical audit.
All rights reserved under the repository's existing terms. No new license is granted.

Continuation of EXACT_PRIME_FIELD_CURVES_AND_CLOCK_REDUCTION, EXACT_PRIME_CURVE_FACTORIZATION, and EXACT_CHART_ORBIT_DIRECTION_PROJECTION. This audit distinguishes three measurements: exact curve-group cardinality for *known prime fields*, arithmetic and native carrier transport at large prime characteristics, and blind factoring of composite integers. None implies the others. The tests concern synthetic mathematical inputs.

## 1. Prime certificates (no probabilistic acceptance)
For a prospective prime p, construct a prime r with r dividing p-1 and r²>p. Let a satisfy
    a^(p-1)=1 mod p,
    gcd(a^((p-1)/r)-1,p)=1.
For every prime divisor t of p, the multiplicative order of a modulo t divides p-1 but not (p-1)/r. Therefore r divides the order and r divides t-1. So t>r>sqrt(p); p cannot have two prime factors counting multiplicity, and p is prime. Certify r recursively, with small leaves checked by trial division.

The auxiliary proof database for smaller arbitrarily generated primes uses the full factorization p-1=product r_i^e_i and one witness for each r_i with the same congruence and gcd conditions. Every prime divisor t of p must have r_i^e_i dividing t-1 for each i; hence p-1 divides t-1, implying t>=p. The verifier checks the factorization and witnesses recursively. Fast library primality tests were used to screen candidates and construct certificates, but the certificates do not rely on the library's probable-prime outcome.

## 2. Curve order without point enumeration
Let F be the field with q elements (q=p or q=p² when the golden polynomial is inert), E: y²=x³+A*x+B, 4A³+27B² nonzero. Use the previous two golden embeddings A=phi and A=psi=1-phi. For the original curve B=1 and seed P=(0,1). The established elliptic curve cardinality bound, used here as a mathematical input rather than derived anew, is
    (|E|-q-1)^2 <= 4q.
Put H=floor sqrt(4q), L=q+1-H, U=q+1+H. The interval width is w=U-L+1. Set m=ceil sqrt(w). Construct the finite table jP, 0<=j<m, retaining the least j at repeated points. Step from -LP by -mP until matching jP. Then (L+i*m+j)P=0, with L+i*m+j<=U. A collision exists since |E| lies in the interval and annihilates P. This identifies a multiple of the point order, not necessarily the group cardinality. The interval search is not a new group-order theorem or an arbitrary-size curve-order algorithm.

For the matched multiple n, factor n and remove each prime divisor as long as the smaller multiple still annihilates P. The result r is the exact point order because rP=0 and (r/ell)P!=0 for every prime ell dividing r. Obtain additional point orders if needed, and let M be their lcm. Every point order divides |E|; therefore M divides |E|. If ceil(L/M)=floor(U/M)=k, then |E|=kM uniquely. The independent verifier uses inversion-free projective scalar multiplication rather than the affine interval collision implementation. It verifies each prime factor's proof and the actual point-order certificates. No enumeration of the field's point set is used. This consumes O(q^(1/4)) table storage/steps per search, ignoring scalar and arithmetic costs; it does not scale to arbitrary 256-bit field orders in seconds.

## 3. Independent twist and phase witnesses
For a nonsquare d, form E_d with A'=d²A, B'=d³B. Setting x=d*u makes the twist right-hand side d³ times the original right-hand side. Multiplying a nonzero value by a nonsquare reverses the quadratic character, with zero preserved. Thus |E|+|E_d|=2(q+1). Compute E_d cardinality independently using fresh point-order certificates, not by subtraction. Verify the sum.

For seed order r, write r as the product of coprime prime powers u. Project P to P_u=(r/u)*((r/u)^(-1) mod u)*P. The scalar multiplier is 1 modulo u and 0 modulo every other prime power. It follows that |P_u|=u and sum P_u=P. At any tick k,
    kP=sum_u ((k mod u)P_u).
This was verified with 342 independently chosen ticks on wide seeds and projective scalar arithmetic. The prime-power components represent distinct information; simply counting more clocks does not manufacture independent phases.

For the split 72-bit p=3580067947285181807269:
    phi=242679591325421970933,
    psi=3337388355959759836337.
The two exact curve counts are 3580067947254261214603 and 3580067947254594934200, and seed orders 3580067947254261214603 and 1790033973627297467100. Their actual synchronous h30 return is
    T=6408443253479267198514108167321231432061300 (143 bits).
Both seeds were scalar-advanced by T and returned to infinity, T divisible by 30. For every prime divisor ell of T, the tick T/ell failed either h30's period or at least one curve return. Thus T is minimal, not an extrapolated period. Six split prime pairs were checked this way. In inert fields, conjugation is Frobenius and preserves curve and seed orders; the two conjugate realizations must not be treated as independent periods.

Largest exact counted prime field: 3580067947285181807269 elements (72-bit). Largest counted inert extension: p=44908935563, q=2016812493401686126969, |E|=2016812493467466564431, seed order equals |E|. Independently counted twist |E_d|=2016812493335905689509, containing the certified prime factor 24298945702842237223. The largest counted field's two branches used 7.89 and 8.12 measured seconds including the twist; the inert example used 11.07 seconds. Direct factoring and other field tests overlapped some timings, so these are observed elapsed times, not isolated performance comparisons.

## 4. Wide two-seed transport and carrier geometry
On arbitrary independent curve seeds U,V iterate
    (U,V) -> (V,U+V), inverse (U,V) -> (V-U,U).
Writing F_0=0, F_1=1, at positive n the readout becomes
    U_n=F_(n-1)U+F_n V,
    V_n=F_n U+F_(n+1)V.
Induction is immediate from the update; the inverse proves no relative phase has been discarded. A random second curve point was used, not just a repeated copy of (0,1). Independence means distinct input seed channels here; it does not assert that the points generate a rank-two subgroup.

At 64,128,256,512,1024-bit prime characteristics test a split prime and an inert prime. For split test both embeddings. In the full golden algebra, check g=phi² has norm one and g^(p-(5/p))=1, the norm and conjugation multiplication identities, Frobenius in the inert case, and constant determinant of consecutive coefficient-pair vectors. The indicated return is not necessarily the minimal order of g.

Each of the 15 individual curve realizations passed the actual 120-node clock and 2400 chord-diamond reductions; the 480 inherent zero and 1920 nonzero-norm diamonds persisted per field. Independently compare eight affine/projective scalar products per realization, including 2p-bit-width random scalar inputs; compare signed sums and the Frobenius conjugate; iterate 2*bit_length(p) dual Fibonacci ticks, verify the closed form independently, then reverse every tick. Totals: 1800 native nodes, 36000 diamonds, 120 scalar comparisons, 11904 forward and 11904 reverse Fibonacci ticks, up to a 2048-bit extension cardinality. No curve cardinality was computed for these 64-1024-bit stress realizations (the separately counted 64/72-bit cases are in section 3). No claim of a discrete-log solver is made.

## 5. Blind basis-free factoring controls
Use the prior direction-first projection engine. For each new independent balanced semiprime select s as the first prime strictly above floor sqrt(qhi), using only N and the established symmetric rectangle. This is intentionally a non-Fibonacci prime-scale control of the geometry. Exactly the same modular roots and direct decoding identities apply. No factor residues or phases were supplied. Eight workers, one measured run per input:

| Width | Time (s) | Result |
|---:|---:|---|
|108|8.96683|factor|
|112|10.9762|factor|
|116|21.5324|factor|
|120|20.9887|factor|
|124|112.328|factor|

The independent 124-bit pair happened to be relatively closer (about 0.57% difference) than the others; it was not selected for that property. These unscreened inputs are not uniformly hard against all methods. Post-run diagnostics record large divisors of p±1 and q±1. The next fixture explicitly screens for nonsmooth neighbors and a separation q/p>=1.15, q/p<2. Each of the four neighbors contains a prime divisor >=2^35. Results:
    N=11601561311322762353431374195701220521
    s=2194757863
    p=2994314752953038353
    q=3874529656536984857
    time=37.5463 s.
    p-1 divisible by 3283239860694121
    p+1 divisible by 5424699449893
    q-1 divisible by 484316207067123107
    q+1 divisible by 11489688143981.
Both factors and these divisors have exact recursive prime certificates. The input is deliberately nonsmooth rather than a claim of having proved a computational lower bound. Product and exact factors verified. Direct capability remains 124 bits (current bounded-width source guards N<2^125). Complete prime and perfect-square controls at 64,72,80,88,96,104 bits returned UNKNOWN for independently certified primes and the repeated prime for their respective square controls. UNKNOWN here means no factor in the searched domain and is not used as a primality oracle.

## 6. Certified nonsmooth 256-bit relation-engine challenge
Separate from direct curve factoring, construct two independent synthetic 128-bit primes, each having a certified 69-bit prime divisor of p-1 and a certified 46-bit prime divisor of p+1, with q/p between 1.15 and 2. Use CRT p=1 mod 2r and p=-1 mod t, then search independent random k in the 128-bit interval. Because r²>p, the recursive certificate of section 1 applies. The wide fused relation engine receives only the composite modulus and the same existing fixed 256-bit configuration used previously, not the prime construction or the certificate.

    N=69475236312307438702441433493243698351200320922267959769140338794286023717483
    p=219312626604998137728521465456575871327
    q=316786303587702766251037556202234087029
    p-1 divisible by 316101201504443238773
    p+1 divisible by 35959104499319
    q-1 divisible by 412264107949455925217
    q+1 divisible by 57476831770817
    X=26281114317930069641429459931912416852676974412101096825610016501190135367365
    Y=50274264340074671747250902562955425176871796568614476547089858835680129302181

X²=Y² mod N, with proper gcd extraction and exact recursive primality certificates for both factors and the four nonsmooth divisors. Engine 32.5384 s, wall 32.8470 s. The complete recursive proofs are in the accompanying certificate. This is a new hard test of the existing relation engine, not a new direct-width record or a matched speedup. A few-second general 256-bit inverse has not yet been established, and the previously demonstrated 296-bit relation result remains the wider record.

## 7. Reproduction
In the public verification directory run:
    python iam_large_prime_field_stress_2026_12_08.py count
    python iam_large_prime_field_stress_2026_12_08.py count 64 72
    python iam_large_prime_field_stress_2026_12_08.py stress
    python verify_large_prime_field_certificates.py
The last command reads the included JSONL evidence and recursively checks stored certificates, without rerunning the interval collision or factor search. The curve count and stress probes use the previously committed exact area and curve-field witnesses. SymPy is needed for prime screening and factorization during generation; the replayed prime proof uses integer division and modular arithmetic. The private compute repo preserves the blind benchmark harnesses, complete result records and final engine progress excerpt; for its certified 256-bit harness set PYTHONPATH to the public verification directory. The work preserves the distinction between field order, phase transport, direct factoring, and relation factoring.
