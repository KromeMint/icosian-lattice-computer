#!/usr/bin/env python3
# The framework's canonical normalization rule, demonstrated in exact integers.
#   construct path A  vs  construct path B  ->  normalized residual;  residual == 0 <=> equivalent
# Machinery: String Math's tuned difference h_r(a,b) = b - r*a, applied until terminal.
# NO FLOATS ANYWHERE. Z[phi] pairs (a,b) = a + b*phi, with phi^2 = phi + 1.
from math import comb, factorial

def add(x,y): return (x[0]+y[0], x[1]+y[1])
def sub(x,y): return (x[0]-y[0], x[1]-y[1])
def mul(x,y):
    a,b=x; c,d=y; return (a*c+b*d, a*d+b*c+b*d)
def smul(k,x): return (k*x[0], k*x[1])
ZERO=(0,0); ONE=(1,0); PHI=(0,1)

def h(r, seq):
    """tuned difference h_r(a,b) = b - r*a, applied pairwise along a sequence"""
    return [sub(seq[i+1], mul(r, seq[i])) for i in range(len(seq)-1)]

def reduce_to_terminal(seq, r=ONE, maxd=12):
    """apply h_r until the sequence is constant; return (depth, constant, trace)"""
    trace=[seq]
    for d in range(maxd):
        if len(seq)<2: break
        if all(v==seq[0] for v in seq):
            return d, seq[0], trace
        seq=h(r,seq); trace.append(seq)
    return None, None, trace

print("="*78); print("1. ROOT THEOREM — a power base of order k goes constant at depth k, constant k!")
print("="*78)
for k in range(1,6):
    A=1
    seq=[(A*(n**k),0) for n in range(1,k+4)]
    d,c,_=reduce_to_terminal(seq)
    print(f"   n^{k}: terminal depth {d} (expect {k}) · constant {c} (expect {factorial(k)}) "
          f"· MATCH {d==k and c==(A*factorial(k),0)}")

print()
print("="*78); print("2. h_phi o h_psi == the INTEGER three-term rule (the irrationals cancel)")
print("="*78)
PSI=sub(ONE,PHI)                      # psi = 1 - phi
F=[ (0,0),(1,0) ]
for i in range(2,12): F.append(add(F[-1],F[-2]))
a=h(PSI, h(PHI, F)); b=h(PHI, h(PSI, F))
print(f"   h_phi then h_psi on Fibonacci : {a[:5]}")
print(f"   h_psi then h_phi (commuted)   : {b[:5]}")
print(f"   both annihilate to zero       : {all(v==ZERO for v in a)} / {all(v==ZERO for v in b)}")
print(f"   operators commute             : {a==b}")

print()
print("="*78); print("3. THE RULE: path A vs path B -> normalized residual; 0 <=> equivalent")
print("="*78)
# three genuinely different constructions of phi^n
def pathA(n):                                   # repeated multiplication
    v=ONE
    for _ in range(n): v=mul(v,PHI)
    return v
def pathB(n):                                   # Fibonacci recurrence (adds only)
    x,y=ONE,PHI
    if n==0: return ONE
    for _ in range(n-1): x,y=y,add(x,y)
    return y
def pathC(n):                                   # the rule phi^2 = phi+1 applied symbolically
    if n==0: return ONE
    if n==1: return PHI
    p,q=ONE,PHI
    for _ in range(n-1): p,q=q,add(q,p)
    return q
print(f"   {'n':>3} {'pathA (mul)':>14} {'pathB (fib)':>14} {'residual A-B':>14}  zero?")
allz=True
for n in range(0,13):
    A_,B_=pathA(n),pathB(n); R=sub(A_,B_)
    if R!=ZERO: allz=False
    print(f"   {n:>3} {str(A_):>14} {str(B_):>14} {str(R):>14}  {R==ZERO}")
print(f"   ⇒ residual identically zero for all n: {allz}")
# NEGATIVE CONTROL: a deliberately wrong path must NOT close
def pathWrong(n): return (0, n)                 # pretend phi^n = n*phi
nz=[n for n in range(13) if sub(pathA(n), pathWrong(n))!=ZERO]
print(f"   CONTROL, a wrong construction: nonzero residual at n = {nz[:8]}...  fired: {len(nz)>0}")

print()
print("="*78); print("4. DAMAGE WEDGE — one corrupted term; the wedge's RIGHT EDGE is the bad index")
print("="*78)
k=3
clean=[(n**k,0) for n in range(1,12)]
for bad in (4,7,9):
    corrupt=list(clean); corrupt[bad]=add(corrupt[bad],(1,0))     # +1 on one term
    tr_c=reduce_to_terminal(clean,maxd=6)[2]
    tr_d=reduce_to_terminal(corrupt,maxd=6)[2]
    # the residual between the two trees, level by level
    print(f"   corrupted index {bad}:")
    for lvl in range(min(len(tr_c),len(tr_d))):
        res=[sub(x,y) for x,y in zip(tr_d[lvl],tr_c[lvl])]
        nzi=[i for i,v in enumerate(res) if v!=ZERO]
        coeffs=[res[i][0] for i in nzi]
        if not nzi: continue
        exp=[((-1)**(j))*comb(lvl,j) for j in range(lvl+1)][::-1]
        print(f"     depth {lvl}: nonzero at {nzi}  right edge {max(nzi)+lvl}  coeffs {coeffs}"
              f"  signed-binomial {exp}  match {coeffs==exp or coeffs==[-e for e in exp]}")
