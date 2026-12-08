# Exact torsion-preserving conjugate chords
2026-12-08. Follow-up to EXACT_GOLDEN_CONJUGATE_SECTORS_AND_TORSION_AUDIT_2026-12-08.md. No physical 600-cell mapping is asserted; this is an exact curve-group construction and a scalar modular-search prototype.

## 1. Chord projector on the original rational family

Use the original nonsingular rational Montgomery curve

    B y² = x³ + A x² + x, P0=(x0,1),
    t=(sigma²-5)/(4 sigma), x0=t³,
    A=(1-6t²-3t⁴)/(4t³), B=x0(x0²+A x0+1).

Retain the previous rational 3-torsion certificate and factor 4 in its group cardinality, hence factor 12 on nonexceptional prime residues p>3. No guarantee every tested point has order divisible by 12.

Choose a rational chord slope m through P0. Substitute y=1+m(x-x0). The monic cubic f(x)-B(1+m(x-x0))² factors as

    (x-x0)(x²-S x+T),
    S=B m²-A-x0,
    T=B(1-m x0)²/x0,
    Delta=S²-4T.

All arithmetic is modulo N. Require x0,B,A²-4,2,Delta units (proper gcd is a factor, whole-modulus zero rejected). In R=(Z/N)[alpha]/(alpha²-Delta), x(P)=(S+alpha)/2, x(Pbar)=(S-alpha)/2, y(P)=1+m(x(P)-x0), y(Pbar)=1+m(x(Pbar)-x0). These are actual curve points, as follows by polynomial multiplication and α²=Delta. The extension differs from the fixed golden discriminant 5; this is an explicit generalization, not a claim every field extension is golden.

The line through P0,P,Pbar has intersection sum zero, hence P+Pbar=-P0. The slope joining P with -Pbar is W/alpha where W=2+m(S-2x0). The anti-invariant point P-=P-Pbar has coordinates

    xm=B W²/Delta-A-S,
    ym=(W(S-2xm)/Delta-m)/2,
    P-=(xm,alpha*ym).

Direct substitution gives B Delta ym²=f(xm). The base lane uses P0 instead of -P0 (same x sign quotient). The anti lane uses (xm,ym) on the rational twist B Delta y²=f(x). The two x-only ladders have identical A24=(A+2)/4 but different seed points and potentially different group orders. The equation P0 is retained; the other sector is not forced to share all torsion. The algebraic involution fixes -P0 and negates P-. Their reconstructed sum is 2P and difference 2Pbar. The construction does not require factoring N, any square root modulo N or a supplied field cardinality.

For N=pq with distinct odd primes and units Delta, Jacobi(Delta,N)=-1 guarantees exactly one of the two prime residues is nonsquare. The engine samples slopes until this test succeeds (at most 64 tries, independent RNG from family generation). At the inert residue, character sums show C+ + C- = 2(p+1); at the split residue, C+=C- (isomorphic curve but potentially different point order). No knowledge of which factor is inert enters construction. Note that for p=1 mod 3 the two inert cardinalities cannot both be divisible by 3. The new chord sector is not generally a replacement for the torsion-bearing base family. Slopes, discriminants and actual lane counts are recorded on the successful witnesses. Units in the seed y coefficient are guarded; a proper gcd is always a valid integer factor but setup/undefined projective factors must be distinguished from true affine closures.

Independent field census: 607 accepted prime/slope instances (323 split, 284 inert). All base cardinalities divisible by 12; exact count identity passed in every case. 278/284 inert pairs had distinct point orders, 273/284 distinct odd parts, 228/284 complementary orders contained a new odd prime divisor. Inert affine reconstruction checked actual conjugation and both summed/differenced points.

## 2. Blind matched search

Same D=2310 and exact scalar engine for both lanes; rational-only control uses same independent family RNG stream. Every search receives N, B1, B2, lane cap, RNG seed, mode only. Fixtures independently drawn by deterministic nextprime harness, not selected for smoothness or closeness beyond size balancing. Fixture factors known only in external harness for post-run comparisons. No end-to-end hardware deployment or speedup assertion. Equal lane budgets, not equal total family count (paired spends one lane on each sector) nor exactly equal setup time; ring product count excludes scalar setup expressions and gcds. Timings are observed CPU wall times during concurrent runs rather than isolated benchmarking.

