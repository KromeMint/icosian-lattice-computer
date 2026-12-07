"""Lossless one-variable ternary gates and differential correlations.
For Boolean phase s=(-1)^f, S=(s0+s1)/2, D=(s0-s1)/2.
Every valid pair is one-hot signed. Scalar polynomial coefficients are separate
from trits; never clamp multi-variable folded coefficients to sign-only.
"""
from fractions import Fraction
from itertools import product
VALID=((1,0),(-1,0),(0,1),(0,-1))

def fold(a,b):
    if a not in (-1,1) or b not in (-1,1): raise ValueError("phases must be -1 or +1")
    return ((a+b)//2,(a-b)//2)

def unfold(t):
    if tuple(t) not in VALID: raise ValueError("invalid one-hot ternary pair")
    s,d=t; return s+d,s-d

def compose_product(a,b):
    s,d=a; t,e=b
    return s*t+d*e,s*e+d*t

def walsh_coefficients(bits):
    if len(bits)!=4 or any(b not in (0,1) for b in bits): raise ValueError("invalid truth pattern")
    z=[1-2*b for b in bits]
    # constant, y, x, xy. Keep numerator / 4.
    return tuple(sum(z[2*x+y]*(-1)**(x*(j//2)+y*(j%2)) for x,y in product((0,1),repeat=2)) for j in range(4))

def gate(bits,p,q):
    if tuple(p) not in VALID or tuple(q) not in VALID: raise ValueError("invalid ternary pair")
    a,b,c,d=walsh_coefficients(bits); s,u=p; t,v=q
    w,z=compose_product(p,q)
    sn=a+b*t+c*s+d*w
    dn=b*v+c*u+d*z
    if sn%4 or dn%4: raise ArithmeticError("nonintegral local folded phase")
    result=(sn//4,dn//4)
    if result not in VALID: raise ArithmeticError("non-Boolean folded output")
    return result

def signed_overlap(q,p):
    """Exact real overlap of sign vectors; equivalent to signed normalized dot."""
    if len(q)!=len(p) or not q or any(v not in (-1,1) for v in tuple(q)+tuple(p)):
        raise ValueError("equal nonempty sign words required")
    sd=[fold(x,y) for x,y in zip(q,p)]
    S=sum(s*s for s,d in sd); D=sum(d*d for s,d in sd)
    return Fraction(S-D,len(q)),Fraction(S,len(q)),Fraction(D,len(q))
