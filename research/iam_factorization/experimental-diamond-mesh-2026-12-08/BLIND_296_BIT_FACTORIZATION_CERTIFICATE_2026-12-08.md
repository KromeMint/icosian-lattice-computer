# Blind 296-bit factorization certificate
2026-12-08. Synthetic balanced independently generated factors, fixed-seed harness, N-only solver input. No deliberate closeness or planted smoothness. IAM project milestone, not a general factoring record.

    N = 105868517445174919136368320459651336050588613331588919514907331040733769541286001699880809
    p = 317362425132550679451736360002473589380101117
    q = 333588695640189637673214468256065537952544477

N bit length 296; factor bit lengths 148, 148. Exact product and independent SymPy primality tests passed.

    X = 36845191663834620021301729204059728838088108220186380780724923407110050474768184390600983
    Y = 1837703959956416181925375825195271575593126873792721019824762876510839235313696998901577
    X^2 - Y^2 = 0 mod N
    gcd(X-Y,N) = 317362425132550679451736360002473589380101117
    gcd(X+Y,N) = 333588695640189637673214468256065537952544477

Engine 366.929 s; wall 368.010796 s. Six N-only configuration samples took 54.294286 additional seconds, selected using raw/FB/time proxy. Config ['41', '2000000', '524288', '24', '2500000', '1', '4', '8']. Eight workers.

398360 scheduled polynomials, 604035 accepted raw, 74026 closed, 0 recorded duplicates, 4 dependencies examined. Guaranteed rank trigger 74026 > 74025 occupied coordinates. Sparse filtering 74026 x 74558 -> 64066 x 64033; 3995966 nonzero core incidences, 1815 forced rows, 15438 merges, 3.84867 s. Exact rank 64030, nullity 36; 102897966 block reductions; live-only log 256559659 bytes. Parallel block stage 22.1688 s, complete batch 26.9419 s.

Executable dual_wedge_live_closure uses exact compiled rectangle relations, periodic scores, root incidence division, residual-prime graph closure, sparse contraction, degree-ordered local parity blocks, reversible positional mask log. Independent direct polynomial-row wheel is NOT used. Limited concurrent serial geometry probes occurred during this run; previous larger-width inputs/configs differ. No matched end-to-end speed claim at 296 bits.
