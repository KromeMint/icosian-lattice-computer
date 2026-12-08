# v0.9.3 results: public orbit atlas lift

## Provenance
Previous v0.9.2 frozen at f7853ce3b1cb6bdea459b40b24a738ff099656d4.
Preregistered source, fixed scales, seed commitment and public
test inputs at 118736aadf77522e081f48d937bbb03d7fecb76c before the
benchmark. Original preregistration.sha256 matches every file.
Both fresh balanced-prime pairs selected solely on non-smoothness
of p-1,p+1,q-1,q+1,q-p, using thresholds 2^18 and 2^20.
Distinct random primes, no rank filter; solver receives N, named
public scale and budgets only. Separate hidden witness manifest
revealed after completion; digest, seed regeneration, roughness,
primality, products, exact original/lifted ranks and witness gcds
all verified. The known99 control is explicitly a replay.

## Actual factorization runs

| Case | Bits | Lift | N | Factorization | Lifted gap cap | First lifted closure | Seconds | Peak KiB |
|---|---:|---|---|---|---:|---:|---:|---:|
| known99 (replay) | 99 | clock30 | 546417474965129894023117288693 | 685247227846897 × 797401948902469 | 1099511627776 | 730221564929 | 18.396430 | 1570732 |
| fresh50x50 | 100 | prime200 | 673863272637645548462964661619 | 699505559543591 × 963342268612309 | 4398046511104 | 158340280837 | 37.397074 | 3129352 |
| fresh56x56 | 111 | prime200 | 1958950988744127453615737745219431 | 41530351206011977 × 47169140926035503 | 4398046511104 | 100551564101 | 43.414856 | 3477936 |

All three returned FACTOR / partial_lifted_overlap, and the exact
gcd(F_(m*j),N) equals the reported factor. Sequential single runs
on Python/GMP backend and 7 GiB address-space guard, with wait4
peak RSS. The cap was set before the runs; a padded tile may
evaluate more rows than the reported verified prefix.
The first certified nonunit is measured in lifted index j,
not the unlifted index; each original witness m*j is recorded in
raw JSON. The full public bound was not covered in these tests,
nor needed after recovery.

## Exact original/lifted families (post-run only)

| Case | p | rho | K | e=gcd(rho,m) | rho/e | eK |
|---|---:|---:|---:|---:|---:|---:|
| known99 | 685247227846897 | 342623613923449 | 2 | 1 | 342623613923449 | 2 |
| known99 | 797401948902469 | 199350487225617 | 4 | 273 | 730221564929 | 1092 |
| fresh100 | 699505559543591 | 699505559543590 | 1 | 10 | 69950555954359 | 10 |
| fresh100 | 963342268612309 | 80278522384359 | 12 | 507 | 158340280837 | 6084 |
| fresh111 | 41530351206011977 | 20765175603005989 | 2 | 43 | 482911060535023 | 86 |
| fresh111 | 47169140926035503 | 47169140926035504 | 1 | 469104 | 100551564101 | 469104 |

For fresh111 the first original closure would be at 20765175603005989,
whereas first lifted closure is 100551564101. These are different
prime factors' closures. The recovered prime itself contracts by
469104, and its exact invariant is
p+1=1*47169140926035504=469104*100551564101.
Contraction in gap counts is not a measured equal runtime speedup.

## Verification
21,978 exact prime-rank / orbit-count contraction and bound checks
(1998 nonbase primes × 11 scales); 488 randomized coefficient and
window comparisons including gcd recovery. 19,999 complete integer
classifications for each of identity, clock30, prime200 (59,997
total). Full-collision stripping: 3092 successful factors for
clock30 and 5315 for prime200; all tested classifications correct.
Both fresh trials and known control independently audited after run.

Out-of-atlas small-prime census: primes 201..2000 (1229 through
17389), fixed scales derived from clock30 and first200 only:
| Scale | Median rank contraction | Period-one closures | No contraction |
|---|---:|---:|---:|
| clock30 | 16 | 214/1800 | 196/1800 |
| prime200 | 463 | 981/1800 | 157/1800 |

This census is not a model for the wide-prime distribution.

## Limitation and next target
The older, separately known 111-bit v0.8 sample has original ranks
39848737663631530 and 28079224676761089. Both of these named scales
would contract them to 3984873766363153 and 719980119916951,
respectively; the smaller is still beyond this run's 2^42 cap.
No new run of that old case or recovery is claimed. Thus not all
111-bit semiprimes fall within the new budget. Large irreducible
rank factors remain, and the full guaranteed lifted gap bound is
only half the original public bound for even m. Wider atlas knobs
increase exponent seed costs; no claim of polynomial-time factoring.
Next: predeclare a nested ordered lift ladder independent of target
factor data, carry orbit-exclusion certificates between levels, and
run same-budget fresh stress trials under competing scales.
