"""Bench interchange: deterministic exact native, phase, and folded test vectors.

No external SDK or quantum backend is assumed. Expected values are generated
from the independent truth lookup rather than the folded-gate implementation.
"""
from itertools import product
import json
import carrier as C
import ternary as T

def export_vectors():
    operators=[];local=[]
    for m in range(16):
        bits=C.mask_bits(m)
        operators.append(dict(mask=m,truth=bits,truth_vertex_doubled=C.truth_vertex(bits),
            walsh_vertex_doubled=C.walsh_vertex(C.truth_vertex(bits)),
            native_word_exponents=C.coefficients(bits),clock_offsets=[15*b for b in bits],
            native_outputs=[C.power(C.ALPHA,b) for b in bits]))
        for a,b in product(T.VALID,repeat=2):
            x0,x1=T.unfold(a);y0,y1=T.unfold(b)
            signs=[1-2*bits[2*((1-x)//2)+(1-y)//2] for x,y in ((x0,y0),(x1,y1))]
            expected=T.fold(*signs)
            assert T.gate(bits,a,b)==expected
            local.append(dict(mask=m,a=a,b=b,expected=expected))
    return dict(schema="iam.boolean.v0.1",truth_order=["00","01","10","11"],
                coordinates="(a+b*phi)/2, phi^2=phi+1",phase_encoding="(-1)^bit",
                folded_pair_order=["S","D"],operators=operators,
                h30_clock_vertices=C.clocks(),local_gate_vectors=local)

if __name__=="__main__":
    print(json.dumps(export_vectors(),indent=2))