### Matched, B1=20000 B2=2000000, cap 32 lanes

|balanced N bits|chord pair|rational control|
|---:|---:|---:|
|128|2/4|3/4|
|144|2/4|1/4|
|160|0/4|0/4|
|176|0/4|0/4|

32 completed runs, 843 total searched lanes, 548962820 counted ring products, 8 factors.

### Wide uneven, B1=30000 B2=3000000, cap 32 lanes

|N bits (smaller factor fixed 64 bits)|chord pair|rational control|
|---:|---:|---:|
|256|1/2|2/2|
|384|1/2|0/2|
|512|1/2|2/2|

12 completed runs, 236 searched lanes, 223547086 counted ring products, 7 factors. Wide modulus tests do not establish balanced capability at those widths.

### Deep balanced, B1=100000 B2=10000000, cap 64 lanes

|N bits|chord pair|rational control|
|---:|---:|---:|
|192|0/2|0/2|
|208|0/2|0/2|
|224|0/2|0/2|
|256|0/2|0/2|

All 16 runs completed, no timeout; 1024 searched lanes, 3133899776 counted ring products. Wall 31.76--69.96 s per concurrent run; not isolated single-thread time. No factor. This is not an inherent ceiling. Prime controls at 128/256/512/1024 bits (B1=10000 B2=1000000 cap 8 lanes per mode) returned UNKNOWN for all eight runs, no false factor, correctly not labeled primality proof.

## 3. Actual complementary factor witnesses and recovered field counts

Two matched inputs were solved by true nonsquare complementary sectors while equal-budget rational controls returned UNKNOWN. Full raw modular gcd/witness arithmetic and affine replay in logs.

144-bit balanced fixture index21, B1=20000 B2=2000000:

    p=3431130878293253180767 (72 bits)
    chord-minus lane 4, slope 969923293
    Jacobi(Delta,N)=-1; chi_p(Delta)=-1
    residual order=77569; mD-j=77569, D=2310
    wall=0.399573 s (observed concurrent run)
    C+=3431130878375407908384
    C-=3431130878211098453152

384-bit uneven fixture index20, B1=30000 B2=3000000:

    p=14927330054778426977 (64 bits)
    chord-minus lane 14, slope 409710394
    Jacobi(Delta,N)=-1; chi_p(Delta)=-1
    residual order=37423; mD+j=37423, D=2310
    wall=4.285977 s
    C+=14927330050517077956
    C-=14927330059039776000

For each factor, independent affine replay first verifies the residual after the same lcm-style stage one, and reduces the observed annihilator to its exact order. Thereafter, and only with recovered p, count the twist by a Hasse interval search on multiples of the known residual prime. With R=[ell]P, seek [k]R=O, k in [ceil(L/ell),floor(U/ell)], where [L,U]=[p+1-floor(sqrt(4p)),p+1+floor(sqrt(4p))]. Hash baby/giant points in the actual field, not a hardware memory claim. Narrowed interval width 3020581 and 412964, respectively; search uses 1738/643 baby entries and 260/499 giant steps. Counts independently validated by exact point-order factorization, annihilation and proper-divisor nonannihilation, and uniqueness of the Hasse multiple of the certified order. The second count is predicted by the character-sum identity and independently verified by the order uniqueness test on its own seed. 46 recursive exact prime certificate nodes cover the recovered field primes and every prime factor of the point-order certificates. Count recovery times 0.03439/0.02378 s after residual replay, not including original blind factorization or certificate generation.

Neither new family nor previous rational family dominates: for equal lanes the new family trades independent rational seeds for complementary torsion/order structure, finds two exclusive successes on the first two studies and misses several control successes. No 256-bit balanced factorization milestone claimed. The earlier separate relation collector and 200-bit curve-path witness remain distinct.

## 4. Negative post-run probe

