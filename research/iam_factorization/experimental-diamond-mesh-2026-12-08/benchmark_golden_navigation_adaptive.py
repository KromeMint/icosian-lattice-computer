#!/usr/bin/env python3
from benchmark_golden_navigation import run,fixture
from random import Random
from math import isqrt
import json
rng=Random(20261208935)
for bits in (48,56,64,72,80):
    N,p,q=fixture(bits,rng)
    if bits not in (64,72,80):continue
    b={64:3000,72:5000,80:8000}[bits];args=(isqrt(N)*65536,b,32,4)
    r=run(N,p,q,'thin',args);assert r['factor'];print(json.dumps(r),flush=True)
    if bits==64:
        r2=run(N,p,q,'thin_gmp',args);assert r2['factor'] and r2['stats']==r['stats'] and r2['witness']==r['witness'];print(json.dumps(r2),flush=True)
N,p,q=fixture(88,Random(20261208111))
r=run(N,p,q,'thin',(isqrt(N)*65536,12000,32,5));print(json.dumps(r),flush=True)
