# Deterministic support bound for the balanced weighted atlas

Let N=pq be an odd semiprime with both factors k-bit, p<=q. Write t=q/p in [1,2]. In the denominator-Q Farey atlas on [1,2], partition the ratio interval at neighboring mediants. For a reduced center m/n, let s=2 when both weights are odd and s=1 otherwise. The weighted integer X=(mp+nq)/s and signed residual Y=(mp-nq)/s obey

    X^2-Y^2=C=4mnN/s^2,
    X^2-C=N(m-nt)^2/(s^2 t).

Adjacent Farey fractions m/n and a/b have |mb-an|=1 and n+b>Q. Their mediant differs from m/n by 1/[n(n+b)]. Thus throughout the center's cell, including clipped edge cells,

    |m-nt| <= 1/(Q+1).
    X^2-C <= N/[s^2(Q+1)^2].

The exact integer support lies between sqrt(C) and the maximum of X(t). Since X+sqrt(C)>=2sqrt(C), and sqrt(mn)>=n,

    X-sqrt(C) <= sqrt(N)/[4s sqrt(mn)(Q+1)^2]
                <= sqrt(N)/[4s n(Q+1)^2].

The number of integral X in a cell is therefore at most
1+sqrt(N)/[4s n(Q+1)^2]. Clipping to the k-bit factor ratio interval cannot increase this bound.

For n>1 the full atlas includes phi(n) centers of denominator n; for n=1 it has the two endpoints. Since phi(n)<=n, the total number of centers is at most 1+Q(Q+1)/2 and the sum of reciprocal denominators is at most Q+1. Summation, discarding s>=1, gives

    total integer support <= 1+Q(Q+1)/2 + sqrt(N)/[4(Q+1)].

This counts raw support before any paired projection or CRT masks, including any boundary overlaps. It is a deterministic worst-case support bound for this balanced-factor atlas. It does not use the witnesses or a non-smoothness promise.

Choosing integer Q of order N^(1/6) balances the two terms and gives O(N^(1/3)) raw candidate support. It does not give a polynomial-in-log-N integer factorization bound. This is in the familiar cube-root enumeration class, not a new asymptotic factorization record. The bit complexity of exact rational atlas construction and exact square testing must also be counted. The Q values used in the benchmark are much smaller and are chosen for practical coverage/workload experiments.