For index20 at each of 192,208,224,256 balanced bits, regenerate first chord family, two sectors, using exact compiled stage1 states. Independently replay stage1 in both post-disclosed prime residues, compare x-projective states, and exhaust residual orders k <= 10000000 with a baby/giant interval check (k=i*m-j, m=ceil(sqrt(10000000))). All 16 states matched and had no positive order within that bound. This excludes such orders for these specific first-family states only. It does not address other searched families or prove general inability of the algorithm. The factor fixture generator and replay use independently probable-prime-checked factors; exact large-field certificates are a separate corpus.

## 5. Larger-budget bridge and prime-field stress

Fresh balanced fixture indices 25--26, B1=100000 B2=10000000 cap 64 lanes per mode:

|N bits|chord pair|rational control|
|---:|---:|---:|
|160|2/2|2/2|
|176|0/2|1/2|

8 completed runs, 332 searched lanes, 1008376222 counted ring products. Both 160-bit fixtures recovered an 80-bit factor in each mode, through the rational lane; the original control also recovered an 88-bit prime on one 176-bit balanced fixture. These are blind successes, not new complementary-sector records. Paired scheduling used more lanes on shared rational hits because it interleaves the added sector. Across all 76 runs (including 8 prime controls), 2499 searched lanes and 4936801136 counted ring products, 20 successful factor runs. Across each fixed budget the comparisons are equal in lane caps, not in number of independent curve parameters.

Large exact fields: five recursively certified primes of widths 128,256,512,1024,2048. Sampling p=2*k*q+1, q²>p, with recursively known q and explicit Fermat/gcd witness, yields exact prime proof; p=3 mod4 for the independent symmetric-family count test. These certified primes have designed n-1 structure and are distinct from the random nextprime factor fixtures. Four generic retained-torsion chord constructions per field (20 total), three random full-width scalars per construction (60 pairs, 120 scalar affine/projective comparisons). Every extension-field reconstruction, Frobenius action, full-width sum/difference and base/twist point check passed. No generic large-field cardinality recovery claimed.

Ten symmetric test curves (two coefficients B per p): A=0, B y²=x³+x. For odd p=3 mod4 the x and -x terms cancel exactly in the quadratic character sum since chi(-1)=-1. Thus cardinality is exactly p+1 for any unit B. Independently check [p+1]P=O on four sampled affine points per curve (40 checks). This is an exact count on a specified family, not a general count oracle. The 2048-bit prime-field test finished in about 241 s, including generation, certificate checking and generic curve stress. All five field widths completed.

## 6. Reproduction and scope

Engine in private implementation repository: h30_torsion_chord.cpp compiles adjacent to prior h30_golden_euclidean_closure.cpp with g++ -O3 -std=c++17 h30_torsion_chord.cpp -lgmpxx -lgmp -o h30_torsion_chord. Optional -DCHORD_DIAGNOSTIC produces exact stage1 traces instead of searching stage2; it is not enabled in blind search. Benchmark script accepts matched, wide, prime, deep, bridge, plus worker count. All logs retained. Public verify_h30_torsion_chord.py accepts result JSONL files to independently replay proper gcds, products and curve closures; --fields regenerates the exact small-field and large-field corpus. verify_h30_torsion_chord_counts.py independently replays exact recovered complementary cardinalities; verify_h30_torsion_chord_negative.py accepts h30_torsion_chord_negative_replayable.jsonl (compiled traces already included, no private binary needed for replay). Run with earlier verification dependencies adjacent. Raw known factor data is separated from engine inputs. No proof of primality for every arbitrary nextprime fixture residue is claimed; the separate large-field and recovered-count recursive certificates are exact.

Decision: preserve both families, not replace the original. Explicit chord conjugation creates actual order coverage; reallocating half the lanes to it is not supported as a universal speed advantage. The fixed golden discriminant 5 and actual h30/orthogonal carrier routing remain distinct from this chord-dependent discriminant construction. Further work should seek native phase-aware scheduling and harder order coverage rather than infer a capacity ceiling from scalar width.
