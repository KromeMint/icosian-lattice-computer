#!/usr/bin/env python3
"""Post-run negative diagnostic: exact exclusion of orders <= B2 on first
chord family in selected fixtures, never a proof of global infeasibility."""
from verify_h30_torsion_chord import *
import subprocess
from concurrent.futures import ProcessPoolExecutor

def no_small_order(E,Q,B):
 m=isqrt(B-1)+1
 table={};T=None
 for j in range(m):
  if T in table:return j-table[T]
  table[T]=j;T=E.add(T,Q)
 G=T;T=G
 for i in range(1,(B+m-1)//m+1):
  j=table.get(T)
  if j is not None and 0<i*m-j<=B:return i*m-j
  T=E.add(T,G)
 return None

def examine(row):
 t=perf_counter();N=int(row['N']);B1,B2=row['B1'],row['B2']
 if 'traces' in row:traces=row['traces']
 else:
  root=Path(__file__).resolve().parent;binary=root/'prime_relation'/'h30_torsion_chord_diagnostic'
  if not binary.exists():binary=root/'h30_torsion_chord_diagnostic'
  lines=subprocess.check_output([str(binary),str(N),str(B1),str(B2),'2',str(row['seed']),'chord'],text=True).splitlines()
  traces=[dict(zip(l.split()[1::2],l.split()[2::2])) for l in lines if l.startswith('PROBE ')]
 assert len(traces)==2,traces
 out=[]
 for tr in traces:
  for p in map(int,row['postcheck']):
   E=Mont(GF(p,0),int(tr['sigma']),0);P=E.P
   assert E.A==int(tr['A'])%p and E.B==int(tr['B'])%p
   D=int(tr['delta'])%p
   if tr['sector']=='chord_minus':
    s=chord(p,E,int(tr['slope']));assert s and s[2]==D
    E=curve(GF(p,0),E.A,E.B*D);P=s[4]
   for ell in primerange(2,B1+1):
    k=int(ell)
    while k<=B1//ell:k*=int(ell)
    P=E.mul(k,P)
   X,Z=int(tr['X'])%p,int(tr['Z'])%p
   assert P is not None and Z and X==P[0]*Z%p
   small=no_small_order(E,P,B2)
   if small is not None:assert E.mul(small,P) is None
   out.append(dict(p=str(p),sector=tr['sector'],discriminant_class=chi(p,D),coordinates_match=True,order_at_most_B2=small))
 return dict(bits=row['bits'],index=row['index'],N=row['N'],B1=B1,B2=B2,scope='first family only, both prime residues',postcheck=row['postcheck'],traces=traces,diagnostics=out,wall=perf_counter()-t)
if __name__=='__main__':
 rows=[json.loads(l) for l in Path(sys.argv[1]).read_text().splitlines()]
 rows=[r for r in rows if 'traces' in r or r['mode']=='chord' and r['index']==20 and r['status']=='UNKNOWN']
 with ProcessPoolExecutor(max_workers=4) as ex:
  for r in ex.map(examine,rows):print(json.dumps(r),flush=True)
