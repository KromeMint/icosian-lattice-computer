#!/usr/bin/env python3
"""Assemble the emulator's reference programs into the golden_reg_cpu encoding, and take
expected results straight from the emulator (the golden model). Run from repo root:
    .venv/bin/python3 compiler/gen_reg_cpu_programs.py
Writes sim/generated/regcpu_{fact,fib,goldphi}.hex + prints expected {result reg, a, b, zflag}.
Encoding: [31:27]op [26:22]rd [21:17]rs [16:12]rt [11:0]imm(signed)
"""
from pathlib import Path
import sys
_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "machine"))
import Lattice_Machine_emulator as E

OPS = {'LOADI':0,'MOV':1,'GADD':2,'GSUB':3,'GMUL':4,'GNEG':5,'CMP':6,
       'JMP':7,'JZ':8,'JNZ':9,'JLT':10,'JGT':11,'HALT':12}

def enc(instr):
    op, args = instr[0], list(instr[1:])
    o = OPS[op]; rd=rs=rt=0; imm=0
    if   op == 'LOADI': rd = args[0]; imm = args[1]; rt = (args[2] if len(args) > 2 else 0)
    elif op == 'MOV':   rd, rs = args
    elif op in ('GADD','GSUB','GMUL'): rd, rs, rt = args
    elif op == 'GNEG':  rd, rs = args
    elif op == 'CMP':   rs, rt = args
    elif op in ('JMP','JZ','JNZ','JLT','JGT'): imm = args[0]
    word = ((o & 0x1f) << 27) | ((rd & 0x1f) << 22) | ((rs & 0x1f) << 17) \
         | ((rt & 0x1f) << 12) | (imm & 0xfff)
    return word & 0xffffffff

PROGRAMS = {
    'fact': ([('LOADI',0,5),('LOADI',1,1),('LOADI',2,1),('LOADI',3,0),
              ('CMP',0,3),('JZ',9),('GMUL',1,1,0),('GSUB',0,0,2),('JMP',4),('HALT',)], 1),
    # JZ targets the HALT (index 12) so it terminates on a HALT-driven machine, not by
    # running off the end (which the emulator tolerates but real silicon does not). Same result.
    'fib':  ([('LOADI',0,0),('LOADI',1,1),('LOADI',2,10),('LOADI',3,1),('LOADI',4,0),
              ('CMP',2,4),('JZ',12),('GADD',5,0,1),('MOV',0,1),('MOV',1,5),
              ('GSUB',2,2,3),('JMP',5),('HALT',)], 0),
    'goldphi': ([('LOADI',0,0,1),('GMUL',1,0,0),('LOADI',2,1,1),('CMP',1,2),('HALT',)], 1),
}

def main():
    outdir = _ROOT / "sim" / "generated"
    for name, (prog, result_reg) in PROGRAMS.items():
        (outdir / f"regcpu_{name}.hex").write_text(
            "\n".join(f"{enc(i):08x}" for i in prog) + "\n")
        m = E.run(prog)
        a, b = m.reg[result_reg]
        z = m.flags['zero']
        print(f"{name:8s}: {len(prog)} words  result reg{result_reg} = ({int(a)},{int(b)})  "
              f"val={m.val(result_reg):.0f}  zflag={z}")
    print("wrote sim/generated/regcpu_{fact,fib,goldphi}.hex")

if __name__ == "__main__":
    main()
