# ============================================================================
# PRIME - the compiler language for the lattice machine.
# A program is a LEDGER. Computing is relaxing it to balance (zero).
# parser + interpreter on the verified golden-arithmetic engine. All Golden.
# ============================================================================
from fractions import Fraction as Fr
import math, re

phi=(1+math.sqrt(5))/2

class Golden:
    "value a+b*phi, two exact rationals"
    __slots__=('a','b')
    def __init__(s,a,b=0): s.a=Fr(a); s.b=Fr(b)
    def __add__(s,o): o=asg(o); return Golden(s.a+o.a, s.b+o.b)
    def __sub__(s,o): o=asg(o); return Golden(s.a-o.a, s.b-o.b)
    def __mul__(s,o):
        o=asg(o); return Golden(s.a*o.a+s.b*o.b, s.a*o.b+s.b*o.a+s.b*o.b)
    def __neg__(s): return Golden(-s.a,-s.b)
    def recip(s):
        # 1/(a+b phi): rationalize using phi^2=phi+1. conjugate a+b*psi, psi=-1/phi
        # norm N=(a+b phi)(a+b psi)= a^2+ab(phi+psi)+b^2 phi psi = a^2+ab - b^2
        N=s.a*s.a + s.a*s.b - s.b*s.b
        if N==0: raise ZeroDivisionError
        return Golden((s.a+s.b)/N, -s.b/N)
    def val(s): return float(s.a)+float(s.b)*phi
    def is_zero(s): return s.a==0 and s.b==0
    def __repr__(s): return f"{s.a}" if s.b==0 else f"({s.a}+{s.b}phi)"
    def __eq__(s,o): o=asg(o); return s.a==o.a and s.b==o.b
def asg(x):
    if isinstance(x,Golden): return x
    if isinstance(x,(int,Fr)): return Golden(x)
    if isinstance(x,float): return Golden(Fr(x).limit_denominator(10**6))
    raise TypeError(x)

class Sign:
    def __init__(s,v): s.v=(0 if v==0 else (1 if v>0 else -1))
    def __repr__(s): return {1:'+',0:'0',-1:'-'}[s.v]

class Ledger:
    def __init__(s,left,right,name=""): s.left=left; s.right=right; s.name=name
    def imbalance(s,x): return s.left(x)-s.right(x)          # Golden
    def sign(s,x): return Sign(s.imbalance(x).val())
    def balanced(s,x): return s.imbalance(x).is_zero()

class Injection:
    def __init__(s,*ports): s.ports=[asg(p) for p in ports]
    def coherent(s): return s.ports

def relax(ledger, x0, dL=None, max_ticks=300):
    "relax ledger to zero. Newton (exact) if derivative given; else golden flow."
    x=asg(x0); trace=[]
    for t in range(max_ticks):
        im=ledger.imbalance(x); s=Sign(im.val())
        trace.append((t,x,im.val(),s))
        if im.is_zero(): return x,t,trace,True
        if abs(im.val())<1e-13: return x,t,trace,True
        if dL is not None:
            d=dL(x)
            if d.is_zero(): break
            x = x - im*d.recip()          # Newton step, all Golden, exact
        else:
            x = x - im*Golden(Fr(1,2))    # golden flow: half-step down the imbalance
    return x,max_ticks,trace,False

# --- expression compiler: source string -> f(x) in Golden arithmetic ---
def make_expr(src):
    src=src.strip()
    def f(x):
        xg = x if isinstance(x,Golden) else asg(x)
        def powg(b,e):
            r=Golden(1)
            for _ in range(int(e)): r=r*b
            return r
        expr=src.replace('^','**')
        # protect power exponents: x**2 -> powg(x, <2>) with a marker so the
        # number-wrapper below won't touch the exponent
        expr=re.sub(r'([a-zA-Z_]\w*|\))\*\*(\d+)', r'powg(\1,#\2#)', expr)
        expr=re.sub(r'(?<![\w.#])(\d+\.?\d*)(?![\w.#])', r'G(Fr("\1").limit_denominator(1000000))', expr)
        expr=expr.replace('#','')  # strip markers, leaving bare int exponents
        env={'x':xg,'phi':Golden(0,1),'G':Golden,'Fr':Fr,'powg':powg,'__builtins__':{}}
        return eval(expr,env)
    return f

class Program:
    def __init__(s): s.ledger=None; s.inj=None; s.dL=None; s.result=None
    def run(s,text):
        for line in text.strip().splitlines():
            line=line.strip()
            if not line or line.startswith('#'): continue
            if line.startswith('ledger'):
                m=re.match(r'ledger\s+(\w+)\s*:\s*(.+?)\s*=\s*(.+)',line)
                s.ledger=Ledger(make_expr(m.group(2)),make_expr(m.group(3)),m.group(1))
            elif line.startswith('deriv'):
                s.dL=make_expr(line.split(':',1)[1])
            elif line.startswith('inject'):
                s.inj=Injection(*[Fr(v.strip()) for v in line[6:].split(',')])
            elif line.startswith('relax'):
                outs=[]
                for x0 in s.inj.coherent():
                    x,t,tr,ok=relax(s.ledger,x0,s.dL); outs.append((x,t,ok))
                s.result=outs
        return s.result

if __name__=="__main__":
    print("="*68); print("PRIME language - executing real programs on the golden engine"); print("="*68)

    print("\nPROGRAM 1 :  ledger lin : 3*x = 12")
    for x,t,ok in Program().run("""
        ledger lin : 3*x = 12
        deriv : 3
        inject 0
        relax
        read"""):
        print(f"   -> x = {x}   in {t} ticks, balanced={ok}")

    print("\nPROGRAM 2 :  ledger gold : x^2 = 1 + x   (the golden ledger, finds phi)")
    for x,t,ok in Program().run("""
        ledger gold : x^2 = 1 + x
        deriv : 2*x - 1
        inject 1
        relax
        read"""):
        print(f"   -> x = {x}  (~{x.val():.9f}, phi=1.618033989)  in {t} ticks, balanced={ok}")

    print("\nPROGRAM 3 :  ledger quad : x^2 + 6 = 5*x   (two balances, MULTI-INJECT)")
    seen=[]
    for x,t,ok in Program().run("""
        ledger quad : x^2 + 6 = 5*x
        deriv : 2*x - 5
        inject 0, 1, 4, 10
        relax
        read"""):
        seen.append(round(x.val()))
        print(f"   -> x = {x}  (~{x.val():.4f})  in {t} ticks, balanced={ok}")
    print(f"   BOTH feet of the ledger found by multi-injection: {sorted(set(seen))}")

    print("\nPROGRAM 4 :  ledger sqrt : x^2 = 2   (irrational answer, golden flow)")
    for x,t,ok in Program().run("""
        ledger sqrt : x^2 = 2
        deriv : 2*x
        inject 1
        relax
        read"""):
        print(f"   -> x = {x}  (~{x.val():.9f}, sqrt2=1.414213562)  in {t} ticks, balanced={ok}")
