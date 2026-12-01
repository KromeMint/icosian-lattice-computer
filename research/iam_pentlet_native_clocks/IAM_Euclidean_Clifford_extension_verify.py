#!/usr/bin/env python3
"""Exact positive-square extension of the original H24 Clifford basis.
The last candidate is a product of the preceding four, not an independent
geometric direction; no claim of new physical dimension is made.
"""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
 import IAM_Clifford_second_order_holonomy_verify as c
import numpy as np
from itertools import product
G0=c.X.T@c.X
V=c.prod(c.J0,c.P0)
gs=c.Gamma+[c.P0,V]
for Z in gs:
 a,b,d=Z
 assert np.array_equal(a.T@G0,G0@a) and np.array_equal(b.T@G0,G0@b)
for i,j in product(range(5),repeat=2):
 assert c.eq(c.plus(c.prod(gs[i],gs[j]),c.prod(gs[j],gs[i])),c.sc(c.one,2 if i==j else 0))
assert c.eq(c.prod(c.prod(c.prod(c.prod(gs[0],gs[1]),gs[2]),gs[3]),gs[4]),c.one)
print('Exact five symmetric Clifford generators: Gamma1..3, P0, J0 P0; fifth equals product of first four.')
print('All 25 anticommutator identities pass in the original Gram; 5-generator volume is +I.')
