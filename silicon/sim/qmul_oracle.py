#!/usr/bin/env python3
# INDEPENDENT exact Z[phi] quaternion-multiply oracle. Reads VEC lines from the
# RTL testbench on stdin and hunts for the fatal class: ovf==0 with a wrong value.
# Golden pair (a,b) = a + b*phi, phi^2 = phi+1.  Arithmetic is exact Python int.
import sys

def gmul(p, q):
    a, b = p; c, d = q
    return (a*c + b*d, a*d + b*c + b*d)          # (a+b phi)(c+d phi), phi^2=phi+1
def gadd(p, q): return (p[0]+q[0], p[1]+q[1])
def gneg(p):    return (-p[0], -p[1])

def qmul(P, Q):                                   # P,Q = [w,x,y,z], each a golden pair
    w1,x1,y1,z1 = P; w2,x2,y2,z2 = Q
    w = gadd(gadd(gadd(gmul(w1,w2), gneg(gmul(x1,x2))), gneg(gmul(y1,y2))), gneg(gmul(z1,z2)))
    x = gadd(gadd(gadd(gmul(w1,x2), gmul(x1,w2)), gmul(y1,z2)), gneg(gmul(z1,y2)))
    y = gadd(gadd(gadd(gmul(w1,y2), gneg(gmul(x1,z2))), gmul(y1,w2)), gmul(z1,x2))
    z = gadd(gadd(gadd(gmul(w1,z2), gmul(x1,y2)), gneg(gmul(y1,x2))), gmul(z1,w2))
    return [w[0],w[1], x[0],x[1], y[0],y[1], z[0],z[1]]

W = int(sys.argv[1]) if len(sys.argv) > 1 else 16
LO, HI = -(1 << (W-1)), (1 << (W-1)) - 1
def fits(v): return LO <= v <= HI

n = silent_wrong = leak = false_pos = 0
examples = []
for line in sys.stdin:
    if not line.startswith("VEC"): continue
    t = list(map(int, line.split()[1:]))
    p, q, r, ovf = t[0:8], t[8:16], t[16:24], t[24]
    P = [(p[0],p[1]),(p[2],p[3]),(p[4],p[5]),(p[6],p[7])]
    Q = [(q[0],q[1]),(q[2],q[3]),(q[4],q[5]),(q[6],q[7])]
    true = qmul(P, Q)
    all_fit = all(fits(v) for v in true)
    n += 1
    if ovf == 0 and r != true:                    # THE FATAL CLASS: wrong answer, no flag
        silent_wrong += 1
        if not all_fit: leak += 1
        if len(examples) < 6:
            examples.append((p, q, r, true, ovf, all_fit))
    elif ovf == 1 and all_fit and r == true:       # conservative flag on a computable result
        false_pos += 1

print(f"W={W}  vectors={n}")
print(f"  SILENT-WRONG (ovf=0 & value!=truth) = {silent_wrong}   <-- fatal if >0")
print(f"    of which true value did NOT fit in W bits (leak) = {leak}")
print(f"  ovf=1 on a result that actually fits & is correct   = {false_pos}  (conservative, benign)")
for p, q, r, true, ovf, all_fit in examples:
    print(f"  EX ovf={ovf} fit={all_fit}\n     p={p}\n     q={q}\n     rtl ={r}\n     true={true}")
sys.exit(1 if silent_wrong else 0)
