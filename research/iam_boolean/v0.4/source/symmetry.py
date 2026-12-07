"""Native truth-face transports and sound signed residual orbit keys.

A global signed variable permutation is a bijection of assignments.
H24 truth faces transform by coordinate permutations; for odd
permutations the full 600-cell set requires a golden-conjugate lift.
The orbit key uses actual transported clauses, never just color hashes.
"""
from itertools import permutations,product
from functools import lru_cache
import carrier as C

def parity(p):
    return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2

def sigma(q):
    return tuple((a+b,-b) for a,b in q)

def lift(q,p):
    # Output truth coordinate j receives input coordinate p[j].
    v=tuple(q[i] for i in p)
    return sigma(v) if parity(p) else v

def face_permutations():
    # Signed permutations of two input bits: flip x/y, optionally swap.
    out=set()
    for swap,a,b in product((0,1),repeat=3):
        p=[]
        for x,y in product((0,1),repeat=2):
            u,v=(y,x) if swap else (x,y)
            p.append(2*(u^a)+(v^b))
        out.add(tuple(p))
    return tuple(sorted(out))

def validate_carrier():
    V=set(C.vertices());H=C.h24();P=face_permutations()
    assert len(P)==8
    count=0;mask_checks=0;fixed_partitions=0;commutes=0
    base={frozenset(o) for o in C.clocks()}
    for p in P:
        assert {lift(q,p) for q in V}==V
        assert {lift(q,p) for q in H}==H
        assert all(lift(C.qneg(q),p)==C.qneg(lift(q,p)) for q in V)
        inv=tuple(p.index(i) for i in range(4))
        # Conjugated tick acts on transported orbits, whether or not
        # the original physical clock labeling is preserved.
        for o in C.clocks():
            for i,q in enumerate(o):
                z=lift(q,p)
                assert lift(C.tick(lift(z,inv)),p)==lift(o[(i+1)%30],p)
                assert lift(o[(i+15)%30],p)==C.qneg(z)
                count+=1
        if {frozenset(lift(q,p) for q in o) for o in C.clocks()}==base:fixed_partitions+=1
        if all(lift(C.tick(q),p)==C.tick(lift(q,p)) for q in V):commutes+=1
        # A mask is equivariant only when its clock labels travel with
        # the frame. New j is the image of old p[j].
        transported=tuple(tuple(lift(q,p) for q in C.clocks()[i]) for i in p)
        for bits in product((0,1),repeat=4):
            newbits=tuple(bits[i] for i in p)
            assert C.truth_bits(lift(C.truth_vertex(bits),p))==newbits
            for j,o in enumerate(transported):
                for k,z in enumerate(o):
                    old=C.clocks()[p[j]][(k+15*bits[p[j]])%30]
                    assert lift(old,p)==o[(k+15*newbits[j])%30]
                    mask_checks+=1
    # 8 input rearrangements are a subgroup of S4.
    assert all(tuple(q[i] for i in p) in P for p in P for q in P)
    assert all(lift(lift(z,q),p)==lift(z,tuple(q[i] for i in p)) for p in P for q in P for z in V)
    return dict(face_permutations=len(P),transported_tick_checks=count,transported_mask_checks=mask_checks,
                preserves_original_clock_partition=fixed_partitions,commutes_with_tick=commutes)

def bits(mask):
    while mask:
        b=mask&-mask;mask^=b;yield b.bit_length()-1

def scope(state):
    m=0
    for p,n in state:m|=p|n
    return m

def transport(state,mapping):
    """mapping[old]=(new,flip); returns actual relabelled clause set."""
    out=[]
    for pos,neg in state:
        p=n=0
        for sign,m in ((0,pos),(1,neg)):
            for j in bits(m):
                k,flip=mapping[j]
                if sign^flip:n|=1<<k
                else:p|=1<<k
        out.append((p,n))
    return tuple(sorted(set(out)))

def signed_orbit_key(state,charge=None,rounds=4,exact_small=0):
    """Sound incomplete orbit normalizer; exact exhaustive only at small width.

    Literal colors are refined via clause incidence and opposite-literal
    pairing. Orient by the pair of colors and sort by the unordered pair.
    Remaining ties use original index as a deterministic fallback. An
    equal FULL transported formula proves signed isomorphism, regardless
    of refinement ties. Never merge on a mere color histogram.
    """
    vs=list(bits(scope(state)))
    # Bounded exhaustive minimization for tiny scopes, optionally.
    if exact_small and len(vs)<=exact_small:
        best=None
        for p in permutations(range(len(vs))):
            for f in product((0,1),repeat=len(vs)):
                if charge:charge('canon',1+sum((a|b).bit_count() for a,b in state))
                k=transport(state,{v:(p[i],f[i]) for i,v in enumerate(vs)})
                if best is None or k<best:best=k
        return best
    if charge:charge('canon',len(vs)+len(state))
    lits=[(v,s) for v in vs for s in (0,1)]
    rows=[tuple((v,s) for s,m in ((0,p),(1,n)) for v in bits(m)) for p,n in state]
    inc={l:[] for l in lits}
    for i,row in enumerate(rows):
        for l in row:inc[l].append(i)
    colors={l:0 for l in lits};cc=[len(row) for row in rows]
    # Sorting *all* descriptors gives assignment-invariant integer ranks.
    def rank(seq):
        table={t:i for i,t in enumerate(sorted(set(seq)))}
        return [table[t] for t in seq]
    edges=sum(map(len,rows))
    for _ in range(rounds):
        if charge:charge('canon',2*edges+len(lits)+len(rows))
        newcc=rank([(cc[i],tuple(sorted(colors[l] for l in row))) for i,row in enumerate(rows)])
        descriptors=[(colors[l],colors[(l[0],1-l[1])],tuple(sorted(newcc[i] for i in inc[l]))) for l in lits]
        newcolors=dict(zip(lits,rank(descriptors)))
        if newcc==cc and newcolors==colors:break
        colors,cc=newcolors,newcc
    ordered=sorted(vs,key=lambda v:(min(colors[v,0],colors[v,1]),max(colors[v,0],colors[v,1]),v))
    mapping={v:(i,int(colors[v,0]>colors[v,1])) for i,v in enumerate(ordered)}
    if charge:charge('canon',edges)
    return transport(state,mapping)
