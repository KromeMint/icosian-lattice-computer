# Blind 288-bit factorization certificate
2026-12-08. Synthetic independently generated balanced prime pair; no planted smoothness or deliberate closeness. Fixed seed fixture generator keeps p,q out of the executable, passing only N and N-derived config. This is a project milestone, not a general factoring record.

    N = 353643920289132417536666451368180122578190185507550684185828960701973214803045902700277
    p = 15944740939502800531219894478798421031771679
    q = 22179345630695457156931305220677157195155563

N has 288 bits, p and q each 144 bits. Exact multiplication and independent SymPy primality checks passed.

Modular square witness:

    X = 171731920635082881198428791992592377121593774102282598727496636855885749028704151560708
    Y = 43785561086838979874283431757099435885390509484090949715070690333170104284468119597346
    X^2 - Y^2 = 0 mod N
    gcd(X-Y,N) = 15944740939502800531219894478798421031771679
    gcd(X+Y,N) = 22179345630695457156931305220677157195155563

The executable used periodic phase scores, exact residual-prime cycles, rank-guaranteed scheduling, sparse contraction and projected eight-coordinate parity blocks. The independent same-chart quadratic lift is not involved.

Configuration: ['1', '1600000', '524288', '24', '2500000', '1', '4', '8']. Eight workers; six 8000-family N-only config samples took 25.39832 s (additional to engine time).

Engine 210.743 s, wall 211.45597 s. 236335 polynomials, 491434 raw accepted, 60252 closed, 0 recorded duplicates, three dependencies examined. At trigger R=60252 > 60251 occupied parity coordinates. Sparse core 51653 x 51623, 3212663 nonzero entries, rank 51617, nullity 36, 70692662 block reductions, 333316809 bytes of mask log. Sparse stage 3.1444 s, block forward solve 30.2635 s, complete batch 34.9251 s. Both GCD witnesses and factor product rechecked independently.

Previous 280-bit input and config differed; no isolated scaling or speedup claim. Full source, sampling log, raw outcome, and final progress excerpt preserved in private compute repo.
