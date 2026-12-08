# Fresh blind 280-bit factorization certificate

The periodic-score collector extends the previous compiled dual-rectangle/Gray-phase relation engine; this is separate from the shared Fibonacci/Lucas geometric join. Only N and declared configuration were furnished to the executable. Fresh seeded balanced semiprime, eight workers. Six fixed 8,000-family configuration samples selected using raw yield per factor-base size and elapsed second. Main finite cap 2,500,000 families, no wall cutoff; factor recovered before cap.

    N = 1406728663650781846451899202831772122594293385261529248118007273862414521729869830221
    p = 1102705533837969129440392821308522342157491
    q = 1275706542212279935891879893706556905228031

280-bit N; both factors 140 bits. Independent exact multiplication, prime tests, modular square certificate and both gcds passed.

    X = 664149986686824351032280071423610069244843024310165589884115113839370592390417372190
    Y = 1141473453309025216062064761750534695271299269643883479935680312452964956949675397150
    (X^2-Y^2) mod N = 0
    gcd(X-Y,N) = 1275706542212279935891879893706556905228031
    gcd(X+Y,N) = 1102705533837969129440392821308522342157491

Main engine 190.685 s, process wall 191.429 s; tuning additional 23.765 s. Last 272-bit record had 197.581 s main engine time on a different N and configuration. Not a matched attribution of speed change.

    Configuration ['1', '1300000', '262144', '24', '2500000', '1', '4', '8']
    RESULT FACTOR 1275706542212279935891879893706556905228031 190.685 polys 223305 fb 49972 raw 405850 smooth 14848 single 108754 double 282248 cycles 34692 closed 49540 candidates 4310991 deps 2 accepted 405850 duplicates 0 kernelhits 0 familydups 0 stdfamilies 223305 wedgefamilies 0 stdaccepted 405850 wedgeaccepted 0

The change caches exactly periodic low-prime score contributions: an event (period, phase, weight) contributes at all positions congruent to its phase; a common period T that is a multiple of selected event periods produces an exact tile. Copy its repetitions and add remaining events directly. All small-power lifting events are still retained. SIMD masks select the same candidates as scalar score bounds; packed candidate-position words plus prefix ranks reconstruct the same candidate index. Verified build compares whole score vectors, mask lanes, and incidence indices to scalar reference, as well as existing exact Gray/root and block-bound checks. Complete matched single-worker witnesses and counts agreed at 128/160/192 bits. The collector still uses heuristic score selection with exact accepted relation and factor verification.

Wide tuning at same 280-bit input/config used 4.335 s old and 3.094 s periodic for 8,000 families; multiworker scheduling means examined family prefixes can differ slightly. Stage timers include worker wall time and lock waiting, not isolated CPU work. Main runtime is the relevant observed comparison. No asymptotic complexity breakthrough claimed.
