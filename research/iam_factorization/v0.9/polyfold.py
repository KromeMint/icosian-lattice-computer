"""Exact monic polynomial folding over a composite residue ring."""
from packed_backend import packed_product

# Polynomial operations over Z/nZ; monic divisors so no field assumption.
def mul(a,b,n,backend="python"):
    if not a or not b:return []
    if min(len(a),len(b))<=4:
        c=[0]*(len(a)+len(b)-1)
        for i,x in enumerate(a):
            for j,y in enumerate(b):c[i+j]=(c[i+j]+x*y)%n
        return c
    # Exact Kronecker packing: all coefficient sums fit within one digit.
    w=(2*n.bit_length()+(min(len(a),len(b))-1).bit_length()+7)//8
    A=b''.join(x.to_bytes(w,'little') for x in a)
    B=b''.join(x.to_bytes(w,'little') for x in b)
    C=packed_product(A,B,w*(len(a)+len(b)-1),backend)
    return [int.from_bytes(C[i:i+w],'little')%n for i in range(0,len(C),w)]

def trim(a):
    while a and a[-1]==0:a.pop()
    return a

def invert_series(a,k,n,backend="python"):
    assert a[0]==1
    g=[1]
    while len(g)<k:
        t=min(2*len(g),k)
        ag=mul(a[:t],g,n,backend)[:t]
        ag+= [0]*(t-len(ag))
        h=[(-x)%n for x in ag];h[0]=(h[0]+2)%n
        g=mul(g,h,n,backend)[:t]
    return g

def rem(a,b,n,backend="python"):
    assert b[-1]==1
    if len(a)<len(b):return a
    k=len(a)-len(b)+1
    if k<=4 or len(b)<=4:
        a=a[:]
        for i in range(k-1,-1,-1):
            v=a[i+len(b)-1]
            if v:
                for j,x in enumerate(b):a[i+j]=(a[i+j]-v*x)%n
        return trim(a[:len(b)-1])
    q=mul(a[::-1][:k],invert_series(b[::-1],k,n,backend),n,backend)[:k][::-1]
    p=mul(b,q,n,backend)
    assert len(p)==len(a)
    assert all(x==y for x,y in zip(a[len(b)-1:],p[len(b)-1:]))
    return trim([(x-y)%n for x,y in zip(a[:len(b)-1],p)])

def make_tree(points,n,backend="python"):
    if len(points)==1:
        x=points[0];return ([-x%n,1],None,None)
    m=len(points)//2
    l,r=make_tree(points[:m],n,backend),make_tree(points[m:],n,backend)
    return mul(l[0],r[0],n,backend),l,r

def evaluate(a,tree,n,backend="python"):
    b,l,r=tree
    a=rem(a,b,n,backend)
    if l is None:
        yield a[0] if a else 0
    else:
        yield from evaluate(a,l,n,backend)
        yield from evaluate(a,r,n,backend)

