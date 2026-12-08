from math import gcd, isqrt, lcm
from functools import lru_cache
from itertools import product
from collections import Counter

B = 100000
spf = list(range(B+2))
for p in range(2, isqrt(B+1)+1):
    if spf[p] == p:
        for j in range(p*p, B+2, p):
            if spf[j] == j:
                spf[j] = p

def factors(n):
    while n > 1:
        p = spf[n]
        q = 1
        while n % p == 0:
            q *= p
            n //= p
        yield p, q

def fib(k, n):
    a, b = 0, 1
    for bit in bin(k)[2:]:
        c, d = a*(2*b-a) % n, (a*a+b*b) % n
        a, b = (d, (c+d) % n) if bit == '1' else (c, d)
    return a

@lru_cache(None)
def rank(n):
    if n == 1:
        return 1
    a, b, k = 0, 1, 0
    while True:
        a, b, k = b, (a+b) % n, k+1
        if a == 0:
            return k

def eps(n):
    return 0 if n % 5 == 0 else (1 if n % 5 in (1, 4) else -1)

@lru_cache(None)
def local(p, q):
    vs = [(1,r) for r in range(q)] + [(r,1) for r in range(0,q,p)]
    def step(v):
        a, b = v
        c = (a+b) % q
        return (1, c*pow(b,-1,q) % q) if b % p else (b*pow(c,-1,q) % q, 1)
    done = {}
    for v in vs:
        if v in done:
            continue
        cycle, w = [v], step(v)
        while w != v:
            assert w not in done
            cycle.append(w)
            w = step(w)
        for a,b in cycle:
            done[a,b] = (len(cycle), gcd(q,a*a+a*b-b*b))
    assert len(done) == len(vs)
    return tuple(done.values())

def classify(n):
    if n in (2,5):
        return 'base', None, None
    if n % 2 == 0 or n % 5 == 0:
        return 'factor', 2 if n % 2 == 0 else 5, None
    L = n-eps(n)
    g = gcd(fib(L,n),n)
    if g == 1:
        return 'reject', None, None
    if g < n:
        return 'factor', g, None
    for q,_ in factors(L):
        while L % q == 0:
            g = gcd(fib(L//q,n),n)
            if g == n:
                L //= q
            elif g > 1:
                return 'factor', g, None
            else:
                break
    assert fib(L,n) == 0
    assert all(gcd(fib(L//q,n),n) == 1 for q,_ in factors(L))
    lower = (2*L if L % 2 else L)-1
    return ('certified' if lower*lower > n else 'inconclusive'), None, L

def candidates(n,L):
    return sorted({k*L+s for k in range(1,(isqrt(n)+1)//L+1)
                   for s in (-1,1)
                   if 3 <= k*L+s <= isqrt(n)
                   and gcd(k*L+s,10) == 1 and eps(k*L+s) == s})

def prime_rows():
    for i,p in enumerate([p for p in range(2,1224) if spf[p] == p],1):
        roots = [r for r in range(p) if (r*r-r-1) % p == 0]
        L = rank(p)
        a,b = 1,0
        M = 0
        while True:
            a,b = b,(a+b) % p
            M += 1
            if (a,b) == (1,0): break
        K = (p+1-len(roots))//L
        assert len(roots) == eps(p)+1
        assert K*L + len(roots) - 1 == p
        assert M % L == 0 and M//L in (1,2,4)
        yield i,p,roots,L,K,M

def main():
    total = exposed = 0
    for n in range(2,1224):
        has_factor = False
        for vs in product(*(local(p,q) for p,q in factors(n))):
            L,g = 1,1
            for lp,gp in vs:
                L,g = lcm(L,lp),g*gp
            assert L == rank(n//g)
            total += 1
            has_factor |= 1 < g < n
        exposed += has_factor
    assert (total,exposed) == (1136821,618)
    stats = {True: Counter(), False: Counter()}
    checks = peak = 0
    first = Counter()
    prime_count = 0
    for n in range(2,B+1):
        truth = spf[n] == n
        result,d,L = classify(n)
        stats[truth][result] += 1
        if truth:
            prime_count += 1
            if prime_count <= 200:
                first[result] += 1
        if result == 'factor':
            assert 1 < d < n and n % d == 0
        if result == 'inconclusive':
            used,d = 0,None
            for x in candidates(n,L):
                used += 1
                if n % x == 0:
                    d = x
                    break
            checks += used
            peak = max(peak,used)
            assert (d is None) == truth
        elif result in ('base','certified'):
            assert truth
        else:
            assert not truth
    assert (checks,peak) == (44,4)
    assert first == {'certified': 198, 'base': 2}
    assert stats[True] == {'certified': 9566,'base': 2,'inconclusive': 24}
    assert stats[False] == {'factor': 70017,'reject': 20380,'inconclusive': 10}
    print('PASS: directions',total,'norm-factor composites',exposed)
    print('PASS: 2..100000',stats,'extra checks',checks,'maximum',peak)
    rows = list(prime_rows())
    assert len(rows) == 200
    print('PASS: first 200 prime rows')

if __name__ == '__main__':
    main()
