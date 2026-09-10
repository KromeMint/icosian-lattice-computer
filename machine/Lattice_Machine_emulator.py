# ============================================================================
# THE LATTICE MACHINE - ISA, Emulator, and Cost Model
# *** EMULATION on a standard CPU of the Prime Framework lattice computer ***
#
# This file is the complete, executable definition of the machine:
#   - the golden ALU (exact a+b*phi integer arithmetic)
#   - the instruction set (ISA): arithmetic, memory, control flow, tick
#   - the emulator (runs programs correctly on a standard CPU)
#   - the cost model (counts real lattice-hardware operations per program)
#
# The emulator's wall-clock is irrelevant; the cost model COUNTS the lattice
# operations a program performs, and simulated hardware time is computed from
# that count under stated, banded assumptions. This is standard pre-silicon
# validation: functional emulation for correctness, cost model for performance.
# ============================================================================
from fractions import Fraction as Fr

PHI = 1.618033988749895

# ---------------------------------------------------------------------------
# GOLDEN ALU  -  a node datum is (a,b) meaning a + b*phi, exact integers.
# phi^2 = phi + 1 gives the multiply rule (a,b)(c,d) = (ac+bd, ad+bc+bd).
# ---------------------------------------------------------------------------
def gadd(x,y): return (x[0]+y[0], x[1]+y[1])
def gsub(x,y): return (x[0]-y[0], x[1]-y[1])
def gmul(x,y):
    a,b=x; c,d=y
    return (a*c+b*d, a*d+b*c+b*d)
def gneg(x):   return (-x[0], -x[1])
def gval(x):   return float(x[0]) + float(x[1])*PHI

# ---------------------------------------------------------------------------
# COST MODEL  -  per-op lattice hardware cost, from the derived architecture.
#   golden mul = 4 int-mult + 3 int-add        golden add = 2 int-add
#   tick       = 2 quaternion-mul = 128 int-mult + 144 int-add
#   seam cross = 432 int-add        node mem op / instr = 1 cycle each
# ---------------------------------------------------------------------------
class Cost:
    def __init__(s): s.int_mult=s.int_add=s.ticks=s.node_ops=s.seam=s.instrs=0
    def gmul(s): s.int_mult+=4; s.int_add+=3; s.node_ops+=1
    def gadd(s): s.int_add+=2; s.node_ops+=1
    def tick(s): s.int_mult+=128; s.int_add+=144; s.ticks+=1
    def seamx(s): s.int_add+=432; s.seam+=1
    def mem(s):  s.node_ops+=1
    def ins(s):  s.instrs+=1
    def counts(s):
        return dict(instrs=s.instrs,int_mult=s.int_mult,int_add=s.int_add,
                    ticks=s.ticks,node_ops=s.node_ops,seam=s.seam)

# ---------------------------------------------------------------------------
# THE MACHINE  -  registers of golden values, node-addressable memory, PC,
# flags from the comparative split (sign axis). Each op_* method is one opcode.
# ---------------------------------------------------------------------------
class Lattice:
    N_REGS=32; N_NODES=1440   # single-plate: 120 nodes x 12 scales
    def __init__(s):
        s.reg=[(Fr(0),Fr(0))]*s.N_REGS
        s.mem=[(Fr(0),Fr(0))]*s.N_NODES
        s.pc=0; s.halted=False
        s.cost=Cost()
        s.flags={'zero':True,'sign':0}
    # arithmetic
    def op_LOADI(s,r,a,b=0): s.reg[r]=(Fr(a),Fr(b)); s.cost.ins()
    def op_MOV(s,r,r2):      s.reg[r]=s.reg[r2]; s.cost.ins()
    def op_GADD(s,r,i,j):    s.reg[r]=gadd(s.reg[i],s.reg[j]); s.cost.gadd(); s.cost.ins()
    def op_GSUB(s,r,i,j):    s.reg[r]=gsub(s.reg[i],s.reg[j]); s.cost.gadd(); s.cost.ins()
    def op_GMUL(s,r,i,j):    s.reg[r]=gmul(s.reg[i],s.reg[j]); s.cost.gmul(); s.cost.ins()
    def op_GNEG(s,r,i):      s.reg[r]=gneg(s.reg[i]); s.cost.gadd(); s.cost.ins()
    # memory (node-addressable)
    def op_LOAD(s,r,addr):   s.reg[r]=s.mem[addr]; s.cost.mem(); s.cost.ins()
    def op_STORE(s,addr,r):  s.mem[addr]=s.reg[r]; s.cost.mem(); s.cost.ins()
    # comparative split -> flags (the sign axis is the branch signal)
    def op_CMP(s,i,j):
        d=gsub(s.reg[i],s.reg[j]); v=gval(d)
        s.flags['zero']=(d==(Fr(0),Fr(0)))
        s.flags['sign']=0 if v==0 else (1 if v>0 else -1)
        s.cost.gadd(); s.cost.ins()
    # control flow
    def op_JMP(s,t):  s.pc=t; s.cost.ins(); return True
    def op_JZ(s,t):   s.cost.ins(); return (s.op_JMP(t) if s.flags['zero'] else False)
    def op_JNZ(s,t):  s.cost.ins(); return (s.op_JMP(t) if not s.flags['zero'] else False)
    def op_JLT(s,t):  s.cost.ins(); return (s.op_JMP(t) if s.flags['sign']<0 else False)
    def op_JGT(s,t):  s.cost.ins(); return (s.op_JMP(t) if s.flags['sign']>0 else False)
    # the native tick (golden fold operator on a register)
    def op_TICK(s,r): s.reg[r]=gmul(s.reg[r],(Fr(1,2),Fr(-1,2))); s.cost.tick(); s.cost.ins()
    def op_HALT(s):   s.halted=True; s.cost.ins()
    # readout
    def val(s,r): return gval(s.reg[r])

