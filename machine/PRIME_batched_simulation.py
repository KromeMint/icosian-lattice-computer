# ============================================================================
# PRIME-SIM : Batched Multi-Injection Interpreter
#
# *** THIS IS A SIMULATION OF PHYSICAL-SUBSTRATE MULTI-INJECTION ***
# On the real lattice, B injection ports are propagated SIMULTANEOUSLY in one
# physical tick across the node array. This program SIMULATES that on a single
# CPU by setting all injection values into one state VECTOR first, then
# propagating the whole vector each tick (vectorized / SIMD). The speedup here
# is a CONSTANT FACTOR (the CPU's lane width); the physical lattice would run
# all ports in true parallel across its 1440 nodes. This is a faithful software
# MODEL of the machine's execution shape, NOT the machine itself.
# ============================================================================
import numpy as np
from fractions import Fraction as Fr
import re

# ---- exact golden value (kept for the exact-arithmetic path) ----
phi=(1+5**0.5)/2

# ---- BATCHED relaxation: all ports set first, then propagated together ----
# *** SIMULATION of simultaneous physical injection ***
def compile_ledger(left_src, right_src):
    """compile 'LEFT','RIGHT' expression strings into vectorized f(x)=LEFT-RIGHT
       and its derivative, operating on a numpy vector of ALL ports at once."""
    def prep(s):
        s=s.replace('^','**')
        return s
    L=prep(left_src); R=prep(right_src)
    def imbalance(x):
        return eval(L,{'x':x,'phi':phi,'np':np}) - eval(R,{'x':x,'phi':phi,'np':np})
    return imbalance

def numeric_deriv(f, x, h=1e-8):
    return (f(x+h)-f(x-h))/(2*h)

def relax_batched(imbalance, ports, max_ticks=200, tol=1e-13):
    """
    *** SIMULATED SIMULTANEOUS MULTI-INJECTION ***
    set ALL injection values into one vector, THEN propagate the whole vector
    each tick. one tick advances every port at once (vectorized).
    """
    x=np.array(ports, dtype=float)          # STEP 1: set all injections FIRST
    ticks_used=np.zeros(len(ports),dtype=int)
    for t in range(max_ticks):              # STEP 2: propagate SIMULTANEOUSLY
        L=imbalance(x)
        active=np.abs(L)>=tol
        if not np.any(active): break
        d=numeric_deriv(imbalance, x)
        d=np.where(np.abs(d)<1e-15, 1e-15, d)
        x=np.where(active, x - L/d, x)
        ticks_used=np.where(active, t+1, ticks_used)
    return x, ticks_used

class ProgramSim:
    """
    *** BATCHED SIMULATION of the PRIME machine ***
    parses PRIME source and runs multi-injection as one propagated vector,
    simulating simultaneous physical injection on the lattice.
    """
    def __init__(s): s.imbalance=None; s.ports=None
    def run(s, text):
        for line in text.strip().splitlines():
            line=line.strip()
            if not line or line.startswith('#'): continue
            if line.startswith('ledger'):
                m=re.match(r'ledger\s+(\w+)\s*:\s*(.+?)\s*=\s*(.+)',line)
                s.imbalance=compile_ledger(m.group(2),m.group(3))
            elif line.startswith('inject'):
                # inject may be explicit values OR 'spread A B N' for N ports over [A,B]
                body=line[6:].strip()
                if body.startswith('spread'):
                    _,a,b,n=body.split()
                    s.ports=list(np.linspace(float(a),float(b),int(n)))
                else:
                    s.ports=[float(v.strip()) for v in body.split(',')]
            elif line.startswith('relax'):
                x,ticks=relax_batched(s.imbalance, s.ports)
                s.result=(x,ticks)
        return s.result

if __name__=="__main__":
    print("*** PRIME-SIM: SIMULATED simultaneous multi-injection (not physical hardware) ***\n")
    prog="""
    ledger q : x^2 = 3*x + 10
    inject 0, 9, -8, 1
    relax
    read
    """
    x,ticks=ProgramSim().run(prog)
    print("ledger q : x^2 = 3x + 10, inject 0,9,-8,1")
    for xi,ti in zip(x,ticks):
        print(f"   port -> x = {xi:+.4f}  ({ti} ticks)")
    print(f"   roots: {sorted(set(round(v) for v in x))}")
