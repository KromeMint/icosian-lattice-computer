# Fresh blind 272-bit factorization certificate

This is the new compiled phase-transport collector (previous dual rectangle relation engine plus exact scaled block bounds and Gray local root transport), not the standalone two-scale geometric inverse. Eight workers, fresh seeded balanced input only. No factors or phase hints supplied. Five fixed-size N-only configuration samples of 8,000 polynomial families each preceded the main run; the best selected by raw/factor-base/time throughput proxy. The main run had a 2,500,000-family work cap, no wall cutoff. Factor recovery before cap.

    N = 6062389558149978825411308252686100789964229906489706834605559018788389597897739369
    p = 72407912496816578227567074404256007705973
    q = 83725512158861263176533708768914529343653

N is 272 bits; both p and q have 136 bits. Independent exact multiplication, prime tests, and modular witness tests passed:

    X = 5533772224208840065774628463522997171549726630490582875546541453423206974044790720
    Y = 2572174551722378669829152152545762743280611584889655098287977826789621703367473114
    (X^2 - Y^2) mod N = 0
    gcd(X-Y,N) = 72407912496816578227567074404256007705973
    gcd(X+Y,N) = 83725512158861263176533708768914529343653

Main run engine time 197.581 seconds; process wall 198.197 seconds. The five tuning runs took additional wall time (see private tune data); do not count that as part of the main-run engine time. Prior 264-bit result was 289.661 engine seconds on a different N and configuration. This is a higher blind width and lower observed runtime, not a matched attribution of speedup.

    Configuration ['1', '1300000', '131072', '24', '2500000', '1', '4', '8']
    RESULT FACTOR 72407912496816578227567074404256007705973 197.581 polys 283804 fb 49962 raw 399842 smooth 15498 single 110421 double 273922 cycles 33966 closed 49464 candidates 4250007 deps 1 accepted 399842 duplicates 0 kernelhits 0 familydups 0 stdfamilies 283804 wedgefamilies 0 stdaccepted 399842 wedgeaccepted 0

Phase transport identity: if b is the CRT-sewn root for polynomial A*x^2+2*b*x+C, and b' = b + delta - h*A is the next centered root after a local sign flip, then for each prime l coprime to A the two local root offsets both advance by -delta*A^(-1)+h mod l, retaining their difference 2*r_l*A^(-1). Fixed first sign removes reflected root families; reflected Gray order flips one independent sign per step and visits each of the remaining sign masks once. Singular primes dividing A are computed directly. The verified build independently compares each carried root and the centered sign-sum to its direct computation. The old exact relation congruence checks and exact factor witness extraction are unchanged.

No asymptotic complexity breakthrough is claimed. The new collector still compiles standard multipolynomial square-relation families (wedgefamilies=0), and the previously derived standalone phase seam is a separate smaller-width experiment.