def run(program, m=None, max_steps=10**7):
    m=m or Lattice(); steps=0
    while not m.halted and m.pc<len(program) and steps<max_steps:
        op,*args=program[m.pc]
        jumped=getattr(m,'op_'+op)(*args)
        if op not in ('JMP','JZ','JNZ','JLT','JGT') or not jumped: m.pc+=1
        steps+=1
    return m

# ---------------------------------------------------------------------------
# SIMULATED HARDWARE TIME from op counts (ESTIMATE, banded).
# ---------------------------------------------------------------------------
BANDS={'conservative':1e9,'moderate':2e9,'aggressive':3e9}
def sim_time_ns(counts, clock_hz, parallel=1, mult_cycles=1):
    cyc = counts['int_mult']*mult_cycles + counts['int_add'] + counts['instrs'] + counts['node_ops']
    return (cyc/parallel)/clock_hz*1e9

if __name__=="__main__":
    print("*** LATTICE MACHINE EMULATOR (on standard CPU) ***\n")

    # PROGRAM 1: factorial(5) - control flow, serial
    fact=[('LOADI',0,5),('LOADI',1,1),('LOADI',2,1),('LOADI',3,0),
          ('CMP',0,3),('JZ',9),('GMUL',1,1,0),('GSUB',0,0,2),('JMP',4),('HALT',)]
    m=run(fact)
    print(f"factorial(5) = {m.val(1):.0f}   correct={abs(m.val(1)-120)<1e-9}")
    print(f"  counts: {m.cost.counts()}")
    for nm,hz in BANDS.items():
        print(f"  sim time ({nm}): {sim_time_ns(m.cost.counts(),hz):.1f} ns")

    # PROGRAM 2: Fibonacci(10) - control flow with two accumulators
    fib=[('LOADI',0,0),('LOADI',1,1),('LOADI',2,10),('LOADI',3,1),('LOADI',4,0),
         ('CMP',2,4),('JZ',13),         # while n != 0
         ('GADD',5,0,1),                # tmp = a+b
         ('MOV',0,1),                   # a = b
         ('MOV',1,5),                   # b = tmp
         ('GSUB',2,2,3),                # n -= 1
         ('JMP',5),
         ('HALT',)]
    m=run(fib)
    print(f"\nfibonacci(10) = {m.val(0):.0f}   correct={abs(m.val(0)-55)<1e-9}")
    print(f"  counts: {m.cost.counts()}")

    # PROGRAM 3: exact golden - phi^2 should equal phi+1 EXACTLY in the ring
    gp=[('LOADI',0,0,1),   # r0 = phi = (0,1)
        ('GMUL',1,0,0),    # r1 = phi*phi
        ('LOADI',2,1,1),   # r2 = 1+phi = (1,1)
        ('CMP',1,2),       # compare
        ('HALT',)]
    m=run(gp)
    print(f"\nphi^2 == phi+1 exactly? zero-flag={m.flags['zero']}  (True = exact in Z[phi])")
    print(f"  phi^2 = {m.reg[1]}  ;  phi+1 = {m.reg[2]}")
