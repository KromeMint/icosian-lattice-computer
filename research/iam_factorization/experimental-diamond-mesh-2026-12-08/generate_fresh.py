"""Reproduce the fresh N-only manifest (post-run audit, not solver)."""
import random,json
from pathlib import Path
import sympy
P=Path(__file__).resolve().parent
rng=random.Random(82123517)
rows=[]
for n in (96,128,160,192,224,256):
    for i in range(3 if n<=192 else 2):
        while True:
            p=int(sympy.nextprime(rng.getrandbits(n//2)|(1<<(n//2-1))))
            q=int(sympy.nextprime(rng.getrandbits(n//2)|(1<<(n//2-1))))
            if (p*q).bit_length()==n and p!=q:break
        rows.append(dict(id=f'fresh{n}_{i}',N=p*q,bits=n,kind='fresh'))
assert rows==[x for x in json.loads((P/'inputs.json').read_text()) if x['kind']=='fresh']
print('PASS',len(rows),'fresh exact-width manifest products')
