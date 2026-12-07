"""Exact golden-pair quaternion carrier and four-clock Boolean operators.
Coordinates of unit vertices are stored as doubled golden integers (a,b),
representing (a+b*phi)/2. Hamilton product is ordered, with ij=k.
"""
from itertools import permutations, product
from functools import lru_cache

Z=(0,0); ONE2=(2,0); HALF2=(1,0); PHI2=(0,1); INVPHI2=(-1,1)
ONE=(ONE2,Z,Z,Z)
NEGONE=((-2,0),Z,Z,Z)
ALPHA=(PHI2,(-1,0),INVPHI2,Z)
H=(HALF2,HALF2,HALF2,HALF2)
R=(HALF2,(-1,0),HALF2,HALF2)
G5=((0,-1),Z,HALF2,INVPHI2)

def add(x,y): return (x[0]+y[0], x[1]+y[1])
def neg(x): return (-x[0],-x[1])
def sub(x,y): return add(x,neg(y))
def mul(x,y): return (x[0]*y[0]+x[1]*y[1],x[0]*y[1]+x[1]*y[0]+x[1]*y[1])
def scale(x,n): return (n*x[0],n*x[1])
def qneg(x): return tuple(map(neg,x))
def conj(q): return (q[0],neg(q[1]),neg(q[2]),neg(q[3]))
def qadd(p,q): return tuple(add(x,y) for x,y in zip(p,q))
def qsub(p,q): return tuple(sub(x,y) for x,y in zip(p,q))

@lru_cache(maxsize=14400)
def qmul(p,q):
    a,b,c,d=p; w,x,y,z=q
    nums=(
        sub(sub(sub(mul(a,w),mul(b,x)),mul(c,y)),mul(d,z)),
        add(add(sub(mul(a,x),mul(d,y)),mul(b,w)),mul(c,z)),
        add(sub(add(mul(a,y),mul(c,w)),mul(b,z)),mul(d,x)),
        add(add(sub(mul(a,z),mul(c,x)),mul(b,y)),mul(d,w)),
    )
    if any(a%2 or b%2 for a,b in nums):
        raise ArithmeticError("result is not representable at doubled coordinate scale")
    return tuple((a//2,b//2) for a,b in nums)

def chain(qs):
    out=ONE
    for q in qs: out=qmul(out,q)
    return out

def power(q,n):
    if n<0: q,n=conj(q),-n
    return chain([q]*n)

def co(g,q): return chain([g,q,conj(g)])
def comm(a,b): return chain([a,b,conj(a),conj(b)])
def gate_and(a,b): return co(R,comm(a,co(H,b)))
def dot4(a,b):
    v=Z
    for x,y in zip(a,b): v=add(v,mul(x,y))
    return v # 4*inner product

@lru_cache(maxsize=1)
def vertices():
    V=set()
    for k in range(4):
        for sign in (-1,1):
            q=[Z]*4; q[k]=scale(ONE2,sign); V.add(tuple(q))
    for signs in product((-1,1),repeat=4):
        V.add(tuple(scale(HALF2,s) for s in signs))
    base=(Z,HALF2,PHI2,INVPHI2)
    for p in permutations(range(4)):
        if sum(p[i]>p[j] for i in range(4) for j in range(i+1,4))%2: continue
        for signs in product((-1,1),repeat=3):
            it=iter(signs); V.add(tuple(scale(base[j],next(it)) if base[j]!=Z else Z for j in p))
    return tuple(sorted(V))

def h24():
    return frozenset(q for q in vertices() if all(b==0 for a,b in q))

def q8():
    return frozenset(q for q in h24() if sum(x!=Z for x in q)==1)

def truth_vertex(bits):
    if len(bits)!=4 or any(b not in (0,1) for b in bits): raise ValueError("four Boolean values required")
    return tuple((1-2*b,0) for b in bits)

def truth_bits(q):
    if len(q)!=4 or any(a not in (-1,1) or b!=0 for a,b in q): raise ValueError("not a truth vertex")
    return tuple((1-a)//2 for a,b in q)

def walsh_vertex(q):
    # h*(w-z*i-y*j-x*k), matching ordered (00,01,10,11).
    return qmul(H,(q[0],neg(q[3]),neg(q[2]),neg(q[1])))

def coefficients(bits):
    f00,f01,f10,f11=bits
    return f00,f10-f00,f01-f00,f11-f10-f01+f00

def gate_word(bits,x,y):
    c0,cx,cy,cxy=coefficients(bits)
    a=power(ALPHA,x); b=power(ALPHA,y)
    g=gate_and(a,b)
    return chain((power(ALPHA,c0),power(a,cx),power(b,cy),power(g,cxy)))

def tick(q): return chain((G5,q,H))

@lru_cache(maxsize=1)
def clocks():
    remaining=set(vertices()); out=[]
    while remaining:
        start=min(remaining); q=start; orb=[]
        while q not in orb:
            orb.append(q); q=tick(q)
        assert q==start and len(orb)==30
        remaining.difference_update(orb); out.append(tuple(orb))
    assert len(out)==4
    return tuple(out)

def phase_permutation(bits):
    if len(bits)!=4 or any(b not in (0,1) for b in bits): raise ValueError("four Boolean values required")
    V=vertices(); ind={q:i for i,q in enumerate(V)}
    where={q:(c,k) for c,orb in enumerate(clocks()) for k,q in enumerate(orb)}
    return tuple(ind[clocks()[c][(k+15*bits[c])%30]] for c,k in map(where.get,V))

def mask_bits(mask):
    if not 0<=mask<16: raise ValueError("mask must be 0..15")
    return tuple((mask>>j)&1 for j in range(4)) # bit j = truth entry j
